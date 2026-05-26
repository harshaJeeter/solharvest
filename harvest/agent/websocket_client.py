"""WebSocket client with auto-reconnect for coordinator communication."""
import asyncio
import json
import logging
from typing import Any, Callable, Dict, Optional

import websockets
from websockets.exceptions import ConnectionClosed, WebSocketException

logger = logging.getLogger(__name__)


class HarvestWSClient:
    """WebSocket client for communication with the SOL Harvest coordinator."""

    def __init__(
        self,
        url: str,
        token: str,
        on_message: Optional[Callable[[Dict[str, Any]], Any]] = None,
        on_connect: Optional[Callable[[], Any]] = None,
    ):
        self._url = url
        self._token = token
        self._on_message = on_message
        self._on_connect = on_connect
        self._ws: Optional[websockets.WebSocketClientProtocol] = None
        self._connected = False
        self._reconnect_delay = 1
        self._max_reconnect_delay = 60
        self._should_run = True

    @property
    def is_connected(self) -> bool:
        """Whether the WebSocket connection is currently active."""
        return self._connected

    async def connect(self) -> None:
        """Establish WebSocket connection and authenticate via first message."""
        try:
            self._ws = await websockets.connect(self._url)
            # Send auth token as first message instead of query param
            await self._ws.send(json.dumps({
                "type": "auth",
                "data": {"token": self._token},
            }))
            self._connected = True
            self._reconnect_delay = 1
            logger.info("Connected to coordinator at %s", self._url)
            # Invoke on_connect callback if set
            if self._on_connect:
                result = self._on_connect()
                if asyncio.iscoroutine(result):
                    await result
        except Exception as e:
            self._connected = False
            logger.error("Failed to connect: %s", e)
            raise

    async def send(self, message: Dict[str, Any]) -> None:
        """JSON-serialize and send a message."""
        if self._ws and self._connected:
            try:
                await self._ws.send(json.dumps(message))
            except ConnectionClosed:
                self._connected = False
                logger.warning("Connection lost while sending")
                raise

    async def listen(self) -> None:
        """Loop receiving messages and call on_message callback."""
        if not self._ws:
            raise RuntimeError("Not connected")

        try:
            async for raw_message in self._ws:
                try:
                    data = json.loads(raw_message)
                    if self._on_message:
                        result = self._on_message(data)
                        if asyncio.iscoroutine(result):
                            await result
                except json.JSONDecodeError:
                    logger.warning("Received non-JSON message: %s", raw_message)
        except ConnectionClosed as e:
            self._connected = False
            logger.warning("Connection closed: code=%s reason=%s", e.code, e.reason)
        except Exception as e:
            self._connected = False
            logger.error("Error in listen loop: %s", e)

    async def reconnect(self) -> None:
        """Reconnect with exponential backoff."""
        while self._should_run:
            logger.info(
                "Reconnecting in %d seconds...", self._reconnect_delay
            )
            await asyncio.sleep(self._reconnect_delay)

            try:
                await self.connect()
                return
            except Exception:
                self._reconnect_delay = min(
                    self._reconnect_delay * 2, self._max_reconnect_delay
                )

    async def close(self) -> None:
        """Gracefully disconnect."""
        self._should_run = False
        self._connected = False
        if self._ws:
            try:
                await self._ws.close()
            except Exception:
                pass
            self._ws = None
        logger.info("WebSocket client closed")

    async def run_forever(self) -> None:
        """Connect and listen, auto-reconnecting on disconnection."""
        while self._should_run:
            try:
                if not self._connected:
                    await self.connect()
                await self.listen()
            except Exception as e:
                logger.error("Connection error: %s", e)

            if self._should_run:
                await self.reconnect()

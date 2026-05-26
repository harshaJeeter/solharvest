"""WebSocket connection manager."""
import asyncio
import uuid
from datetime import datetime, timezone
from typing import Dict, Optional

from fastapi import WebSocket
from sqlalchemy import select

from app.database import async_session
from app.models.node import Node


class WebSocketManager:
    """Manages WebSocket connections for real-time communication with nodes."""

    def __init__(self):
        self._active_connections: Dict[uuid.UUID, WebSocket] = {}
        self._cleanup_task: Optional[asyncio.Task] = None

    async def connect(self, websocket: WebSocket, node_id: uuid.UUID) -> None:
        """Add a WebSocket connection for a node."""
        self._active_connections[node_id] = websocket

    async def disconnect(self, node_id: uuid.UUID) -> None:
        """Remove a WebSocket connection for a node."""
        self._active_connections.pop(node_id, None)

    async def send_to_node(self, node_id: uuid.UUID, message: dict) -> None:
        """Send a JSON message to a specific node."""
        websocket = self._active_connections.get(node_id)
        if websocket:
            await websocket.send_json(message)

    async def broadcast(self, message: dict) -> None:
        """Send a JSON message to all connected nodes."""
        disconnected = []
        for node_id, websocket in self._active_connections.items():
            try:
                await websocket.send_json(message)
            except Exception:
                disconnected.append(node_id)

        for node_id in disconnected:
            await self.disconnect(node_id)

    async def handle_heartbeat(self, node_id: uuid.UUID, data: dict) -> None:
        """Update node last_heartbeat in the database."""
        async with async_session() as db:
            result = await db.execute(select(Node).where(Node.id == node_id))
            node = result.scalar_one_or_none()
            if node:
                node.last_heartbeat = datetime.now(timezone.utc)
                node.missed_heartbeats = 0
                node.status = "online"
                await db.commit()

    async def start_cleanup_task(self) -> None:
        """Start periodic cleanup of stale connections."""
        self._cleanup_task = asyncio.create_task(self._cleanup_loop())

    async def _cleanup_loop(self) -> None:
        """Periodically check for stale connections every 60 seconds."""
        while True:
            await asyncio.sleep(60)
            try:
                disconnected = []
                for node_id, websocket in self._active_connections.items():
                    try:
                        await websocket.send_json({"type": "ping", "data": {}})
                    except Exception:
                        disconnected.append(node_id)

                for node_id in disconnected:
                    await self.disconnect(node_id)
            except Exception:
                pass

    def get_active_connections(self) -> int:
        """Return count of active connections."""
        return len(self._active_connections)

    async def shutdown(self) -> None:
        """Cancel the cleanup task and close all connections on shutdown."""
        if self._cleanup_task:
            self._cleanup_task.cancel()
            try:
                await self._cleanup_task
            except asyncio.CancelledError:
                pass

        # Close all active connections
        for node_id, websocket in list(self._active_connections.items()):
            try:
                await websocket.close(code=1001, reason="Server shutting down")
            except Exception:
                pass
        self._active_connections.clear()


ws_manager = WebSocketManager()

"""SOL Harvest Provider Node Agent - Main entry point."""
import argparse
import asyncio
import json
import logging
import signal
import sys
import uuid
from typing import Any, Dict

from config import AgentConfig
from hardware import detect_hardware
from monitor import get_system_stats
from task_runner import TaskRunner
from utils import setup_logging
from websocket_client import HarvestWSClient

logger = logging.getLogger(__name__)


class HarvestAgent:
    """Provider node agent that connects to the coordinator."""

    def __init__(self, config: AgentConfig):
        self.config = config
        self.node_id = str(uuid.uuid4())
        self.hardware_info = detect_hardware()
        self.task_runner = TaskRunner()
        self.ws_client: HarvestWSClient = None
        self._running = False
        self._heartbeat_task = None

    async def start(self) -> None:
        """Start the agent: connect, register, heartbeat."""
        setup_logging(self.config.log_level)
        logger.info("Starting SOL Harvest Agent")
        logger.info("Hardware: %s", json.dumps(
            self.hardware_info, indent=2
        ))

        self._running = True
        self.ws_client = HarvestWSClient(
            url=self.config.coordinator_url,
            token=self.config.auth_token,
            on_message=self._handle_message,
            on_connect=self._on_connected,
        )

        # Set up signal handlers
        loop = asyncio.get_event_loop()
        for sig in (signal.SIGTERM, signal.SIGINT):
            loop.add_signal_handler(
                sig, lambda: asyncio.create_task(self.shutdown())
            )

        try:
            await self.ws_client.run_forever()
        except Exception as e:
            logger.error("Agent error: %s", e)
        finally:
            if self._running:
                await self.shutdown()

    async def _on_connected(self) -> None:
        """Callback fired after each successful WebSocket connection."""
        await self._register_node()
        # Cancel any existing heartbeat task before starting a new one
        if self._heartbeat_task:
            self._heartbeat_task.cancel()
            try:
                await self._heartbeat_task
            except asyncio.CancelledError:
                pass
        self._heartbeat_task = asyncio.create_task(
            self._heartbeat_loop()
        )

    async def _register_node(self) -> None:
        """Send node registration to coordinator."""
        message = {
            "type": "node_register",
            "data": {
                "node_id": self.node_id,
                "name": self.config.node_name,
                "hardware": self.hardware_info,
            },
        }
        await self.ws_client.send(message)
        logger.info("Node registered: %s", self.node_id)

    async def _heartbeat_loop(self) -> None:
        """Send periodic heartbeats with stats."""
        while self._running:
            try:
                await asyncio.sleep(self.config.heartbeat_interval)
                if self.ws_client.is_connected:
                    stats = get_system_stats()
                    await self.ws_client.send({
                        "type": "heartbeat",
                        "data": stats,
                    })
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.warning("Heartbeat error: %s", e)

    async def _handle_message(
        self, message: Dict[str, Any]
    ) -> None:
        """Handle incoming messages from coordinator."""
        msg_type = message.get("type", "")
        data = message.get("data", {})

        if msg_type == "run_task":
            await self._execute_task(data)
        elif msg_type == "cancel_task":
            task_id = data.get("task_id", "")
            self.task_runner.cancel_task(task_id)
        elif msg_type == "ping":
            await self.ws_client.send(
                {"type": "pong", "data": {}}
            )
        elif msg_type == "pong":
            pass  # Response to our heartbeat
        else:
            logger.debug(
                "Unhandled message type: %s", msg_type
            )

    async def _execute_task(
        self, task_data: Dict[str, Any]
    ) -> None:
        """Execute a task and report results."""
        task_id = task_data.get("task_id", "unknown")
        logger.info("Executing task: %s", task_id)

        # Run in thread pool to avoid blocking
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            None, self.task_runner.run_task, task_data
        )

        # Send result back to coordinator
        await self.ws_client.send({
            "type": "task_complete",
            "data": {
                "task_id": task_id,
                **result,
            },
        })
        logger.info(
            "Task %s completed (exit=%d)",
            task_id, result["exit_code"]
        )

    async def shutdown(self) -> None:
        """Graceful shutdown."""
        if not self._running:
            return

        self._running = False
        logger.info("Shutting down agent...")

        # Cancel heartbeat
        if self._heartbeat_task:
            self._heartbeat_task.cancel()
            try:
                await self._heartbeat_task
            except asyncio.CancelledError:
                pass

        # Notify coordinator
        if self.ws_client and self.ws_client.is_connected:
            try:
                await self.ws_client.send({
                    "type": "node_shutdown",
                    "data": {"node_id": self.node_id},
                })
            except Exception:
                pass
            await self.ws_client.close()

        # Cleanup
        self.task_runner.cleanup()
        logger.info("Agent shutdown complete")


def parse_args() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="SOL Harvest Provider Node Agent"
    )
    parser.add_argument(
        "--coordinator-url",
        default=None,
        help="WebSocket URL for the coordinator",
    )
    parser.add_argument(
        "--token",
        default=None,
        help="JWT auth token",
    )
    parser.add_argument(
        "--name",
        default=None,
        help="Node display name",
    )
    return parser.parse_args()


def main() -> None:
    """Main entry point."""
    args = parse_args()
    config = AgentConfig.from_env()

    # Override with CLI args if provided
    if args.coordinator_url:
        config.coordinator_url = args.coordinator_url
    if args.token:
        config.auth_token = args.token
    if args.name:
        config.node_name = args.name

    if not config.auth_token:
        print(
            "Error: auth token required. "
            "Set HARVEST_AUTH_TOKEN or use --token",
            file=sys.stderr,
        )
        sys.exit(1)

    agent = HarvestAgent(config)
    asyncio.run(agent.start())


if __name__ == "__main__":
    main()

"""WebSocket message handlers and dispatch."""
import logging
import uuid
from typing import Optional

from fastapi import WebSocket

from app.websocket.manager import ws_manager
from app.websocket.types import WSMessageType

logger = logging.getLogger(__name__)


async def dispatch_message(
    node_id: uuid.UUID,
    message_type: str,
    data: dict,
    websocket: WebSocket,
) -> None:
    """Route incoming WebSocket messages to appropriate handlers by type."""
    handlers = {
        WSMessageType.node_register: handle_node_register,
        WSMessageType.heartbeat: handle_heartbeat,
        WSMessageType.task_complete: handle_task_complete,
        WSMessageType.task_log: handle_task_log,
        WSMessageType.benchmark_result: handle_benchmark_result,
        WSMessageType.node_shutdown: handle_node_shutdown,
        WSMessageType.pong: handle_pong,
    }

    handler = handlers.get(message_type)
    if handler:
        await handler(node_id, data, websocket)
    else:
        await websocket.send_json({
            "type": WSMessageType.error,
            "data": {"message": f"Unknown message type: {message_type}"},
        })


async def handle_node_register(
    node_id: uuid.UUID, data: dict, websocket: WebSocket
) -> None:
    """Handle node registration message."""
    await ws_manager.connect(websocket, node_id)
    await websocket.send_json({
        "type": "node_register",
        "data": {"status": "registered", "node_id": str(node_id)},
    })


async def handle_heartbeat(
    node_id: uuid.UUID, data: dict, websocket: WebSocket
) -> None:
    """Handle heartbeat from a node."""
    await ws_manager.handle_heartbeat(node_id, data)
    await websocket.send_json({"type": "pong", "data": {}})


async def handle_task_complete(
    node_id: uuid.UUID, data: dict, websocket: WebSocket
) -> None:
    """Handle task completion notification from a node."""
    from sqlalchemy import select

    from app.database import async_session
    from app.models.task import Task
    from app.services.task_service import complete_task

    task_id_str = data.get("task_id")
    if not task_id_str:
        logger.warning("task_complete message missing task_id from node %s", node_id)
        return

    try:
        task_uuid = uuid.UUID(task_id_str)
    except (ValueError, TypeError):
        logger.warning("task_complete message has invalid task_id: %s", task_id_str)
        return

    output = data.get("output", "")
    error_log = data.get("error_log", "")
    exit_code = data.get("exit_code", 0)

    try:
        async with async_session() as db:
            # Verify the reporting node is assigned to this task
            result = await db.execute(
                select(Task).where(Task.id == task_uuid)
            )
            task = result.scalar_one_or_none()
            if not task or task.assigned_node_id != node_id:
                logger.warning(
                    "Node %s tried to complete task %s not assigned to it",
                    node_id,
                    task_uuid,
                )
                return

            await complete_task(
                db=db,
                task_id=task_uuid,
                output=output,
                error_log=error_log,
                exit_code=exit_code,
            )
        logger.info("Task %s completed with exit_code=%d", task_id_str, exit_code)
    except Exception as e:
        logger.error("Failed to complete task %s: %s", task_id_str, e)


async def handle_task_log(
    node_id: uuid.UUID, data: dict, websocket: WebSocket
) -> None:
    """Handle task log output from a node."""
    # Log streaming logic
    pass


async def handle_benchmark_result(
    node_id: uuid.UUID, data: dict, websocket: WebSocket
) -> None:
    """Handle benchmark results from a node."""
    pass


async def handle_node_shutdown(
    node_id: uuid.UUID, data: dict, websocket: WebSocket
) -> None:
    """Handle node shutdown notification."""
    await ws_manager.disconnect(node_id)


async def handle_pong(
    node_id: uuid.UUID, data: dict, websocket: WebSocket
) -> None:
    """Handle pong response from a node."""
    pass

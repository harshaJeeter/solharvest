"""Periodic checker that marks nodes as offline if heartbeat timeout exceeded."""
import asyncio
import logging

from sqlalchemy import select

from app.database import async_session
from app.models.task import Task
from app.services.node_service import deactivate_node, get_stale_nodes

logger = logging.getLogger(__name__)


async def check_heartbeats() -> None:
    """Check all online nodes for stale heartbeats and mark them offline.

    Also resets any tasks in 'running' state that are assigned to offline nodes
    back to 'pending' so they can be re-dispatched.
    """
    async with async_session() as db:
        stale_nodes = await get_stale_nodes(db)
        for node in stale_nodes:
            await deactivate_node(db, node.id)

            # Reset running tasks assigned to this offline node
            result = await db.execute(
                select(Task).where(
                    Task.assigned_node_id == node.id,
                    Task.status == "running",
                )
            )
            stuck_tasks = result.scalars().all()
            for task in stuck_tasks:
                task.status = "pending"
                task.assigned_node_id = None
                task.started_at = None
                logger.warning(
                    "Reset stuck task %s to pending (node %s went offline)",
                    task.id,
                    node.id,
                )

            if stuck_tasks:
                await db.commit()


async def heartbeat_checker_loop() -> None:
    """Run the heartbeat checker loop indefinitely."""
    while True:
        try:
            await check_heartbeats()
        except Exception:
            logger.exception("heartbeat check failed")
        await asyncio.sleep(30)

"""Background worker that processes pending tasks from the queue."""
import asyncio

from sqlalchemy import select

from app.database import async_session
from app.models.task import Task
from app.services.task_service import dispatch_task, find_best_node


async def process_pending_tasks() -> None:
    """Process pending tasks by finding available nodes and dispatching."""
    async with async_session() as db:
        # Get pending tasks ordered by creation time
        result = await db.execute(
            select(Task)
            .where(Task.status == "pending")
            .order_by(Task.created_at.asc())
            .limit(10)
        )
        pending_tasks = result.scalars().all()

        for task in pending_tasks:
            # Find best node for this task
            node = await find_best_node(db, task.resource_requirements)
            if node:
                await dispatch_task(db, task.id, node.id)


async def task_worker_loop() -> None:
    """Run the task worker loop indefinitely."""
    while True:
        try:
            await process_pending_tasks()
        except Exception:
            pass
        await asyncio.sleep(5)

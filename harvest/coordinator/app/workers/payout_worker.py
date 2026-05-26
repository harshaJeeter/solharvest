"""Automated payout processor for completed tasks."""
import asyncio

from sqlalchemy import select

from app.database import async_session
from app.models.task import Task
from app.models.transaction import Transaction
from app.services.payment_service import release_escrow


async def process_payouts() -> None:
    """Process payouts for completed tasks that have escrowed funds."""
    async with async_session() as db:
        # Find completed tasks with held escrows
        result = await db.execute(
            select(Transaction).where(
                Transaction.tx_type == "escrow",
                Transaction.status == "held",
            )
        )
        held_escrows = result.scalars().all()

        for escrow in held_escrows:
            if escrow.task_id:
                # Get the task to find the assigned node's owner
                task_result = await db.execute(
                    select(Task).where(Task.id == escrow.task_id)
                )
                task = task_result.scalar_one_or_none()

                if task and task.status == "completed" and task.assigned_node_id:
                    # Get the node to find the provider
                    from app.models.node import Node
                    node_result = await db.execute(
                        select(Node).where(Node.id == task.assigned_node_id)
                    )
                    node = node_result.scalar_one_or_none()

                    if node:
                        await release_escrow(db, task.id, node.owner_id)


async def payout_worker_loop() -> None:
    """Run the payout worker loop indefinitely."""
    while True:
        try:
            await process_payouts()
        except Exception:
            pass
        await asyncio.sleep(60)

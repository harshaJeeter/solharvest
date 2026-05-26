"""Task service for managing compute tasks."""
import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.node import Node
from app.models.task import Task
from app.models.user import User
from app.websocket.manager import ws_manager
from app.websocket.types import WSMessageType


async def create_task(
    db: AsyncSession,
    creator_id: uuid.UUID,
    title: str,
    task_type: str,
    command: str,
    payload: dict,
    docker_image: str = "python:3.11-slim",
    resource_requirements: Optional[dict] = None,
    timeout_minutes: int = 30,
) -> Task:
    """Create a new task and estimate cost."""
    hours = timeout_minutes / 60.0
    estimated_cost = hours * settings.TASK_PRICE_PER_HOUR_SOL

    task = Task(
        creator_id=creator_id,
        title=title,
        task_type=task_type,
        docker_image=docker_image,
        command=command,
        payload=payload,
        resource_requirements=resource_requirements,
        timeout_minutes=timeout_minutes,
        estimated_cost_sol=estimated_cost,
    )
    db.add(task)
    await db.commit()
    await db.refresh(task)
    return task


async def find_best_node(
    db: AsyncSession, resource_requirements: Optional[dict] = None
) -> Optional[Node]:
    """Find the best available node based on resources, reliability, and price."""
    query = select(Node).where(
        Node.status == "online",
        Node.current_tasks < Node.max_concurrent_tasks,
    )

    if resource_requirements:
        min_cpu = resource_requirements.get("cpu_cores", 0)
        min_ram = resource_requirements.get("ram_gb", 0)
        if min_cpu:
            query = query.where(Node.cpu_cores >= min_cpu)
        if min_ram:
            query = query.where(Node.ram_gb >= min_ram)

    # Order by reliability score descending, then price ascending
    query = query.order_by(Node.reliability_score.desc(), Node.price_per_hour_sol.asc())
    result = await db.execute(query)
    return result.scalars().first()


async def dispatch_task(
    db: AsyncSession, task_id: uuid.UUID, node_id: uuid.UUID
) -> Optional[Task]:
    """Dispatch a task to a specific node via WebSocket."""
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()
    if not task:
        return None

    task.assigned_node_id = node_id
    task.status = "running"
    task.started_at = datetime.now(timezone.utc)

    # Increment node's current task count
    node_result = await db.execute(select(Node).where(Node.id == node_id))
    node = node_result.scalar_one_or_none()
    if node:
        node.current_tasks += 1

    await db.commit()
    await db.refresh(task)

    # Send task to node via WebSocket
    await ws_manager.send_to_node(node_id, {
        "type": WSMessageType.run_task,
        "data": {
            "task_id": str(task.id),
            "docker_image": task.docker_image,
            "command": task.command,
            "payload": task.payload,
            "timeout_minutes": task.timeout_minutes,
        },
    })

    return task


async def complete_task(
    db: AsyncSession,
    task_id: uuid.UUID,
    output: Optional[str] = None,
    error_log: Optional[str] = None,
    exit_code: int = 0,
) -> Optional[Task]:
    """Complete a task, calculate actual cost, and update stats."""
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()
    if not task:
        return None

    task.status = "completed" if exit_code == 0 else "failed"
    task.output = output
    task.error_log = error_log
    task.exit_code = exit_code
    task.completed_at = datetime.now(timezone.utc)

    # Calculate actual cost based on runtime
    if task.started_at:
        duration = task.completed_at - task.started_at
        hours = duration.total_seconds() / 3600.0
        task.actual_cost_sol = hours * settings.TASK_PRICE_PER_HOUR_SOL
    else:
        task.actual_cost_sol = 0.0

    # Update node stats
    if task.assigned_node_id:
        node_result = await db.execute(select(Node).where(Node.id == task.assigned_node_id))
        node = node_result.scalar_one_or_none()
        if node:
            node.total_jobs_completed += 1
            node.current_tasks = max(0, node.current_tasks - 1)

    # Update user stats
    if exit_code == 0:
        creator_result = await db.execute(select(User).where(User.id == task.creator_id))
        creator = creator_result.scalar_one_or_none()
        if creator:
            creator.total_tasks_completed += 1

    await db.commit()
    await db.refresh(task)
    return task

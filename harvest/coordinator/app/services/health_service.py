"""Health service for monitoring nodes and platform."""
import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.node import Node
from app.models.task import Task
from app.models.user import User


async def check_node_health(db: AsyncSession, node_id: uuid.UUID) -> dict:
    """Check the health status of a specific node."""
    result = await db.execute(select(Node).where(Node.id == node_id))
    node = result.scalar_one_or_none()

    if not node:
        return {"status": "not_found", "node_id": str(node_id)}

    is_healthy = True
    issues = []

    # Check heartbeat
    if node.last_heartbeat:
        timeout = timedelta(seconds=settings.HEARTBEAT_TIMEOUT_SECONDS)
        if datetime.now(timezone.utc) - node.last_heartbeat > timeout:
            is_healthy = False
            issues.append("heartbeat_timeout")

    # Check missed heartbeats
    if node.missed_heartbeats >= settings.MAX_MISSED_HEARTBEATS:
        is_healthy = False
        issues.append("too_many_missed_heartbeats")

    return {
        "node_id": str(node_id),
        "status": node.status,
        "is_healthy": is_healthy,
        "issues": issues,
        "last_heartbeat": node.last_heartbeat.isoformat() if node.last_heartbeat else None,
        "missed_heartbeats": node.missed_heartbeats,
    }


async def get_platform_stats(db: AsyncSession) -> dict:
    """Get overall platform statistics."""
    total_users_result = await db.execute(select(func.count()).select_from(User))
    total_users = total_users_result.scalar()

    total_nodes_result = await db.execute(select(func.count()).select_from(Node))
    total_nodes = total_nodes_result.scalar()

    active_nodes_result = await db.execute(
        select(func.count()).select_from(Node).where(Node.status == "online")
    )
    active_nodes = active_nodes_result.scalar()

    total_tasks_result = await db.execute(select(func.count()).select_from(Task))
    total_tasks = total_tasks_result.scalar()

    completed_tasks_result = await db.execute(
        select(func.count()).select_from(Task).where(Task.status == "completed")
    )
    completed_tasks = completed_tasks_result.scalar()

    return {
        "total_users": total_users,
        "total_nodes": total_nodes,
        "active_nodes": active_nodes,
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
    }

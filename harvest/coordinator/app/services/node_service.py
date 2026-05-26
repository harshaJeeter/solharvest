"""Node service for managing compute nodes."""
import uuid
from datetime import datetime, timedelta, timezone
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.node import Node


async def register_node(
    db: AsyncSession,
    owner_id: uuid.UUID,
    machine_id: str,
    name: str,
    cpu_cores: int,
    cpu_model: str,
    ram_gb: float,
    disk_gb: float,
    os_info: str,
    version: str,
    gpu_model: Optional[str] = None,
    gpu_vram_gb: Optional[float] = None,
) -> Node:
    """Register a new compute node."""
    node = Node(
        machine_id=machine_id,
        owner_id=owner_id,
        name=name,
        cpu_cores=cpu_cores,
        cpu_model=cpu_model,
        ram_gb=ram_gb,
        disk_gb=disk_gb,
        gpu_model=gpu_model,
        gpu_vram_gb=gpu_vram_gb,
        os_info=os_info,
        version=version,
        status="online",
        last_heartbeat=datetime.now(timezone.utc),
    )
    db.add(node)
    await db.commit()
    await db.refresh(node)
    return node


async def update_node_status(
    db: AsyncSession, node_id: uuid.UUID, status: str
) -> Optional[Node]:
    """Update a node's status."""
    result = await db.execute(select(Node).where(Node.id == node_id))
    node = result.scalar_one_or_none()
    if node:
        node.status = status
        await db.commit()
        await db.refresh(node)
    return node


async def process_heartbeat(
    db: AsyncSession, node_id: uuid.UUID, data: dict
) -> Optional[Node]:
    """Process a heartbeat from a node."""
    result = await db.execute(select(Node).where(Node.id == node_id))
    node = result.scalar_one_or_none()
    if node:
        node.last_heartbeat = datetime.now(timezone.utc)
        node.missed_heartbeats = 0
        node.status = "online"
        await db.commit()
        await db.refresh(node)
    return node


async def get_stale_nodes(db: AsyncSession) -> List[Node]:
    """Get nodes that have exceeded the heartbeat timeout."""
    timeout = datetime.now(timezone.utc) - timedelta(
        seconds=settings.HEARTBEAT_TIMEOUT_SECONDS * settings.MAX_MISSED_HEARTBEATS
    )
    result = await db.execute(
        select(Node).where(
            Node.status == "online",
            Node.last_heartbeat < timeout,
        )
    )
    return list(result.scalars().all())


async def deactivate_node(db: AsyncSession, node_id: uuid.UUID) -> Optional[Node]:
    """Deactivate a node by setting its status to offline."""
    result = await db.execute(select(Node).where(Node.id == node_id))
    node = result.scalar_one_or_none()
    if node:
        node.status = "offline"
        await db.commit()
        await db.refresh(node)
    return node

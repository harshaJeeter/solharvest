"""Node management API endpoints."""
import uuid
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.database import get_db
from app.models.node import Node
from app.models.user import User
from app.schemas.node import NodeRegister, NodeResponse, NodeUpdate

router = APIRouter(tags=["nodes"])


@router.get("/", response_model=List[NodeResponse])
async def list_user_nodes(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List all nodes owned by the current user."""
    result = await db.execute(select(Node).where(Node.owner_id == current_user.id))
    nodes = result.scalars().all()
    return nodes


@router.post("/register", response_model=NodeResponse, status_code=status.HTTP_201_CREATED)
async def register_node(
    node_data: NodeRegister,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Register a new compute node."""
    # Check if machine_id already exists
    result = await db.execute(select(Node).where(Node.machine_id == node_data.machine_id))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Node with this machine_id already registered",
        )

    node = Node(
        machine_id=node_data.machine_id,
        owner_id=current_user.id,
        name=node_data.name,
        cpu_cores=node_data.cpu_cores,
        cpu_model=node_data.cpu_model,
        ram_gb=node_data.ram_gb,
        disk_gb=node_data.disk_gb,
        gpu_model=node_data.gpu_model,
        gpu_vram_gb=node_data.gpu_vram_gb,
        os_info=node_data.os_info,
        version=node_data.version,
    )
    db.add(node)
    await db.commit()
    await db.refresh(node)

    # Mark user as provider
    current_user.is_provider = True
    await db.commit()

    return node


@router.get("/available", response_model=List[NodeResponse])
async def list_available_nodes(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List all online nodes available for task assignment."""
    result = await db.execute(select(Node).where(Node.status == "online"))
    nodes = result.scalars().all()
    return nodes


@router.put("/{node_id}", response_model=NodeResponse)
async def update_node(
    node_id: uuid.UUID,
    update_data: NodeUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update node settings."""
    result = await db.execute(
        select(Node).where(Node.id == node_id, Node.owner_id == current_user.id)
    )
    node = result.scalar_one_or_none()

    if not node:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Node not found",
        )

    if update_data.name is not None:
        node.name = update_data.name
    if update_data.price_per_hour_sol is not None:
        node.price_per_hour_sol = update_data.price_per_hour_sol

    await db.commit()
    await db.refresh(node)
    return node


@router.delete("/{node_id}", status_code=status.HTTP_204_NO_CONTENT)
async def deactivate_node(
    node_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Deactivate a node."""
    result = await db.execute(
        select(Node).where(Node.id == node_id, Node.owner_id == current_user.id)
    )
    node = result.scalar_one_or_none()

    if not node:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Node not found",
        )

    node.status = "offline"
    await db.commit()

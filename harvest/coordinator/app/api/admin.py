"""Admin API endpoints."""
from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_admin
from app.database import get_db
from app.models.node import Node
from app.models.user import User
from app.schemas.node import NodeResponse
from app.schemas.user import UserResponse

router = APIRouter(tags=["admin"])


@router.get("/nodes", response_model=List[NodeResponse])
async def list_all_nodes(
    admin_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """List all nodes (admin only)."""
    result = await db.execute(select(Node))
    nodes = result.scalars().all()
    return nodes


@router.get("/users", response_model=List[UserResponse])
async def list_all_users(
    admin_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """List all users (admin only)."""
    result = await db.execute(select(User))
    users = result.scalars().all()
    return users

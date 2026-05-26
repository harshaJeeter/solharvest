"""Main API router aggregating all sub-routers."""
from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.admin import router as admin_router
from app.api.auth import router as auth_router
from app.api.nodes import router as nodes_router
from app.api.payments import router as payments_router
from app.api.tasks import router as tasks_router
from app.database import get_db
from app.models.node import Node
from app.models.task import Task
from app.models.user import User

router = APIRouter()

# Include sub-routers
router.include_router(auth_router, prefix="/auth")
router.include_router(nodes_router, prefix="/nodes")
router.include_router(tasks_router, prefix="/tasks")
router.include_router(payments_router, prefix="/payments")
router.include_router(admin_router, prefix="/admin")


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "sol-harvest-coordinator"}


@router.get("/stats")
async def get_platform_stats(db: AsyncSession = Depends(get_db)):
    """Get public platform statistics."""
    total_users_result = await db.execute(select(func.count()).select_from(User))
    total_users = total_users_result.scalar()

    total_nodes_result = await db.execute(select(func.count()).select_from(Node))
    total_nodes = total_nodes_result.scalar()

    active_nodes_result = await db.execute(
        select(func.count()).select_from(Node).where(Node.status == "online")
    )
    active_nodes = active_nodes_result.scalar()

    completed_tasks_result = await db.execute(
        select(func.count()).select_from(Task).where(Task.status == "completed")
    )
    total_tasks_completed = completed_tasks_result.scalar()

    return {
        "total_users": total_users,
        "total_nodes": total_nodes,
        "active_nodes": active_nodes,
        "total_tasks_completed": total_tasks_completed,
    }

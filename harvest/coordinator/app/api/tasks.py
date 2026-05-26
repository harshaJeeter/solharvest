"""Task management API endpoints."""
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.config import settings
from app.database import get_db
from app.models.task import Task
from app.models.user import User
from app.schemas.task import TaskCreate, TaskListResponse, TaskResponse

router = APIRouter(tags=["tasks"])


@router.post("/create", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    task_data: TaskCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new compute task and estimate cost."""
    # Estimate cost based on timeout and base rate
    hours = task_data.timeout_minutes / 60.0
    estimated_cost = hours * settings.TASK_PRICE_PER_HOUR_SOL

    # Check if user has sufficient balance
    if current_user.wallet_balance_sol < estimated_cost:
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail="Insufficient balance to cover estimated task cost",
        )

    # Deduct estimated cost as escrow hold
    current_user.wallet_balance_sol -= estimated_cost

    task = Task(
        creator_id=current_user.id,
        title=task_data.title,
        task_type=task_data.task_type,
        docker_image=task_data.docker_image,
        command=task_data.command,
        payload=task_data.payload,
        resource_requirements=task_data.resource_requirements,
        timeout_minutes=task_data.timeout_minutes,
        estimated_cost_sol=estimated_cost,
    )
    db.add(task)
    await db.commit()
    await db.refresh(task)

    return task


@router.get("/", response_model=TaskListResponse)
async def list_tasks(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List current user's tasks with pagination."""
    # Get total count
    count_result = await db.execute(
        select(func.count()).select_from(Task).where(Task.creator_id == current_user.id)
    )
    total = count_result.scalar()

    # Get paginated results
    offset = (page - 1) * per_page
    result = await db.execute(
        select(Task)
        .where(Task.creator_id == current_user.id)
        .order_by(Task.created_at.desc())
        .offset(offset)
        .limit(per_page)
    )
    tasks = result.scalars().all()

    return TaskListResponse(tasks=tasks, total=total, page=page, per_page=per_page)


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get task details including output."""
    result = await db.execute(
        select(Task).where(Task.id == task_id, Task.creator_id == current_user.id)
    )
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )

    return task


@router.post("/{task_id}/cancel", response_model=TaskResponse)
async def cancel_task(
    task_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Cancel a pending or running task."""
    result = await db.execute(
        select(Task).where(Task.id == task_id, Task.creator_id == current_user.id)
    )
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )

    if task.status not in ("pending", "running"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only cancel pending or running tasks",
        )

    task.status = "cancelled"
    await db.commit()
    await db.refresh(task)

    return task

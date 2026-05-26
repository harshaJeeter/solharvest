"""Task-related Pydantic schemas."""
import uuid
from datetime import datetime
from typing import Dict, List, Optional

from pydantic import BaseModel


class TaskCreate(BaseModel):
    """Schema for creating a new task."""
    title: str
    task_type: str
    docker_image: str = "python:3.11-slim"
    command: str
    payload: Dict = {}
    resource_requirements: Optional[Dict] = None
    timeout_minutes: int = 30


class TaskResponse(BaseModel):
    """Schema for task response."""
    id: uuid.UUID
    creator_id: uuid.UUID
    assigned_node_id: Optional[uuid.UUID] = None
    title: str
    task_type: str
    status: str = "pending"
    payload: Optional[Dict] = None
    resource_requirements: Optional[Dict] = None
    docker_image: Optional[str] = None
    command: Optional[str] = None
    timeout_minutes: int = 60
    estimated_cost_sol: float = 0.0
    actual_cost_sol: Optional[float] = None
    output: Optional[str] = None
    error_log: Optional[str] = None
    exit_code: Optional[int] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class TaskListResponse(BaseModel):
    """Schema for paginated task list."""
    tasks: List[TaskResponse]
    total: int
    page: int
    per_page: int

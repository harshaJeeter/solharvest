"""Node-related Pydantic schemas."""
import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class NodeRegister(BaseModel):
    """Schema for registering a new node."""
    machine_id: str
    name: str
    cpu_cores: int
    cpu_model: str
    ram_gb: float
    disk_gb: float
    gpu_model: Optional[str] = None
    gpu_vram_gb: Optional[float] = None
    os_info: str
    version: str


class NodeResponse(BaseModel):
    """Schema for node response."""
    id: uuid.UUID
    machine_id: str
    owner_id: uuid.UUID
    name: str
    cpu_cores: int
    cpu_model: str
    ram_gb: float
    disk_gb: float
    gpu_model: Optional[str] = None
    gpu_vram_gb: Optional[float] = None
    os_info: str
    benchmark_score: float = 0.0
    status: str = "offline"
    is_verified: bool = False
    version: str = "0.0.0"
    price_per_hour_sol: float = 0.1
    last_heartbeat: Optional[datetime] = None
    missed_heartbeats: int = 0
    uptime_seconds: int = 0
    total_jobs_completed: int = 0
    reliability_score: float = 1.0
    created_at: datetime

    model_config = {"from_attributes": True}


class NodeUpdate(BaseModel):
    """Schema for updating a node."""
    name: Optional[str] = None
    price_per_hour_sol: Optional[float] = None

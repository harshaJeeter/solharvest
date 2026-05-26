"""Node model."""
import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Node(Base):
    """Compute node registered by a provider."""

    __tablename__ = "nodes"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    machine_id: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    owner_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    cpu_cores: Mapped[int] = mapped_column(Integer, nullable=False)
    cpu_model: Mapped[str] = mapped_column(String(255), nullable=False)
    ram_gb: Mapped[float] = mapped_column(Float, nullable=False)
    disk_gb: Mapped[float] = mapped_column(Float, nullable=False)
    gpu_model: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    gpu_vram_gb: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    os_info: Mapped[str] = mapped_column(String(255), nullable=False)
    benchmark_score: Mapped[float] = mapped_column(Float, default=0.0)
    status: Mapped[str] = mapped_column(String(20), default="offline", index=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    version: Mapped[str] = mapped_column(String(20), default="0.0.0")
    price_per_hour_sol: Mapped[float] = mapped_column(Float, default=0.1)
    last_heartbeat: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    missed_heartbeats: Mapped[int] = mapped_column(Integer, default=0)
    uptime_seconds: Mapped[int] = mapped_column(Integer, default=0)
    total_jobs_completed: Mapped[int] = mapped_column(Integer, default=0)
    reliability_score: Mapped[float] = mapped_column(Float, default=1.0)
    current_tasks: Mapped[int] = mapped_column(Integer, default=0)
    max_concurrent_tasks: Mapped[int] = mapped_column(Integer, default=2)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Relationships
    owner = relationship("User", back_populates="nodes", lazy="selectin")
    tasks = relationship("Task", back_populates="assigned_node", lazy="selectin")
    ratings = relationship("Rating", back_populates="node", lazy="selectin")

    def __repr__(self) -> str:
        return f"<Node {self.name} ({self.machine_id})>"

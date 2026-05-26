"""Task model."""
import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSON, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Task(Base):
    """Compute task submitted by a user."""

    __tablename__ = "tasks"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    creator_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    assigned_node_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("nodes.id"), nullable=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    task_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(20), default="pending", index=True)
    payload: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    resource_requirements: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    docker_image: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    command: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    timeout_minutes: Mapped[int] = mapped_column(Integer, default=60)
    estimated_cost_sol: Mapped[float] = mapped_column(Float, default=0.0)
    actual_cost_sol: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    output: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    error_log: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    exit_code: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Relationships
    creator = relationship("User", back_populates="tasks", foreign_keys=[creator_id], lazy="selectin")
    assigned_node = relationship("Node", back_populates="tasks", lazy="selectin")
    transactions = relationship("Transaction", back_populates="task", lazy="selectin")
    ratings = relationship("Rating", back_populates="task", lazy="selectin")

    def __repr__(self) -> str:
        return f"<Task {self.title} ({self.status})>"

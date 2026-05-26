"""Agent configuration loaded from environment variables."""
import os
from typing import Optional

from pydantic import BaseModel, Field


class AgentConfig(BaseModel):
    """Configuration for the SOL Harvest provider node agent."""

    coordinator_url: str = Field(
        default="ws://localhost:8000/ws",
        description="WebSocket URL for the coordinator server",
    )
    auth_token: str = Field(
        default="",
        description="JWT auth token for coordinator authentication",
    )
    node_name: str = Field(
        default="harvest-node",
        description="Human-readable name for this node",
    )
    heartbeat_interval: int = Field(
        default=30,
        description="Seconds between heartbeat messages",
    )
    docker_network: str = Field(
        default="none",
        description="Docker network mode for task containers",
    )
    max_concurrent_tasks: int = Field(
        default=2,
        description="Maximum number of tasks to run concurrently",
    )
    gpu_enabled: bool = Field(
        default=False,
        description="Whether GPU passthrough is enabled",
    )
    task_timeout_seconds: int = Field(
        default=3600,
        description="Default timeout for tasks in seconds",
    )
    log_level: str = Field(
        default="INFO",
        description="Logging level",
    )

    @classmethod
    def from_env(cls) -> "AgentConfig":
        """Load configuration from environment variables."""
        return cls(
            coordinator_url=os.environ.get("HARVEST_COORDINATOR_URL", "ws://localhost:8000/ws"),
            auth_token=os.environ.get("HARVEST_AUTH_TOKEN", ""),
            node_name=os.environ.get("HARVEST_NODE_NAME", "harvest-node"),
            heartbeat_interval=int(os.environ.get("HARVEST_HEARTBEAT_INTERVAL", "30")),
            docker_network=os.environ.get("HARVEST_DOCKER_NETWORK", "none"),
            max_concurrent_tasks=int(os.environ.get("HARVEST_MAX_CONCURRENT_TASKS", "2")),
            gpu_enabled=os.environ.get("HARVEST_GPU_ENABLED", "false").lower() == "true",
            task_timeout_seconds=int(os.environ.get("HARVEST_TASK_TIMEOUT", "3600")),
            log_level=os.environ.get("HARVEST_LOG_LEVEL", "INFO"),
        )

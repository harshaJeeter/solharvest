"""WebSocket message types and models."""
from datetime import datetime
from enum import Enum
from typing import Dict, Optional

from pydantic import BaseModel


class WSMessageType(str, Enum):
    """WebSocket message types."""
    node_register = "node_register"
    heartbeat = "heartbeat"
    task_complete = "task_complete"
    task_log = "task_log"
    benchmark_result = "benchmark_result"
    node_shutdown = "node_shutdown"
    run_task = "run_task"
    cancel_task = "cancel_task"
    update_config = "update_config"
    ping = "ping"
    pong = "pong"
    error = "error"


class WSMessage(BaseModel):
    """WebSocket message model."""
    type: str
    data: Dict = {}
    timestamp: Optional[datetime] = None

"""Docker-based task execution for the provider node agent."""
import logging
import threading
import time
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


class TaskRunner:
    """Runs compute tasks in Docker containers with resource isolation."""

    def __init__(self, docker_client=None):
        self._client = docker_client
        self._lock = threading.Lock()
        self._active_containers: Dict[str, Any] = {}

        if self._client is None:
            try:
                import docker
                self._client = docker.from_env()
            except Exception as e:
                logger.warning("Docker not available: %s", e)

    def run_task(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a task in a Docker container.

        Args:
            task_data: Dictionary containing docker_image, command,
                      timeout_minutes, and resource requirements.

        Returns:
            Dictionary with exit_code, output, error_log, and duration_seconds.
        """
        if not self._client:
            return {
                "exit_code": -1,
                "output": "",
                "error_log": "Docker is not available",
                "duration_seconds": 0,
            }

        docker_image = task_data.get("docker_image", "python:3.11-slim")
        command = task_data.get("command", "")
        timeout_minutes = task_data.get("timeout_minutes", 60)
        task_id = task_data.get("task_id", "unknown")
        resources = task_data.get("resource_requirements", {}) or {}

        # Resource limits
        cpu_cores = resources.get("cpu_cores", 2)
        memory_mb = resources.get("memory_mb", 512)
        gpu_enabled = resources.get("gpu", False)

        start_time = time.time()
        container = None

        try:
            # Pull image
            logger.info("Pulling image: %s", docker_image)
            self._client.images.pull(docker_image)

            # Container configuration with security hardening
            container_kwargs = {
                "image": docker_image,
                "command": command,
                "detach": True,
                "cpu_period": 100000,
                "cpu_quota": cpu_cores * 100000,
                "mem_limit": f"{memory_mb}m",
                "network_mode": "none",
                "read_only": True,
                "tmpfs": {"/tmp": "", "/var/tmp": ""},
                "cap_drop": ["ALL"],
                "user": "nobody",
                "security_opt": ["no-new-privileges"],
                "labels": {"harvest.task_id": str(task_id)},
            }

            # GPU passthrough
            if gpu_enabled:
                container_kwargs["runtime"] = "nvidia"
                container_kwargs["environment"] = ["NVIDIA_VISIBLE_DEVICES=all"]

            # Create and start container
            container = self._client.containers.run(**container_kwargs)
            with self._lock:
                self._active_containers[str(task_id)] = container

            # Wait for completion with timeout
            timeout_seconds = timeout_minutes * 60
            result = container.wait(timeout=timeout_seconds)
            exit_code = result.get("StatusCode", -1)

            # Capture logs
            stdout = container.logs(stdout=True, stderr=False).decode("utf-8", errors="replace")
            stderr = container.logs(stdout=False, stderr=True).decode("utf-8", errors="replace")

            duration = time.time() - start_time

            # Cleanup
            try:
                container.remove(force=True)
            except Exception:
                pass

            with self._lock:
                self._active_containers.pop(str(task_id), None)

            return {
                "exit_code": exit_code,
                "output": stdout[-10000:] if len(stdout) > 10000 else stdout,
                "error_log": stderr[-5000:] if len(stderr) > 5000 else stderr,
                "duration_seconds": round(duration, 2),
            }

        except Exception as e:
            duration = time.time() - start_time
            logger.error("Task execution failed: %s", e)

            # Kill the container on timeout or any failure
            if container is not None:
                try:
                    container.stop(timeout=5)
                except Exception:
                    pass
                try:
                    container.remove(force=True)
                except Exception:
                    pass

            with self._lock:
                self._active_containers.pop(str(task_id), None)
            return {
                "exit_code": -1,
                "output": "",
                "error_log": str(e),
                "duration_seconds": round(duration, 2),
            }

    def cancel_task(self, task_id: str) -> bool:
        """Stop a running container for the given task."""
        with self._lock:
            container = self._active_containers.get(task_id)
        if container:
            try:
                container.stop(timeout=10)
                container.remove(force=True)
                with self._lock:
                    self._active_containers.pop(task_id, None)
                logger.info("Cancelled task: %s", task_id)
                return True
            except Exception as e:
                logger.error("Failed to cancel task %s: %s", task_id, e)
        return False

    def cleanup(self) -> None:
        """Remove all harvest containers."""
        if not self._client:
            return

        try:
            containers = self._client.containers.list(
                all=True,
                filters={"label": "harvest.task_id"},
            )
            for container in containers:
                try:
                    container.remove(force=True)
                except Exception:
                    pass
            logger.info("Cleaned up %d harvest containers", len(containers))
        except Exception as e:
            logger.error("Cleanup failed: %s", e)

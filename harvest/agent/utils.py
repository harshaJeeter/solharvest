"""Helper utilities for the provider node agent."""
import asyncio
import functools
import logging
import sys
from typing import Any, Callable, TypeVar

logger = logging.getLogger(__name__)

T = TypeVar("T")


def setup_logging(level: str = "INFO") -> None:
    """Configure basic logging with timestamp and level."""
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        stream=sys.stdout,
    )


def retry_async(max_retries: int = 3, backoff: float = 1.0):
    """Decorator for retrying async operations with exponential backoff.

    Args:
        max_retries: Maximum number of retry attempts.
        backoff: Initial backoff delay in seconds (doubles each retry).
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            delay = backoff
            last_exception = None

            for attempt in range(max_retries + 1):
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt < max_retries:
                        logger.warning(
                            "Attempt %d/%d failed for %s: %s. Retrying in %.1fs...",
                            attempt + 1,
                            max_retries + 1,
                            func.__name__,
                            e,
                            delay,
                        )
                        await asyncio.sleep(delay)
                        delay *= 2
                    else:
                        logger.error(
                            "All %d attempts failed for %s: %s",
                            max_retries + 1,
                            func.__name__,
                            e,
                        )

            raise last_exception

        return wrapper
    return decorator


def cleanup_docker() -> None:
    """Remove stopped harvest containers."""
    try:
        import docker
        client = docker.from_env()
        containers = client.containers.list(
            all=True,
            filters={"label": "harvest.task_id", "status": "exited"},
        )
        for container in containers:
            try:
                container.remove(force=True)
            except Exception:
                pass
        if containers:
            logger.info("Removed %d stopped harvest containers", len(containers))
    except Exception as e:
        logger.debug("Docker cleanup skipped: %s", e)

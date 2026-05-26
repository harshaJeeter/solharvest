"""Rate limiting helpers using slowapi."""
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.config import settings

# Create a limiter instance
limiter = Limiter(key_func=get_remote_address)


def get_rate_limit_string() -> str:
    """Get the rate limit string based on settings."""
    return f"{settings.RATE_LIMIT_PER_MINUTE}/minute"


def get_limiter() -> Limiter:
    """Get the rate limiter instance."""
    return limiter

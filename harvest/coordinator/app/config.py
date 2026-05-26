"""Application configuration using Pydantic Settings."""
from typing import List

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Application
    APP_NAME: str = "SOL Harvest"
    DEBUG: bool = False
    API_PREFIX: str = "/api/v1"

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://harvest:harvest_secret@db:5432/harvest"

    # Redis
    REDIS_URL: str = "redis://redis:6379/0"

    # JWT
    JWT_SECRET: str = "dev-secret-change-me"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Solana
    SOLANA_RPC_URL: str = "https://api.devnet.solana.com"
    PLATFORM_WALLET_ADDRESS: str = ""
    PLATFORM_WALLET_SECRET: str = ""
    PLATFORM_FEE_PERCENT: float = 5.0
    MIN_PAYOUT_SOL: float = 0.01
    ESCROW_ACCOUNT_SEED: str = "sol-harvest-escrow"

    # Task Limits
    MAX_TASK_DURATION_MINUTES: int = 480
    MAX_TASK_MEMORY_MB: int = 8192
    MAX_TASK_CPU_CORES: int = 8
    TASK_PRICE_PER_HOUR_SOL: float = 0.1

    # Node Health
    HEARTBEAT_TIMEOUT_SECONDS: int = 60
    MAX_MISSED_HEARTBEATS: int = 3

    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60

    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "extra": "ignore"}


settings = Settings()

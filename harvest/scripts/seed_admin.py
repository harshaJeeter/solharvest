"""Seed the database with an admin user."""
import asyncio
import os
import secrets
import string
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "coordinator"))

from app.config import settings  # noqa: E402
from app.database import async_session, engine  # noqa: E402
from app.models.user import User  # noqa: E402


async def seed_admin():
    """Create the default admin user if it does not exist."""
    from passlib.context import CryptContext

    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

    password = os.environ.get("ADMIN_PASSWORD")
    if not password:
        # Generate a secure random password
        alphabet = string.ascii_letters + string.digits + string.punctuation
        password = ''.join(secrets.choice(alphabet) for _ in range(16))
        print(f"Generated admin password: {password}")

    async with async_session() as session:
        from sqlalchemy import select

        result = await session.execute(
            select(User).where(User.email == "admin@solharvest.io")
        )
        existing = result.scalar_one_or_none()
        if existing:
            print("Admin user already exists.")
            return

        admin = User(
            email="admin@solharvest.io",
            username="admin",
            hashed_password=pwd_context.hash(password),
            is_active=True,
            is_admin=True,
        )
        session.add(admin)
        await session.commit()
        print("Admin user created: admin@solharvest.io")


if __name__ == "__main__":
    asyncio.run(seed_admin())

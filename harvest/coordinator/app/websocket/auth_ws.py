"""WebSocket authentication via token query parameter or first message."""
import asyncio
import json
import uuid
from typing import Optional

from fastapi import WebSocket
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import async_session
from app.models.user import User
from app.services.auth_service import decode_token


async def authenticate_websocket(websocket: WebSocket) -> Optional[User]:
    """Authenticate a WebSocket connection via token query parameter or first message.

    Returns the authenticated user or None if authentication fails.
    """
    token = websocket.query_params.get("token")

    # If no token in query params, wait for auth message
    if not token:
        try:
            raw = await asyncio.wait_for(websocket.receive_text(), timeout=10.0)
            data = json.loads(raw)
            if data.get("type") == "auth":
                token = data.get("data", {}).get("token")
        except (asyncio.TimeoutError, json.JSONDecodeError, Exception):
            return None

    if not token:
        return None

    payload = decode_token(token)
    if payload is None:
        return None

    user_id = payload.get("sub")
    if user_id is None:
        return None

    try:
        user_uuid = uuid.UUID(user_id)
    except ValueError:
        return None

    async with async_session() as db:
        result = await db.execute(select(User).where(User.id == user_uuid))
        user = result.scalar_one_or_none()

    if user is None or not user.is_active:
        return None

    return user

"""Tests for WebSocket endpoint."""
import os

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite://")
os.environ.setdefault("JWT_SECRET", "test-secret-key")
os.environ.setdefault("DEBUG", "true")

from starlette.testclient import TestClient

from app.main import app


def test_websocket_connect():
    """WebSocket connection with valid token is established and can communicate."""
    with TestClient(app) as client:
        # Register a user to get a valid token
        reg_response = client.post(
            "/api/v1/auth/register",
            json={
                "email": "wsuser1@example.com",
                "username": "wsuser1",
                "password": "testpass123",
            },
        )
        token = reg_response.json()["access_token"]

        with client.websocket_connect(f"/ws?token={token}") as ws:
            # Connection is established - send a heartbeat
            ws.send_json({"type": "heartbeat", "data": {"cpu_percent": 25.0}})
            response = ws.receive_json()
            assert response["type"] == "pong"


def test_websocket_heartbeat():
    """Sending heartbeat message receives pong response."""
    with TestClient(app) as client:
        # Register a user to get a valid token
        reg_response = client.post(
            "/api/v1/auth/register",
            json={
                "email": "wsuser2@example.com",
                "username": "wsuser2",
                "password": "testpass123",
            },
        )
        token = reg_response.json()["access_token"]

        with client.websocket_connect(f"/ws?token={token}") as ws:
            ws.send_json({
                "type": "heartbeat",
                "data": {"cpu_percent": 50.0, "ram_percent": 60.0},
            })
            response = ws.receive_json()
            assert response["type"] == "pong"


def test_websocket_no_token():
    """WebSocket connection without token receives auth error."""
    with TestClient(app) as client:
        with client.websocket_connect("/ws") as ws:
            # Should receive an error message
            response = ws.receive_json()
            assert response["type"] == "error"
            assert "Authentication failed" in response["data"]["message"]

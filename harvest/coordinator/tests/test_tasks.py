"""Tests for task management endpoints."""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_task(client: AsyncClient, test_user):
    """POST /api/v1/tasks/create returns 201."""
    user, token = test_user
    response = await client.post(
        "/api/v1/tasks/create",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": "Test Computation",
            "task_type": "compute",
            "docker_image": "python:3.11-slim",
            "command": "python -c 'print(2+2)'",
            "payload": {"data": "test"},
            "timeout_minutes": 10,
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Computation"
    assert data["task_type"] == "compute"
    assert data["status"] == "pending"
    assert data["estimated_cost_sol"] > 0


@pytest.mark.asyncio
async def test_list_tasks(client: AsyncClient, test_user):
    """GET /api/v1/tasks/ returns 200 with paginated list."""
    user, token = test_user

    # Create a task first
    await client.post(
        "/api/v1/tasks/create",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": "Task for listing",
            "task_type": "compute",
            "command": "echo hello",
            "timeout_minutes": 5,
        },
    )

    response = await client.get(
        "/api/v1/tasks/",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "tasks" in data
    assert "total" in data
    assert data["total"] >= 1


@pytest.mark.asyncio
async def test_get_task_by_id(client: AsyncClient, test_user):
    """GET /api/v1/tasks/{id} returns 200 with task details."""
    user, token = test_user

    # Create a task
    create_response = await client.post(
        "/api/v1/tasks/create",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": "Task to retrieve",
            "task_type": "compute",
            "command": "echo test",
            "timeout_minutes": 5,
        },
    )
    task_id = create_response.json()["id"]

    # Get the task
    response = await client.get(
        f"/api/v1/tasks/{task_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == task_id
    assert data["title"] == "Task to retrieve"


@pytest.mark.asyncio
async def test_cancel_pending_task(client: AsyncClient, test_user):
    """POST /api/v1/tasks/{id}/cancel returns 200 for pending task."""
    user, token = test_user

    # Create a task
    create_response = await client.post(
        "/api/v1/tasks/create",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": "Task to cancel",
            "task_type": "compute",
            "command": "sleep 600",
            "timeout_minutes": 60,
        },
    )
    task_id = create_response.json()["id"]

    # Cancel the task
    response = await client.post(
        f"/api/v1/tasks/{task_id}/cancel",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "cancelled"


@pytest.mark.asyncio
async def test_create_task_unauthorized(client: AsyncClient):
    """POST /api/v1/tasks/create without token returns 401 or 403."""
    response = await client.post(
        "/api/v1/tasks/create",
        json={
            "title": "Unauthorized Task",
            "task_type": "compute",
            "command": "echo hack",
            "timeout_minutes": 5,
        },
    )
    assert response.status_code in (401, 403)

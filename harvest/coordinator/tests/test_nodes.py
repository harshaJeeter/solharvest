"""Tests for node management endpoints."""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_register_node(client: AsyncClient, test_user):
    """POST /api/v1/nodes/register with hardware info returns 201."""
    user, token = test_user
    response = await client.post(
        "/api/v1/nodes/register",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "machine_id": "machine-001",
            "name": "My Compute Node",
            "cpu_cores": 8,
            "cpu_model": "Intel i7-12700K",
            "ram_gb": 32.0,
            "disk_gb": 500.0,
            "gpu_model": "NVIDIA RTX 3080",
            "gpu_vram_gb": 10.0,
            "os_info": "Ubuntu 22.04",
            "version": "0.1.0",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["machine_id"] == "machine-001"
    assert data["name"] == "My Compute Node"
    assert data["cpu_cores"] == 8
    assert data["ram_gb"] == 32.0


@pytest.mark.asyncio
async def test_list_user_nodes(client: AsyncClient, test_user):
    """GET /api/v1/nodes/ returns 200 with a list of nodes."""
    user, token = test_user

    # Register a node first
    await client.post(
        "/api/v1/nodes/register",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "machine_id": "machine-list-001",
            "name": "Node for Listing",
            "cpu_cores": 4,
            "cpu_model": "AMD Ryzen 5",
            "ram_gb": 16.0,
            "disk_gb": 256.0,
            "os_info": "Ubuntu 20.04",
            "version": "0.1.0",
        },
    )

    # List nodes
    response = await client.get(
        "/api/v1/nodes/",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1


@pytest.mark.asyncio
async def test_list_available_nodes(client: AsyncClient, test_user):
    """GET /api/v1/nodes/available returns 200."""
    user, token = test_user
    response = await client.get(
        "/api/v1/nodes/available",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


@pytest.mark.asyncio
async def test_update_node(client: AsyncClient, test_user):
    """PUT /api/v1/nodes/{id} returns 200 with updated data."""
    user, token = test_user

    # Register a node first
    reg_response = await client.post(
        "/api/v1/nodes/register",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "machine_id": "machine-update-001",
            "name": "Original Name",
            "cpu_cores": 4,
            "cpu_model": "AMD Ryzen 5",
            "ram_gb": 16.0,
            "disk_gb": 256.0,
            "os_info": "Ubuntu 20.04",
            "version": "0.1.0",
        },
    )
    node_id = reg_response.json()["id"]

    # Update the node
    response = await client.put(
        f"/api/v1/nodes/{node_id}",
        headers={"Authorization": f"Bearer {token}"},
        json={"name": "Updated Name", "price_per_hour_sol": 0.25},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Name"
    assert data["price_per_hour_sol"] == 0.25


@pytest.mark.asyncio
async def test_register_node_unauthorized(client: AsyncClient):
    """POST /api/v1/nodes/register without token returns 401 or 403."""
    response = await client.post(
        "/api/v1/nodes/register",
        json={
            "machine_id": "machine-noauth",
            "name": "Unauthorized Node",
            "cpu_cores": 4,
            "cpu_model": "Intel i5",
            "ram_gb": 8.0,
            "disk_gb": 128.0,
            "os_info": "Windows 11",
            "version": "0.1.0",
        },
    )
    assert response.status_code in (401, 403)

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_check_endpoint(async_client: AsyncClient) -> None:
    """Verify GET /health returns 200 OK with correct schema."""
    response = await async_client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "environment" in data
    assert "version" in data
    assert "timestamp" in data

    # Also test via versioned prefix /api/v1/health
    v1_response = await async_client.get("/api/v1/health")
    assert v1_response.status_code == 200
    assert v1_response.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_database_health_check_endpoint(async_client: AsyncClient) -> None:
    """Verify GET /health/database connects to active database."""
    response = await async_client.get("/health/database")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["database"] == "connected"
    assert isinstance(data["latency_ms"], float)
    assert data["latency_ms"] >= 0.0

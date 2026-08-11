import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_application_startup_and_openapi(async_client: AsyncClient) -> None:
    """Verify that the FastAPI application initializes correctly and serves OpenAPI docs."""
    response = await async_client.get("/docs")
    assert response.status_code == 200
    assert "Swagger UI" in response.text

    openapi_response = await async_client.get("/api/v1/openapi.json")
    assert openapi_response.status_code == 200
    data = openapi_response.json()
    assert data["info"]["title"] == "Smart Classroom Attendance System"
    assert "paths" in data

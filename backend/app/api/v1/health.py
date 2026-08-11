from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException, status
from app.core.config import settings
from app.core.database import check_database_connection
from app.schemas.health import DatabaseHealthResponse, HealthResponse

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Basic application health check endpoint."""
    return HealthResponse(
        status="ok",
        environment=settings.ENVIRONMENT,
        version=settings.VERSION,
        timestamp=datetime.now(timezone.utc),
    )


@router.get("/health/database", response_model=DatabaseHealthResponse)
async def database_health_check() -> DatabaseHealthResponse:
    """Database connectivity health check endpoint.

    Actually executes a query against the configured database.
    """
    is_connected, latency_ms = await check_database_connection()
    if not is_connected:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "status": "error",
                "database": "disconnected",
                "message": "Database connection verification failed.",
                "timestamp": datetime.now(timezone.utc).isoformat(),
            },
        )

    return DatabaseHealthResponse(
        status="ok",
        database="connected",
        latency_ms=latency_ms,
        timestamp=datetime.now(timezone.utc),
    )

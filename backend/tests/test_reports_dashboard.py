from datetime import datetime, timezone
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token
from app.models.user import User, UserRole


@pytest.mark.asyncio
async def test_dashboard_stats_and_reports(
    async_client: AsyncClient, db_session: AsyncSession
) -> None:
    admin = User(
        email="admin_dash_rep@example.com",
        password_hash="hash",
        full_name="Admin Dash Manager",
        role=UserRole.ADMIN,
    )
    db_session.add(admin)
    await db_session.commit()

    token = create_access_token(subject=str(admin.id), role=admin.role.value)
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Get Dashboard Stats
    stats_res = await async_client.get("/api/v1/dashboard/stats", headers=headers)
    assert stats_res.status_code == 200
    stats = stats_res.json()
    assert "total_students" in stats
    assert "enrolled_students" in stats
    assert "active_class_sessions" in stats

    # 2. Get Daily CSV Report
    today_str = str(datetime.now(timezone.utc).date())
    report_res = await async_client.get(f"/api/v1/reports/daily?target_date={today_str}", headers=headers)
    assert report_res.status_code == 200
    assert "text/csv" in report_res.headers["content-type"]
    assert "Attendance ID,Student Roll Number" in report_res.text

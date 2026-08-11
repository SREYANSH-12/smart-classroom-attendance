from datetime import datetime, timedelta, timezone
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token
from app.models.classroom import Classroom, ClassroomType
from app.models.subject import Subject
from app.models.user import User, UserRole


@pytest.mark.asyncio
async def test_class_session_lifecycle(
    async_client: AsyncClient, db_session: AsyncSession
) -> None:
    teacher = User(
        email="teacher_session@example.com",
        password_hash="hash",
        full_name="Prof Einstein",
        role=UserRole.TEACHER,
    )
    db_session.add(teacher)

    classroom = Classroom(
        name="Lab 202",
        classroom_type=ClassroomType.LABORATORY,
        length_meters=10.0,
        width_meters=8.0,
        height_meters=3.0,
        number_of_rows=6,
        total_seats=36,
    )
    db_session.add(classroom)

    subject = Subject(
        code="CS-402",
        name="Pattern Recognition",
        department="CS",
        credits=3,
    )
    db_session.add(subject)
    await db_session.commit()

    token = create_access_token(subject=str(teacher.id), role=teacher.role.value)
    headers = {"Authorization": f"Bearer {token}"}

    now = datetime.now(timezone.utc)
    session_payload = {
        "subject_id": str(subject.id),
        "classroom_id": str(classroom.id),
        "teacher_id": str(teacher.id),
        "session_date": str(now.date()),
        "start_time": (now - timedelta(minutes=10)).time().strftime("%H:%M:%S"),
        "end_time": (now + timedelta(minutes=50)).time().strftime("%H:%M:%S"),
    }

    # 1. Create Session
    create_res = await async_client.post("/api/v1/sessions", json=session_payload, headers=headers)
    assert create_res.status_code == 201
    sess_data = create_res.json()
    assert sess_data["status"] == "SCHEDULED"
    sess_id = sess_data["id"]

    # 2. Start Session
    start_res = await async_client.post(f"/api/v1/sessions/{sess_id}/start", headers=headers)
    assert start_res.status_code == 200
    assert start_res.json()["status"] == "IN_PROGRESS"

    # 3. End Session
    end_res = await async_client.post(f"/api/v1/sessions/{sess_id}/end", headers=headers)
    assert end_res.status_code == 200
    assert end_res.json()["status"] == "COMPLETED"

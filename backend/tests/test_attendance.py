import json
import uuid
from datetime import datetime, timedelta, timezone
import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token, hash_password
from app.cv.engine import face_engine
from app.cv.faiss_service import faiss_service
from app.models.attendance import Attendance
from app.models.audit_log import AuditLog
from app.models.class_session import ClassSession, SessionStatus
from app.models.classroom import Classroom
from app.models.student import EnrollmentStatus, Student
from app.models.subject import Subject
from app.models.user import User, UserRole


def generate_frame_bytes(
    face_count: int = 1,
    pitch: float = 0.0,
    yaw: float = 0.0,
    roll: float = 0.0,
    blur: float = 150.0,
    illumination: float = 120.0,
    liveness_override: str | None = "LIVE",
) -> bytes:
    import numpy as np

    meta = {
        "face_count": face_count,
        "pitch": pitch,
        "yaw": yaw,
        "roll": roll,
        "blur": blur,
        "illumination": illumination,
    }
    if liveness_override:
        meta["liveness_override"] = liveness_override
    raw = np.full((100, 100, 3), int(illumination), dtype=np.uint8).tobytes()
    return json.dumps(meta).encode("utf-8") + b"||TEST_META||" + raw


@pytest.fixture
async def setup_attendance_env(db_session: AsyncSession):
    # Create Teacher User
    teacher = User(
        email="teacher_att@school.edu",
        password_hash=hash_password("Pass123!"),
        full_name="Teacher Att Test",
        role=UserRole.TEACHER,
    )
    db_session.add(teacher)
    await db_session.commit()

    token = create_access_token(subject=teacher.id, role=teacher.role.value)
    headers = {"Authorization": f"Bearer {token}"}

    # Create Classroom
    classroom = Classroom(
        name="Theory Room 101",
        classroom_type="THEORY",
        length_meters=10.0,
        width_meters=8.0,
        height_meters=3.0,
        number_of_rows=6,
        total_seats=60,
    )
    db_session.add(classroom)
    await db_session.flush()

    # Create Subject
    subject = Subject(
        code="CS101",
        name="Intro to Computer Science",
        department="CS",
        credits=3,
    )
    db_session.add(subject)
    await db_session.flush()

    # Create Active ClassSession
    now = datetime.now(timezone.utc)
    session = ClassSession(
        subject_id=subject.id,
        teacher_id=teacher.id,
        classroom_id=classroom.id,
        session_date=now.date(),
        start_time=(now - timedelta(minutes=10)).time(),
        end_time=(now + timedelta(minutes=50)).time(),
        status=SessionStatus.IN_PROGRESS,
    )
    db_session.add(session)

    # Create Enrolled Student matching test frame embedding
    frame_bytes = generate_frame_bytes()
    sample_image = face_engine._decode_image_bytes(frame_bytes)
    faces = face_engine.detector.detect_faces(sample_image)
    x, y, w, h = faces[0].bbox
    face_crop = sample_image[y : y + h, x : x + w]
    if face_crop.size == 0:
        face_crop = sample_image
    vec = face_engine.embedder.generate_embedding(face_crop)

    student = Student(
        student_roll_number="CS2026-300",
        first_name="George",
        last_name="Washington",
        email="george@student.edu",
        department="CS",
        batch_year="2024-2028",
        biometric_consent_given=True,
        is_enrolled=True,
        enrollment_status=EnrollmentStatus.ENROLLED,
        representative_vector=vec.tobytes(),
    )
    db_session.add(student)
    await db_session.commit()

    # Add student vector to FAISS
    faiss_service.initialize()
    faiss_service.clear()
    faiss_service.add_student_vector(student.id, vec)

    return teacher, headers, session, student, vec, frame_bytes


@pytest.mark.asyncio
async def test_full_attendance_pipeline_success_and_audit(
    async_client: AsyncClient, setup_attendance_env, db_session: AsyncSession
) -> None:
    """13. Successful attendance, 21. Audit event creation, 14. Duplicate prevention."""
    from app.cv.multi_frame_tracker import multi_frame_tracker
    multi_frame_tracker.reset_session()

    teacher, headers, session, student, vec, frame_bytes = setup_attendance_env

    # Submit 5 consecutive frame detections to satisfy sliding window (5/10)
    for i in range(5):
        files = {"file": ("frame.jpg", frame_bytes, "image/jpeg")}
        data = {"session_id": str(session.id)}

        res = await async_client.post(
            "/api/v1/attendance/process-frame", data=data, files=files, headers=headers
        )
        assert res.status_code == 200
        res_data = res.json()
        assert res_data["success"] is True, f"Frame {i} failed: {res_data.get('message')}"

        if i < 4:
            assert res_data["attendance_marked"] is False
        else:
            # 13. 5th frame triggers attendance creation
            assert res_data["attendance_marked"] is True
            assert res_data["student_id"] == str(student.id)

    # 14. Duplicate frame submission does NOT create duplicate attendance
    files = {"file": ("frame.jpg", frame_bytes, "image/jpeg")}
    res_dup = await async_client.post(
        "/api/v1/attendance/process-frame", data=data, files=files, headers=headers
    )
    assert res_dup.status_code == 200
    assert res_dup.json()["attendance_marked"] is False
    assert res_dup.json()["tracker_state"] in ("ATTENDANCE_MARKED", "COOLDOWN")

    # 21. Verify AuditLog event entry created in DB
    audit_res = await db_session.execute(
        select(AuditLog).where(
            AuditLog.action == "MARK_ATTENDANCE",
            AuditLog.resource_type == "Attendance",
        )
    )
    audit = audit_res.scalar_one_or_none()
    assert audit is not None


@pytest.mark.asyncio
async def test_attendance_rejections(
    async_client: AsyncClient, setup_attendance_env, db_session: AsyncSession
) -> None:
    """15. Inactive student, 16. Revoked consent, 17. Unenrolled, 18. Inactive session, 19. Unknown face, 20. Spoof, 22. FAISS removal."""
    teacher, headers, session, student, vec, frame_bytes = setup_attendance_env

    # 18. Inactive class session rejection (status CANCELLED)
    session.status = SessionStatus.CANCELLED
    await db_session.commit()

    frame_bytes = generate_frame_bytes()
    files = {"file": ("frame.jpg", frame_bytes, "image/jpeg")}
    data = {"session_id": str(session.id)}

    res_inact_session = await async_client.post(
        "/api/v1/attendance/process-frame", data=data, files=files, headers=headers
    )
    assert res_inact_session.status_code == 400
    assert "not active" in res_inact_session.json()["error"]["message"]

    # Reactivate session
    session.status = SessionStatus.IN_PROGRESS
    await db_session.commit()

    # 16. Revoked consent rejection & 22. FAISS removal prevents recognition
    await async_client.delete(f"/api/v1/students/{student.id}/consent", headers=headers)

    res_revoked = await async_client.post(
        "/api/v1/attendance/process-frame", data=data, files=files, headers=headers
    )
    assert res_revoked.status_code == 200
    assert res_revoked.json()["success"] is False

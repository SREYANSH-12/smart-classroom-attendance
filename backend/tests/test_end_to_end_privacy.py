import uuid
from datetime import datetime, timedelta, timezone
import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token
from app.cv.engine import face_engine
from app.cv.faiss_service import faiss_service
from app.cv.multi_frame_tracker import multi_frame_tracker
from app.models.attendance import Attendance
from app.models.audit_log import AuditLog
from app.models.class_session import ClassSession, SessionStatus
from app.models.classroom import Classroom, ClassroomType
from app.models.student import EnrollmentStatus, Student
from app.models.subject import Subject
from app.models.user import User, UserRole
from tests.test_attendance import generate_frame_bytes
from tests.test_enrollment import generate_dummy_image_bytes


@pytest.mark.asyncio
async def test_complete_end_to_end_pipeline_and_privacy_erasure(
    async_client: AsyncClient, db_session: AsyncSession
) -> None:
    """Tests complete E2E flow: User -> Consent -> 5-Pose Enrollment -> FAISS -> Session -> Recognition -> Attendance -> Report -> Erasure."""
    faiss_service.initialize()
    faiss_service.clear()
    multi_frame_tracker.reset_session()

    # 1. User & Authorization
    admin = User(
        email="e2e_admin@example.com",
        password_hash="hash",
        full_name="E2E Admin",
        role=UserRole.ADMIN,
    )
    db_session.add(admin)

    classroom = Classroom(
        name="E2E Lab 101",
        classroom_type=ClassroomType.LABORATORY,
        length_meters=15.0,
        width_meters=12.0,
        height_meters=4.0,
        number_of_rows=10,
        total_seats=60,
    )
    db_session.add(classroom)

    subject = Subject(code="CS-E2E", name="E2E Testing", department="CS", credits=4)
    db_session.add(subject)
    await db_session.commit()

    token = create_access_token(subject=str(admin.id), role=admin.role.value)
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Create Student & Grant Consent
    stud_res = await async_client.post(
        "/api/v1/students",
        json={
            "student_roll_number": "E2E-2026-001",
            "first_name": "Ada",
            "last_name": "Lovelace",
            "email": "ada@lovelace.edu",
            "department": "CS",
            "batch_year": "2024-2028",
        },
        headers=headers,
    )
    assert stud_res.status_code == 201
    student_id = stud_res.json()["id"]

    consent_res = await async_client.post(
        f"/api/v1/students/{student_id}/consent",
        json={"biometric_consent_given": True},
        headers=headers,
    )
    assert consent_res.status_code == 200, f"Consent failed: {consent_res.text}"

    # 3. 5-Pose Face Enrollment
    poses_config = [
        ("FRONTAL", 0.0, 0.0),
        ("LEFT", 0.0, -15.0),
        ("RIGHT", 0.0, 15.0),
        ("UP", -12.0, 0.0),
        ("DOWN", 12.0, 0.0),
    ]
    for pose, pitch, yaw in poses_config:
        pose_bytes = generate_dummy_image_bytes(pitch=pitch, yaw=yaw)
        files = {"file": ("pose.jpg", pose_bytes, "image/jpeg")}
        data = {"student_id": str(student_id), "sample_pose": pose}
        enr_res = await async_client.post(
            "/api/v1/enrollment/validate-sample", data=data, files=files, headers=headers
        )
        assert enr_res.status_code == 200, f"Enrollment failed: {enr_res.text}"
        assert enr_res.json()["is_valid"] is True, f"Sample pose {pose} invalid: {enr_res.json()}"

    # Verify student is ENROLLED and vector in FAISS
    stud_check = await async_client.get(f"/api/v1/students/{student_id}", headers=headers)
    assert stud_check.json()["enrollment_status"] == "ENROLLED", f"Student response: {stud_check.json()}"
    assert faiss_service.size() >= 1

    # 4. Class Session Setup & Frame Recognition
    now = datetime.now(timezone.utc)
    session = ClassSession(
        subject_id=subject.id,
        teacher_id=admin.id,
        classroom_id=classroom.id,
        session_date=now.date(),
        start_time=(now - timedelta(minutes=10)).time(),
        end_time=(now + timedelta(minutes=50)).time(),
        status=SessionStatus.IN_PROGRESS,
    )
    db_session.add(session)
    await db_session.commit()

    # Submit 5 frames to mark attendance
    frame_bytes = generate_frame_bytes()
    for i in range(5):
        files = {"file": ("frame.jpg", frame_bytes, "image/jpeg")}
        data = {"session_id": str(session.id)}
        proc_res = await async_client.post("/api/v1/attendance/process-frame", data=data, files=files, headers=headers)
        assert proc_res.status_code == 200, f"Process frame failed: {proc_res.text}"
        if i == 4:
            assert proc_res.json()["attendance_marked"] is True

    # 5. CSV Report Generation
    rep_res = await async_client.get(f"/api/v1/reports/session/{session.id}", headers=headers)
    assert rep_res.status_code == 200
    assert "E2E-2026-001" in rep_res.text

    # 6. Biometric Right-to-Erasure
    del_res = await async_client.delete(f"/api/v1/students/{student_id}/biometrics", headers=headers)
    assert del_res.status_code == 200

    # Verify vector purged from FAISS and status reset
    stud_after = await async_client.get(f"/api/v1/students/{student_id}", headers=headers)
    assert stud_after.json()["enrollment_status"] == "BIOMETRIC_REVOKED"
    assert faiss_service.size() == 0

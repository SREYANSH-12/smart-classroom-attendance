from datetime import date, datetime, time, timezone
import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.attendance import Attendance, AttendanceStatus, VerificationMethod
from app.models.audit_log import AuditLog
from app.models.class_session import ClassSession, SessionStatus
from app.models.classroom import Classroom, ClassroomType
from app.models.student import Student
from app.models.subject import Subject
from app.models.user import User, UserRole


@pytest.mark.asyncio
async def test_user_creation_and_unique_constraint(db_session: AsyncSession) -> None:
    user1 = User(
        email="teacher1@univ.edu",
        password_hash="hashed_secret",
        full_name="Dr. Alice Smith",
        role=UserRole.TEACHER,
    )
    db_session.add(user1)
    await db_session.commit()
    assert user1.id is not None

    user2 = User(
        email="teacher1@univ.edu",
        password_hash="another_hash",
        full_name="Duplicate Email User",
        role=UserRole.TEACHER,
    )
    db_session.add(user2)
    with pytest.raises(IntegrityError):
        await db_session.commit()
    await db_session.rollback()


@pytest.mark.asyncio
async def test_student_privacy_consent_and_enrollment_status(db_session: AsyncSession) -> None:
    student = Student(
        student_roll_number="CS2026-001",
        first_name="Jane",
        last_name="Doe",
        email="jane.doe@student.univ.edu",
        department="Computer Science",
        batch_year="2024-2028",
        biometric_consent_given=True,
        consent_timestamp=datetime.now(timezone.utc),
        consent_policy_version="v1.0",
    )
    db_session.add(student)
    await db_session.commit()
    assert student.id is not None
    assert student.biometric_consent_given is True
    assert student.is_enrolled is False


@pytest.mark.asyncio
async def test_attendance_duplicate_prevention(db_session: AsyncSession) -> None:
    # Setup prerequisite entities
    teacher = User(
        email="prof@univ.edu",
        password_hash="hash",
        full_name="Prof. Harrison",
        role=UserRole.TEACHER,
    )
    student = Student(
        student_roll_number="CS2026-002",
        first_name="Bob",
        last_name="Martin",
        email="bob@student.univ.edu",
        department="CS",
        batch_year="2024-2028",
    )
    classroom = Classroom(
        name="L-101",
        classroom_type=ClassroomType.THEORY,
        length_meters=10.0,
        width_meters=8.0,
        height_meters=3.0,
        number_of_rows=5,
        total_seats=60,
    )
    subject = Subject(
        code="CS301",
        name="Data Structures",
        department="CS",
        credits=4,
    )
    db_session.add_all([teacher, student, classroom, subject])
    await db_session.commit()

    session = ClassSession(
        subject_id=subject.id,
        classroom_id=classroom.id,
        teacher_id=teacher.id,
        session_date=date(2026, 8, 10),
        start_time=time(9, 0),
        end_time=time(10, 0),
        status=SessionStatus.SCHEDULED,
    )
    db_session.add(session)
    await db_session.commit()

    # First attendance entry
    att1 = Attendance(
        student_id=student.id,
        session_id=session.id,
        subject_id=subject.id,
        classroom_id=classroom.id,
        timestamp=datetime.now(timezone.utc),
        status=AttendanceStatus.PRESENT,
        recognition_confidence=0.92,
        verification_method=VerificationMethod.FACE_RECOGNITION,
    )
    db_session.add(att1)
    await db_session.commit()
    assert att1.id is not None

    # Duplicate attendance entry for same student & session
    att2 = Attendance(
        student_id=student.id,
        session_id=session.id,
        subject_id=subject.id,
        classroom_id=classroom.id,
        timestamp=datetime.now(timezone.utc),
        status=AttendanceStatus.PRESENT,
        recognition_confidence=0.95,
        verification_method=VerificationMethod.FACE_RECOGNITION,
    )
    db_session.add(att2)
    with pytest.raises(IntegrityError):
        await db_session.commit()
    await db_session.rollback()


@pytest.mark.asyncio
async def test_audit_log_creation(db_session: AsyncSession) -> None:
    audit = AuditLog(
        action="DELETE_BIOMETRIC_DATA",
        resource_type="Student",
        resource_id="student-uuid-123",
        details={"reason": "GDPR right to erasure requested by user"},
        ip_address="192.168.1.50",
    )
    db_session.add(audit)
    await db_session.commit()
    assert audit.id is not None
    assert audit.action == "DELETE_BIOMETRIC_DATA"

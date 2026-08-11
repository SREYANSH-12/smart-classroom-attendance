import uuid
from typing import Sequence
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.student import EnrollmentStatus, Student
from app.schemas.student import StudentCreateRequest, StudentUpdateRequest


class StudentRepository:
    async def get_by_id(self, db: AsyncSession, student_id: uuid.UUID) -> Student | None:
        result = await db.execute(select(Student).where(Student.id == student_id))
        return result.scalar_one_or_none()

    async def get_by_roll_number(self, db: AsyncSession, roll_number: str) -> Student | None:
        result = await db.execute(
            select(Student).where(Student.student_roll_number == roll_number.strip())
        )
        return result.scalar_one_or_none()

    async def get_by_email(self, db: AsyncSession, email: str) -> Student | None:
        result = await db.execute(
            select(Student).where(Student.email == email.lower().strip())
        )
        return result.scalar_one_or_none()

    async def list_students(
        self,
        db: AsyncSession,
        page: int = 1,
        limit: int = 20,
        search: str | None = None,
        department: str | None = None,
        enrollment_status: EnrollmentStatus | None = None,
        is_active: bool | None = None,
    ) -> tuple[Sequence[Student], int]:
        query = select(Student)

        if search:
            search_term = f"%{search.strip()}%"
            query = query.where(
                (Student.first_name.ilike(search_term))
                | (Student.last_name.ilike(search_term))
                | (Student.student_roll_number.ilike(search_term))
                | (Student.email.ilike(search_term))
            )

        if department:
            query = query.where(Student.department == department)

        if enrollment_status:
            query = query.where(Student.enrollment_status == enrollment_status)

        if is_active is not None:
            query = query.where(Student.is_active == is_active)

        # Count total matching
        count_query = select(func.count()).select_from(query.subquery())
        total_res = await db.execute(count_query)
        total = total_res.scalar_one()

        # Pagination
        offset = (page - 1) * limit
        query = query.order_by(Student.created_at.desc()).offset(offset).limit(limit)

        result = await db.execute(query)
        students = result.scalars().all()
        return students, total

    async def create(self, db: AsyncSession, student_in: StudentCreateRequest) -> Student:
        student = Student(
            student_roll_number=student_in.student_roll_number.strip(),
            first_name=student_in.first_name.strip(),
            last_name=student_in.last_name.strip(),
            email=student_in.email.lower().strip(),
            department=student_in.department.strip(),
            batch_year=student_in.batch_year.strip(),
            is_active=True,
            biometric_consent_given=False,
            is_enrolled=False,
            enrollment_status=EnrollmentStatus.NOT_ENROLLED,
        )
        db.add(student)
        await db.commit()
        await db.refresh(student)
        return student

    async def update(
        self, db: AsyncSession, student: Student, student_in: StudentUpdateRequest
    ) -> Student:
        update_data = student_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            if value is not None:
                setattr(student, field, value)
        await db.commit()
        await db.refresh(student)
        return student

    async def update_consent(
        self,
        db: AsyncSession,
        student: Student,
        consent_given: bool,
        policy_version: str,
        recorded_by_id: uuid.UUID,
        timestamp: datetime,
    ) -> Student:
        student.biometric_consent_given = consent_given
        student.consent_policy_version = policy_version
        student.consent_recorded_by_id = recorded_by_id
        if consent_given:
            student.consent_timestamp = timestamp
            student.consent_revocation_timestamp = None
            if student.enrollment_status == EnrollmentStatus.BIOMETRIC_REVOKED:
                student.enrollment_status = EnrollmentStatus.NOT_ENROLLED
        else:
            student.consent_revocation_timestamp = timestamp
            student.is_enrolled = False
            student.representative_vector = None
            student.enrollment_status = EnrollmentStatus.BIOMETRIC_REVOKED

        await db.commit()
        await db.refresh(student)
        return student


student_repository = StudentRepository()

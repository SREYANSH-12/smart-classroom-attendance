import csv
import io
import uuid
from datetime import date
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.attendance import Attendance
from app.models.class_session import ClassSession
from app.models.student import Student


class ReportService:
    async def generate_daily_report_csv(self, db: AsyncSession, target_date: date) -> str:
        query = (
            select(Attendance)
            .join(ClassSession, Attendance.session_id == ClassSession.id)
            .options(
                selectinload(Attendance.student),
                selectinload(Attendance.session).selectinload(ClassSession.subject),
                selectinload(Attendance.session).selectinload(ClassSession.classroom),
            )
            .where(ClassSession.session_date == target_date)
        )
        result = await db.execute(query)
        records = result.scalars().all()

        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(
            ["Attendance ID", "Student Roll Number", "Student Name", "Subject Code", "Subject Name", "Classroom", "Status", "Confidence", "Timestamp"]
        )

        for rec in records:
            writer.writerow([
                str(rec.id),
                rec.student.student_roll_number if rec.student else "N/A",
                f"{rec.student.first_name} {rec.student.last_name}" if rec.student else "N/A",
                rec.session.subject.code if rec.session and rec.session.subject else "N/A",
                rec.session.subject.name if rec.session and rec.session.subject else "N/A",
                rec.session.classroom.name if rec.session and rec.session.classroom else "N/A",
                rec.status.value,
                f"{rec.recognition_confidence:.4f}",
                rec.timestamp.isoformat(),
            ])
        return output.getvalue()

    async def generate_subject_report_csv(self, db: AsyncSession, subject_id: uuid.UUID) -> str:
        query = (
            select(Attendance)
            .options(
                selectinload(Attendance.student),
                selectinload(Attendance.session).selectinload(ClassSession.subject),
            )
            .where(Attendance.subject_id == subject_id)
        )
        result = await db.execute(query)
        records = result.scalars().all()

        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(
            ["Attendance ID", "Student Roll Number", "Student Name", "Subject Code", "Status", "Confidence", "Timestamp"]
        )

        for rec in records:
            writer.writerow([
                str(rec.id),
                rec.student.student_roll_number if rec.student else "N/A",
                f"{rec.student.first_name} {rec.student.last_name}" if rec.student else "N/A",
                rec.session.subject.code if rec.session and rec.session.subject else "N/A",
                rec.status.value,
                f"{rec.recognition_confidence:.4f}",
                rec.timestamp.isoformat(),
            ])
        return output.getvalue()

    async def generate_student_report_csv(self, db: AsyncSession, student_id: uuid.UUID) -> str:
        query = (
            select(Attendance)
            .options(
                selectinload(Attendance.student),
                selectinload(Attendance.session).selectinload(ClassSession.subject),
            )
            .where(Attendance.student_id == student_id)
        )
        result = await db.execute(query)
        records = result.scalars().all()

        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(
            ["Attendance ID", "Student Roll Number", "Student Name", "Subject Code", "Status", "Confidence", "Timestamp"]
        )

        for rec in records:
            writer.writerow([
                str(rec.id),
                rec.student.student_roll_number if rec.student else "N/A",
                f"{rec.student.first_name} {rec.student.last_name}" if rec.student else "N/A",
                rec.session.subject.code if rec.session and rec.session.subject else "N/A",
                rec.status.value,
                f"{rec.recognition_confidence:.4f}",
                rec.timestamp.isoformat(),
            ])
        return output.getvalue()

    async def generate_session_report_csv(self, db: AsyncSession, session_id: uuid.UUID) -> str:
        query = (
            select(Attendance)
            .options(
                selectinload(Attendance.student),
                selectinload(Attendance.session).selectinload(ClassSession.subject),
            )
            .where(Attendance.session_id == session_id)
        )
        result = await db.execute(query)
        records = result.scalars().all()

        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(
            ["Attendance ID", "Student Roll Number", "Student Name", "Subject Code", "Status", "Confidence", "Timestamp"]
        )

        for rec in records:
            writer.writerow([
                str(rec.id),
                rec.student.student_roll_number if rec.student else "N/A",
                f"{rec.student.first_name} {rec.student.last_name}" if rec.student else "N/A",
                rec.session.subject.code if rec.session and rec.session.subject else "N/A",
                rec.status.value,
                f"{rec.recognition_confidence:.4f}",
                rec.timestamp.isoformat(),
            ])
        return output.getvalue()


report_service = ReportService()

from datetime import datetime, timezone
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.attendance import Attendance, AttendanceStatus
from app.models.class_session import ClassSession, SessionStatus
from app.models.classroom import Classroom
from app.models.student import EnrollmentStatus, Student
from app.schemas.dashboard import DashboardStatsResponse


class DashboardService:
    async def get_dashboard_stats(self, db: AsyncSession) -> DashboardStatsResponse:
        now_date = datetime.now(timezone.utc).date()

        # Total & enrolled students
        res_stud = await db.execute(select(func.count(Student.id)))
        total_students = res_stud.scalar() or 0

        res_enrolled = await db.execute(
            select(func.count(Student.id)).where(Student.enrollment_status == EnrollmentStatus.ENROLLED)
        )
        enrolled_students = res_enrolled.scalar() or 0

        # Today's attendance
        res_today = await db.execute(
            select(func.count(Attendance.id))
            .join(ClassSession, Attendance.session_id == ClassSession.id)
            .where(ClassSession.session_date == now_date)
        )
        today_attendance_count = res_today.scalar() or 0

        # Today's present count
        res_present = await db.execute(
            select(func.count(Attendance.id))
            .join(ClassSession, Attendance.session_id == ClassSession.id)
            .where(ClassSession.session_date == now_date, Attendance.status == AttendanceStatus.PRESENT)
        )
        present_count = res_present.scalar() or 0

        absent_count = max(0, enrolled_students - present_count)

        # Active class sessions
        res_active_sess = await db.execute(
            select(func.count(ClassSession.id)).where(ClassSession.status == SessionStatus.IN_PROGRESS)
        )
        active_class_sessions = res_active_sess.scalar() or 0

        # Total classrooms
        res_rooms = await db.execute(select(func.count(Classroom.id)))
        total_classrooms = res_rooms.scalar() or 0

        return DashboardStatsResponse(
            total_students=total_students,
            enrolled_students=enrolled_students,
            today_attendance_count=today_attendance_count,
            present_count=present_count,
            absent_count=absent_count,
            active_class_sessions=active_class_sessions,
            total_classrooms=total_classrooms,
        )


dashboard_service = DashboardService()

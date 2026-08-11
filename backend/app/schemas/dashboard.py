from pydantic import BaseModel


class DashboardStatsResponse(BaseModel):
    total_students: int
    enrolled_students: int
    today_attendance_count: int
    present_count: int
    absent_count: int
    active_class_sessions: int
    total_classrooms: int

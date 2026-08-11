from fastapi import APIRouter
from app.api.v1.attendance import router as attendance_router
from app.api.v1.auth import router as auth_router
from app.api.v1.cameras import router as camera_router
from app.api.v1.classrooms import router as classroom_router
from app.api.v1.dashboard import router as dashboard_router
from app.api.v1.enrollment import router as enrollment_router
from app.api.v1.health import router as health_router
from app.api.v1.reports import router as report_router
from app.api.v1.sessions import router as session_router
from app.api.v1.students import router as student_router
from app.api.v1.subjects import router as subject_router

api_v1_router = APIRouter()

# Health routes (/api/v1/health, /api/v1/health/database)
api_v1_router.include_router(health_router)

# Authentication routes (/api/v1/auth/...)
api_v1_router.include_router(auth_router)

# Student Management routes (/api/v1/students/...)
api_v1_router.include_router(student_router)

# Face Enrollment routes (/api/v1/enrollment/...)
api_v1_router.include_router(enrollment_router)

# Classroom Management routes (/api/v1/classrooms...)
api_v1_router.include_router(classroom_router, prefix="/classrooms", tags=["Classrooms"])

# Camera Management routes (/api/v1/cameras...)
api_v1_router.include_router(camera_router, prefix="/cameras", tags=["Cameras"])

# Subject Management routes (/api/v1/subjects...)
api_v1_router.include_router(subject_router, prefix="/subjects", tags=["Subjects"])

# Class Session routes (/api/v1/sessions...)
api_v1_router.include_router(session_router, prefix="/sessions", tags=["Class Sessions"])

# Attendance System routes (/api/v1/attendance/...)
api_v1_router.include_router(attendance_router)

# Dashboard Analytics (/api/v1/dashboard...)
api_v1_router.include_router(dashboard_router, prefix="/dashboard", tags=["Dashboard"])

# Reports & CSV Export (/api/v1/reports...)
api_v1_router.include_router(report_router, prefix="/reports", tags=["Reports"])

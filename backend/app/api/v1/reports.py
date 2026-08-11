import uuid
from datetime import date
from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.auth import get_current_active_user
from app.core.database import get_db
from app.models.user import User
from app.services.report_service import report_service

router = APIRouter()


@router.get("/daily")
async def get_daily_report(
    target_date: date = Query(default_factory=date.today),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Response:
    csv_content = await report_service.generate_daily_report_csv(db, target_date)
    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=daily_attendance_{target_date}.csv"},
    )


@router.get("/subject/{subject_id}")
async def get_subject_report(
    subject_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Response:
    csv_content = await report_service.generate_subject_report_csv(db, subject_id)
    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=subject_attendance_{subject_id}.csv"},
    )


@router.get("/student/{student_id}")
async def get_student_report(
    student_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Response:
    csv_content = await report_service.generate_student_report_csv(db, student_id)
    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=student_attendance_{student_id}.csv"},
    )


@router.get("/session/{session_id}")
async def get_session_report(
    session_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Response:
    csv_content = await report_service.generate_session_report_csv(db, session_id)
    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=session_attendance_{session_id}.csv"},
    )

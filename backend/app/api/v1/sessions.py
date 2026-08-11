import uuid
from datetime import date
from typing import Sequence
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.auth import get_current_active_user
from app.core.database import get_db
from app.models.class_session import SessionStatus
from app.models.user import User, UserRole
from app.repositories.classroom_repository import classroom_repository
from app.repositories.session_repository import session_repository
from app.repositories.subject_repository import subject_repository
from app.schemas.session import ClassSessionCreate, ClassSessionResponse, ClassSessionUpdate

router = APIRouter()


def _format_session_response(session) -> ClassSessionResponse:
    dto = ClassSessionResponse.model_validate(session)
    if session.subject:
        dto.subject_name = session.subject.name
        dto.subject_code = session.subject.code
    if session.classroom:
        dto.classroom_name = session.classroom.name
    if session.teacher:
        dto.teacher_name = session.teacher.full_name
    return dto


@router.post("", response_model=ClassSessionResponse, status_code=status.HTTP_201_CREATED)
async def create_session(
    obj_in: ClassSessionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> ClassSessionResponse:
    # RBAC check: Teacher can only create for self
    if current_user.role == UserRole.TEACHER and obj_in.teacher_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Teachers can only schedule sessions assigned to themselves.",
        )

    # Validate foreign keys
    subject = await subject_repository.get_by_id(db, obj_in.subject_id)
    if not subject:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subject not found.")

    classroom = await classroom_repository.get_by_id(db, obj_in.classroom_id)
    if not classroom:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Classroom not found.")

    session = await session_repository.create_session(db, obj_in)
    return _format_session_response(session)


@router.get("", response_model=list[ClassSessionResponse])
async def list_sessions(
    teacher_id: uuid.UUID | None = None,
    classroom_id: uuid.UUID | None = None,
    subject_id: uuid.UUID | None = None,
    session_date: date | None = None,
    status: SessionStatus | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> list[ClassSessionResponse]:
    # Teachers automatically filter to their sessions unless admin
    effective_teacher_id = teacher_id
    if current_user.role == UserRole.TEACHER:
        effective_teacher_id = current_user.id

    sessions = await session_repository.list_sessions(
        db,
        teacher_id=effective_teacher_id,
        classroom_id=classroom_id,
        subject_id=subject_id,
        session_date=session_date,
        status=status,
    )
    return [_format_session_response(s) for s in sessions]


@router.get("/{session_id}", response_model=ClassSessionResponse)
async def get_session(
    session_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> ClassSessionResponse:
    session = await session_repository.get_by_id(db, session_id)
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found.")
    return _format_session_response(session)


@router.put("/{session_id}", response_model=ClassSessionResponse)
async def update_session(
    session_id: uuid.UUID,
    obj_in: ClassSessionUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> ClassSessionResponse:
    session = await session_repository.get_by_id(db, session_id)
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found.")

    if current_user.role == UserRole.TEACHER and session.teacher_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden.")

    updated = await session_repository.update(db, session, obj_in)
    return _format_session_response(updated)


@router.post("/{session_id}/start", response_model=ClassSessionResponse)
async def start_session(
    session_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> ClassSessionResponse:
    session = await session_repository.get_by_id(db, session_id)
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found.")

    if current_user.role == UserRole.TEACHER and session.teacher_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden.")

    updated = await session_repository.update_status(db, session, SessionStatus.IN_PROGRESS)
    return _format_session_response(updated)


@router.post("/{session_id}/end", response_model=ClassSessionResponse)
async def end_session(
    session_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> ClassSessionResponse:
    session = await session_repository.get_by_id(db, session_id)
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found.")

    if current_user.role == UserRole.TEACHER and session.teacher_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden.")

    updated = await session_repository.update_status(db, session, SessionStatus.COMPLETED)
    return _format_session_response(updated)


@router.delete("/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_session(
    session_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> None:
    session = await session_repository.get_by_id(db, session_id)
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found.")

    if current_user.role == UserRole.TEACHER and session.teacher_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden.")

    await session_repository.delete(db, session_id)

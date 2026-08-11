import uuid
from typing import Sequence
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.auth import get_current_active_user, require_admin
from app.core.database import get_db
from app.models.user import User
from app.repositories.classroom_repository import classroom_repository
from app.schemas.classroom import ClassroomCreate, ClassroomResponse, ClassroomUpdate

router = APIRouter()


@router.post("", response_model=ClassroomResponse, status_code=status.HTTP_201_CREATED)
async def create_classroom(
    obj_in: ClassroomCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin),
) -> ClassroomResponse:
    existing = await classroom_repository.get_by_name(db, obj_in.name)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Classroom with name '{obj_in.name}' already exists.",
        )
    classroom = await classroom_repository.create(db, obj_in)
    return ClassroomResponse.model_validate(classroom)


@router.get("", response_model=list[ClassroomResponse])
async def list_classrooms(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> list[ClassroomResponse]:
    rows = await classroom_repository.list_classrooms(db, skip=skip, limit=limit)
    res = []
    for classroom, cam_count in rows:
        dto = ClassroomResponse.model_validate(classroom)
        dto.camera_count = cam_count
        res.append(dto)
    return res


@router.get("/{classroom_id}", response_model=ClassroomResponse)
async def get_classroom(
    classroom_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> ClassroomResponse:
    classroom = await classroom_repository.get_by_id(db, classroom_id)
    if not classroom:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Classroom '{classroom_id}' not found.",
        )
    dto = ClassroomResponse.model_validate(classroom)
    dto.camera_count = len(classroom.cameras) if classroom.cameras else 0
    return dto


@router.put("/{classroom_id}", response_model=ClassroomResponse)
async def update_classroom(
    classroom_id: uuid.UUID,
    obj_in: ClassroomUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin),
) -> ClassroomResponse:
    classroom = await classroom_repository.get_by_id(db, classroom_id)
    if not classroom:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Classroom '{classroom_id}' not found.",
        )
    updated = await classroom_repository.update(db, classroom, obj_in)
    dto = ClassroomResponse.model_validate(updated)
    dto.camera_count = len(updated.cameras) if updated.cameras else 0
    return dto


@router.delete("/{classroom_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_classroom(
    classroom_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin),
) -> None:
    deleted = await classroom_repository.delete(db, classroom_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Classroom '{classroom_id}' not found.",
        )

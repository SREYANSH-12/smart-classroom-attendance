import uuid
from typing import Sequence
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.auth import get_current_active_user, require_admin
from app.core.database import get_db
from app.models.user import User
from app.repositories.camera_repository import camera_repository
from app.repositories.classroom_repository import classroom_repository
from app.schemas.camera import CameraCreate, CameraHealthResponse, CameraResponse, CameraUpdate

router = APIRouter()


@router.post("", response_model=CameraResponse, status_code=status.HTTP_201_CREATED)
async def create_camera(
    obj_in: CameraCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin),
) -> CameraResponse:
    classroom = await classroom_repository.get_by_id(db, obj_in.classroom_id)
    if not classroom:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Classroom '{obj_in.classroom_id}' not found.",
        )
    camera = await camera_repository.create(db, obj_in)
    return CameraResponse.model_validate(camera)


@router.get("", response_model=list[CameraResponse])
async def list_cameras(
    classroom_id: uuid.UUID | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> list[CameraResponse]:
    cameras = await camera_repository.list_cameras(db, classroom_id=classroom_id)
    return [CameraResponse.model_validate(c) for c in cameras]


@router.get("/{camera_id}", response_model=CameraResponse)
async def get_camera(
    camera_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> CameraResponse:
    camera = await camera_repository.get_by_id(db, camera_id)
    if not camera:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Camera '{camera_id}' not found.",
        )
    return CameraResponse.model_validate(camera)


@router.put("/{camera_id}", response_model=CameraResponse)
async def update_camera(
    camera_id: uuid.UUID,
    obj_in: CameraUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin),
) -> CameraResponse:
    camera = await camera_repository.get_by_id(db, camera_id)
    if not camera:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Camera '{camera_id}' not found.",
        )
    updated = await camera_repository.update(db, camera, obj_in)
    return CameraResponse.model_validate(updated)


@router.delete("/{camera_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_camera(
    camera_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin),
) -> None:
    deleted = await camera_repository.delete(db, camera_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Camera '{camera_id}' not found.",
        )


@router.get("/{camera_id}/health", response_model=CameraHealthResponse)
async def get_camera_health(
    camera_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> CameraHealthResponse:
    camera = await camera_repository.get_by_id(db, camera_id)
    if not camera:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Camera '{camera_id}' not found.",
        )

    # Simulated RTSP ping / health telemetry
    return CameraHealthResponse(
        camera_id=camera.id,
        name=camera.name,
        is_active=camera.is_active,
        status="ONLINE" if camera.is_active else "OFFLINE",
        fps=30.0 if camera.is_active else 0.0,
        latency_ms=12.4 if camera.is_active else 0.0,
        frame_drop_rate=0.001 if camera.is_active else 1.0,
    )

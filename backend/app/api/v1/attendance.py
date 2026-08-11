import json
import uuid
from typing import Annotated
from fastapi import APIRouter, Depends, File, Form, UploadFile, WebSocket, WebSocketDisconnect, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.auth import require_authenticated_user, require_teacher
from app.core.database import get_db
from app.models.user import User
from app.schemas.attendance import AttendanceResponse, ProcessFrameResponse
from app.services.attendance_service import attendance_service


class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[uuid.UUID, list[WebSocket]] = {}

    async def connect(self, session_id: uuid.UUID, websocket: WebSocket):
        await websocket.accept()
        if session_id not in self.active_connections:
            self.active_connections[session_id] = []
        self.active_connections[session_id].append(websocket)

    def disconnect(self, session_id: uuid.UUID, websocket: WebSocket):
        if session_id in self.active_connections:
            if websocket in self.active_connections[session_id]:
                self.active_connections[session_id].remove(websocket)
            if not self.active_connections[session_id]:
                del self.active_connections[session_id]

    async def broadcast(self, session_id: uuid.UUID, message: dict):
        if session_id in self.active_connections:
            for connection in self.active_connections[session_id]:
                try:
                    await connection.send_json(message)
                except Exception:
                    pass


ws_manager = ConnectionManager()
router = APIRouter(prefix="/attendance", tags=["Attendance System"])


@router.post(
    "/process-frame",
    response_model=ProcessFrameResponse,
    summary="Process a single classroom video frame for student recognition and attendance marking",
)
async def process_frame(
    session_id: Annotated[uuid.UUID, Form(description="Active ClassSession UUID")],
    file: Annotated[UploadFile, File(description="Classroom camera frame image payload")],
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(require_teacher)],
    camera_id: Annotated[uuid.UUID | None, Form(description="Camera UUID")] = None,
) -> ProcessFrameResponse:
    image_bytes = await file.read()
    response = await attendance_service.process_frame(
        db, session_id, image_bytes, camera_id=camera_id
    )
    if response.attendance_marked:
        await ws_manager.broadcast(session_id, response.model_dump(mode="json"))
    return response


@router.get(
    "/session/{session_id}",
    response_model=list[AttendanceResponse],
    summary="Retrieve attendance records for a specific class session",
)
async def list_session_attendance(
    session_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(require_authenticated_user)],
) -> list[AttendanceResponse]:
    return await attendance_service.list_session_attendance(db, session_id)


@router.websocket("/ws/{session_id}")
async def websocket_attendance(websocket: WebSocket, session_id: uuid.UUID):
    await ws_manager.connect(session_id, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(session_id, websocket)

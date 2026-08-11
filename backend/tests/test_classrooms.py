import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token
from app.models.user import User, UserRole


@pytest.mark.asyncio
async def test_classroom_and_camera_lifecycle(
    async_client: AsyncClient, db_session: AsyncSession
) -> None:
    # 1. Setup Admin user
    admin = User(
        email="admin_class_mgr@example.com",
        password_hash="hash",
        full_name="Admin Class Manager",
        role=UserRole.ADMIN,
    )
    db_session.add(admin)
    await db_session.commit()

    token = create_access_token(subject=str(admin.id), role=admin.role.value)
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Create Classroom
    create_payload = {
        "name": "Room 101 - Theory",
        "classroom_type": "THEORY",
        "length_meters": 12.0,
        "width_meters": 10.0,
        "height_meters": 3.5,
        "number_of_rows": 8,
        "total_seats": 64,
    }
    res = await async_client.post("/api/v1/classrooms", json=create_payload, headers=headers)
    assert res.status_code == 201
    room_data = res.json()
    assert room_data["name"] == "Room 101 - Theory"
    room_id = room_data["id"]

    # 3. List Classrooms
    list_res = await async_client.get("/api/v1/classrooms", headers=headers)
    assert list_res.status_code == 200
    assert len(list_res.json()) >= 1

    # 4. Create Camera for Classroom
    cam_payload = {
        "name": "Front Camera",
        "classroom_id": room_id,
        "rtsp_url": "rtsp://admin:secret@192.168.1.100/stream",
        "position_x": 6.0,
        "position_y": 0.5,
        "position_z": 3.0,
        "orientation_pitch": -15.0,
        "orientation_yaw": 0.0,
        "fov_degrees": 90.0,
        "is_active": True,
    }
    cam_res = await async_client.post("/api/v1/cameras", json=cam_payload, headers=headers)
    assert cam_res.status_code == 201
    cam_data = cam_res.json()
    assert cam_data["name"] == "Front Camera"
    assert "rtsp_url" in cam_data
    cam_id = cam_data["id"]

    # 5. Camera Health Check
    health_res = await async_client.get(f"/api/v1/cameras/{cam_id}/health", headers=headers)
    assert health_res.status_code == 200
    assert health_res.json()["status"] == "ONLINE"

    # 6. Delete Camera & Classroom
    del_cam = await async_client.delete(f"/api/v1/cameras/{cam_id}", headers=headers)
    assert del_cam.status_code == 204

    del_room = await async_client.delete(f"/api/v1/classrooms/{room_id}", headers=headers)
    assert del_room.status_code == 204

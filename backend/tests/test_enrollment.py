import json
import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token, hash_password
from app.models.student import Student
from app.models.user import User, UserRole


def generate_dummy_image_bytes(
    w: int = 100,
    h: int = 100,
    face_count: int = 1,
    pitch: float = 0.0,
    yaw: float = 0.0,
    roll: float = 0.0,
    blur: float = 150.0,
    illumination: float = 120.0,
) -> bytes:
    """Generates a synthetic image byte payload with test metadata for deterministic CV testing."""
    import numpy as np

    meta = {
        "face_count": face_count,
        "pitch": pitch,
        "yaw": yaw,
        "roll": roll,
        "blur": blur,
        "illumination": illumination,
    }
    raw_img = np.full((h, w, 3), int(illumination), dtype=np.uint8).tobytes()
    return json.dumps(meta).encode("utf-8") + b"||TEST_META||" + raw_img


@pytest.fixture
async def setup_enrollment_env(db_session: AsyncSession):
    admin = User(
        email="admin_enr@school.edu",
        password_hash=hash_password("Pass123!"),
        full_name="Admin Enrollment Test",
        role=UserRole.ADMIN,
    )
    student = Student(
        student_roll_number="CS2026-200",
        first_name="Frank",
        last_name="Underwood",
        email="frank@student.edu",
        department="CS",
        batch_year="2024-2028",
        biometric_consent_given=False,
    )
    db_session.add_all([admin, student])
    await db_session.commit()

    token = create_access_token(subject=admin.id, role=admin.role.value)
    headers = {"Authorization": f"Bearer {token}"}
    return admin, student, headers


@pytest.mark.asyncio
async def test_enrollment_requires_auth_and_consent(
    async_client: AsyncClient, setup_enrollment_env, db_session: AsyncSession
) -> None:
    admin, student, headers = setup_enrollment_env

    img_bytes = generate_dummy_image_bytes()
    files = {"file": ("test.jpg", img_bytes, "image/jpeg")}
    data = {"student_id": str(student.id), "sample_pose": "FRONTAL"}

    # 11. Enrollment requires authentication
    res_unauth = await async_client.post("/api/v1/enrollment/validate-sample", data=data, files=files)
    assert res_unauth.status_code == 401

    # 10. Enrollment blocked without consent
    files = {"file": ("test.jpg", img_bytes, "image/jpeg")}
    res_noconsent = await async_client.post(
        "/api/v1/enrollment/validate-sample", data=data, files=files, headers=headers
    )
    assert res_noconsent.status_code == 400
    assert "Biometric consent must be explicitly granted" in res_noconsent.json()["error"]["message"]


@pytest.mark.asyncio
async def test_face_sample_quality_validation(
    async_client: AsyncClient, setup_enrollment_env, db_session: AsyncSession
) -> None:
    admin, student, headers = setup_enrollment_env

    # Grant consent
    student.biometric_consent_given = True
    await db_session.commit()

    # 13. No-face image rejected
    no_face_bytes = generate_dummy_image_bytes(face_count=0)
    files = {"file": ("noface.jpg", no_face_bytes, "image/jpeg")}
    data = {"student_id": str(student.id), "sample_pose": "FRONTAL"}
    res_noface = await async_client.post(
        "/api/v1/enrollment/validate-sample", data=data, files=files, headers=headers
    )
    assert res_noface.status_code == 200
    assert res_noface.json()["is_valid"] is False
    assert "No face detected" in res_noface.json()["message"]

    # 14. Multiple-face image rejected
    multi_bytes = generate_dummy_image_bytes(face_count=2)
    files = {"file": ("multi.jpg", multi_bytes, "image/jpeg")}
    res_multi = await async_client.post(
        "/api/v1/enrollment/validate-sample", data=data, files=files, headers=headers
    )
    assert res_multi.status_code == 200
    assert res_multi.json()["is_valid"] is False
    assert "Multiple faces" in res_multi.json()["message"]

    # 15. Invalid blur sample rejected
    blur_bytes = generate_dummy_image_bytes(blur=30.0)
    files = {"file": ("blur.jpg", blur_bytes, "image/jpeg")}
    res_blur = await async_client.post(
        "/api/v1/enrollment/validate-sample", data=data, files=files, headers=headers
    )
    assert res_blur.status_code == 200
    assert res_blur.json()["is_valid"] is False
    assert "blurry" in res_blur.json()["message"]


@pytest.mark.asyncio
async def test_full_5_pose_enrollment_and_representative_vector(
    async_client: AsyncClient, setup_enrollment_env, db_session: AsyncSession
) -> None:
    """16. Valid sample accepted, 17. Required poses, 18. Status transitions, 23. Representative vector."""
    admin, student, headers = setup_enrollment_env
    student.biometric_consent_given = True
    await db_session.commit()

    poses = [
        ("FRONTAL", 0.0, 0.0),
        ("LEFT", 0.0, -15.0),
        ("RIGHT", 0.0, 15.0),
        ("UP", -12.0, 0.0),
        ("DOWN", 12.0, 0.0),
    ]

    for pose_name, pitch, yaw in poses:
        img_bytes = generate_dummy_image_bytes(pitch=pitch, yaw=yaw)
        files = {"file": ("sample.jpg", img_bytes, "image/jpeg")}
        data = {"student_id": str(student.id), "sample_pose": pose_name}

        res = await async_client.post(
            "/api/v1/enrollment/validate-sample", data=data, files=files, headers=headers
        )
        assert res.status_code == 200
        assert res.json()["is_valid"] is True

    # 18. Check status after 5 poses
    status_res = await async_client.get(
        f"/api/v1/enrollment/status/{student.id}", headers=headers
    )
    assert status_res.status_code == 200
    status_data = status_res.json()
    assert status_data["is_enrolled"] is True
    assert status_data["enrollment_status"] == "ENROLLED"
    assert len(status_data["missing_poses"]) == 0
    assert status_data["representative_embedding_ready"] is True

    # 23. Verify representative vector generated and stored in DB
    db_res = await db_session.execute(select(Student).where(Student.id == student.id))
    updated_student = db_res.scalar_one()
    await db_session.refresh(updated_student)
    assert updated_student.is_enrolled is True
    assert updated_student.representative_vector is not None
    assert len(updated_student.representative_vector) == 512 * 4  # 512 float32 = 2048 bytes


@pytest.mark.asyncio
async def test_revoked_biometric_data_cannot_be_used(
    async_client: AsyncClient, setup_enrollment_env
) -> None:
    """22. Revoked biometric data cannot be used for enrollment."""
    admin, student, headers = setup_enrollment_env

    # Revoke consent
    await async_client.delete(f"/api/v1/students/{student.id}/consent", headers=headers)

    img_bytes = generate_dummy_image_bytes()
    files = {"file": ("test.jpg", img_bytes, "image/jpeg")}
    data = {"student_id": str(student.id), "sample_pose": "FRONTAL"}

    res = await async_client.post(
        "/api/v1/enrollment/validate-sample", data=data, files=files, headers=headers
    )
    assert res.status_code == 400
    assert "Biometric consent must be explicitly granted" in res.json()["error"]["message"]

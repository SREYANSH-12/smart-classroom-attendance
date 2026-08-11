import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token, hash_password
from app.models.audit_log import AuditLog
from app.models.user import User, UserRole


@pytest.fixture
async def test_auth_headers(db_session: AsyncSession) -> dict[str, str]:
    admin = User(
        email="admin_stu@school.edu",
        password_hash=hash_password("Pass123!"),
        full_name="Admin Student Test",
        role=UserRole.ADMIN,
    )
    db_session.add(admin)
    await db_session.commit()
    token = create_access_token(subject=admin.id, role=admin.role.value)
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
async def test_student_crud_and_search(
    async_client: AsyncClient, test_auth_headers: dict[str, str]
) -> None:
    """1. Create, 2. Get, 3. List, 4. Update, 5. Deactivate, 6. Search student."""
    # 1. Create student
    create_payload = {
        "student_roll_number": "CS2026-101",
        "first_name": "Alice",
        "last_name": "Wong",
        "email": "alice.wong@student.edu",
        "department": "Computer Science",
        "batch_year": "2024-2028",
    }
    create_res = await async_client.post(
        "/api/v1/students", json=create_payload, headers=test_auth_headers
    )
    assert create_res.status_code == 201
    student_data = create_res.json()
    student_id = student_data["id"]
    assert student_data["student_roll_number"] == "CS2026-101"
    assert student_data["is_active"] is True
    assert student_data["biometric_consent_given"] is False
    assert student_data["is_enrolled"] is False

    # 19. Verify embeddings are NEVER returned in API responses
    assert "representative_vector" not in student_data
    assert "embedding_vector" not in student_data

    # 2. Get student
    get_res = await async_client.get(
        f"/api/v1/students/{student_id}", headers=test_auth_headers
    )
    assert get_res.status_code == 200
    assert get_res.json()["first_name"] == "Alice"

    # 4. Update student
    update_payload = {"first_name": "Alice Marie", "department": "Data Science"}
    update_res = await async_client.put(
        f"/api/v1/students/{student_id}", json=update_payload, headers=test_auth_headers
    )
    assert update_res.status_code == 200
    assert update_res.json()["first_name"] == "Alice Marie"
    assert update_res.json()["department"] == "Data Science"

    # 6. Search students
    search_res = await async_client.get(
        "/api/v1/students?search=Alice", headers=test_auth_headers
    )
    assert search_res.status_code == 200
    assert search_res.json()["total"] == 1
    assert search_res.json()["items"][0]["id"] == student_id

    # 3. List students
    list_res = await async_client.get("/api/v1/students", headers=test_auth_headers)
    assert list_res.status_code == 200
    assert list_res.json()["total"] >= 1

    # 5. Deactivate student
    deact_res = await async_client.post(
        f"/api/v1/students/{student_id}/deactivate", headers=test_auth_headers
    )
    assert deact_res.status_code == 200
    assert deact_res.json()["is_active"] is False


@pytest.mark.asyncio
async def test_biometric_consent_workflow(
    async_client: AsyncClient, test_auth_headers: dict[str, str]
) -> None:
    """7. Consent creation, 8. Consent retrieval, 9. Consent revocation."""
    # Create student
    create_res = await async_client.post(
        "/api/v1/students",
        json={
            "student_roll_number": "CS2026-102",
            "first_name": "Charlie",
            "last_name": "Brown",
            "email": "charlie@student.edu",
            "department": "CS",
            "batch_year": "2024-2028",
        },
        headers=test_auth_headers,
    )
    student_id = create_res.json()["id"]

    # 7. Grant Consent
    grant_res = await async_client.post(
        f"/api/v1/students/{student_id}/consent",
        json={"biometric_consent_given": True, "consent_policy_version": "v1.0"},
        headers=test_auth_headers,
    )
    assert grant_res.status_code == 200
    assert grant_res.json()["biometric_consent_given"] is True

    # 8. Retrieve Consent
    get_consent_res = await async_client.get(
        f"/api/v1/students/{student_id}/consent", headers=test_auth_headers
    )
    assert get_consent_res.status_code == 200
    assert get_consent_res.json()["biometric_consent_given"] is True

    # 9. Revoke Consent
    revoke_res = await async_client.delete(
        f"/api/v1/students/{student_id}/consent", headers=test_auth_headers
    )
    assert revoke_res.status_code == 200
    assert revoke_res.json()["biometric_consent_given"] is False
    assert revoke_res.json()["consent_revocation_timestamp"] is not None


@pytest.mark.asyncio
async def test_biometric_erasure_and_audit_log(
    async_client: AsyncClient, test_auth_headers: dict[str, str], db_session: AsyncSession
) -> None:
    """20. Biometric deletion & 21. Audit event created."""
    create_res = await async_client.post(
        "/api/v1/students",
        json={
            "student_roll_number": "CS2026-103",
            "first_name": "Diana",
            "last_name": "Prince",
            "email": "diana@student.edu",
            "department": "CS",
            "batch_year": "2024-2028",
        },
        headers=test_auth_headers,
    )
    student_id = create_res.json()["id"]

    # Delete biometrics (Right-to-Erasure)
    del_res = await async_client.delete(
        f"/api/v1/students/{student_id}/biometrics", headers=test_auth_headers
    )
    assert del_res.status_code == 200
    data = del_res.json()
    assert data["biometrics_deleted"] is True
    assert data["enrollment_status"] == "BIOMETRIC_REVOKED"

    # 21. Verify AuditLog event entry created in DB
    audit_res = await db_session.execute(
        select(AuditLog).where(
            AuditLog.action == "DELETE_BIOMETRIC_DATA",
            AuditLog.resource_id == str(student_id),
        )
    )
    audit = audit_res.scalar_one_or_none()
    assert audit is not None
    assert audit.resource_type == "Student"

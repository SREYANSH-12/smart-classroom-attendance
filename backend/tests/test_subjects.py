import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token
from app.models.user import User, UserRole


@pytest.mark.asyncio
async def test_subject_crud(
    async_client: AsyncClient, db_session: AsyncSession
) -> None:
    admin = User(
        email="admin_subj_mgr@example.com",
        password_hash="hash",
        full_name="Admin Subject Manager",
        role=UserRole.ADMIN,
    )
    db_session.add(admin)
    await db_session.commit()

    token = create_access_token(subject=str(admin.id), role=admin.role.value)
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Create Subject
    payload = {
        "code": "CS-301",
        "name": "Computer Vision & Deep Learning",
        "department": "Computer Science",
        "credits": 4,
    }
    res = await async_client.post("/api/v1/subjects", json=payload, headers=headers)
    assert res.status_code == 201
    subj_data = res.json()
    assert subj_data["code"] == "CS-301"
    subj_id = subj_data["id"]

    # 2. List Subjects
    list_res = await async_client.get("/api/v1/subjects", headers=headers)
    assert list_res.status_code == 200
    assert len(list_res.json()) >= 1

    # 3. Update Subject
    upd_res = await async_client.put(
        f"/api/v1/subjects/{subj_id}", json={"credits": 5}, headers=headers
    )
    assert upd_res.status_code == 200
    assert upd_res.json()["credits"] == 5

    # 4. Delete Subject
    del_res = await async_client.delete(f"/api/v1/subjects/{subj_id}", headers=headers)
    assert del_res.status_code == 204

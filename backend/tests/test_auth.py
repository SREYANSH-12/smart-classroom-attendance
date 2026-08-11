from datetime import timedelta
import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token, create_refresh_token, hash_password
from app.models.user import User, UserRole


@pytest.mark.asyncio
async def test_initial_bootstrap_registration_and_login(
    async_client: AsyncClient, db_session: AsyncSession
) -> None:
    """1. Bootstrap first admin user & 15. Verify password hash is never returned."""
    reg_payload = {
        "email": "admin@school.edu",
        "password": "SuperSecretPassword123!",
        "full_name": "Admin User",
        "role": "ADMIN",
    }
    response = await async_client.post("/api/v1/auth/register", json=reg_payload)
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "admin@school.edu"
    assert data["role"] == "ADMIN"
    assert "password" not in data
    assert "password_hash" not in data  # 15: Never returned by API

    # 14. Verify password is stored as hash in DB
    result = await db_session.execute(select(User).where(User.email == "admin@school.edu"))
    db_user = result.scalar_one()
    assert db_user.password_hash != "SuperSecretPassword123!"
    assert db_user.password_hash.startswith("$2b$") or db_user.password_hash.startswith("$2a$")

    # 1. Successful login
    login_payload = {"email": "admin@school.edu", "password": "SuperSecretPassword123!"}
    login_res = await async_client.post("/api/v1/auth/login", json=login_payload)
    assert login_res.status_code == 200
    token_data = login_res.json()
    assert "access_token" in token_data
    assert "refresh_token" in token_data
    assert token_data["token_type"] == "bearer"
    assert token_data["user"]["email"] == "admin@school.edu"


@pytest.mark.asyncio
async def test_incorrect_password(async_client: AsyncClient, db_session: AsyncSession) -> None:
    """2. Incorrect password login attempt."""
    user = User(
        email="teacher@school.edu",
        password_hash=hash_password("CorrectPass123!"),
        full_name="Teacher Smith",
        role=UserRole.TEACHER,
    )
    db_session.add(user)
    await db_session.commit()

    response = await async_client.post(
        "/api/v1/auth/login",
        json={"email": "teacher@school.edu", "password": "WrongPassword123!"},
    )
    assert response.status_code == 401
    assert "Invalid email or password" in response.json()["error"]["message"]


@pytest.mark.asyncio
async def test_nonexistent_user(async_client: AsyncClient) -> None:
    """3. Nonexistent user login attempt."""
    response = await async_client.post(
        "/api/v1/auth/login",
        json={"email": "ghost@school.edu", "password": "AnyPassword123!"},
    )
    assert response.status_code == 401
    assert "Invalid email or password" in response.json()["error"]["message"]


@pytest.mark.asyncio
async def test_invalid_and_expired_jwt(async_client: AsyncClient, db_session: AsyncSession) -> None:
    """4. Invalid JWT & 5. Expired JWT."""
    # Invalid token signature
    res1 = await async_client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer invalid.jwt.token.here"},
    )
    assert res1.status_code == 401

    # Expired token
    user = User(
        email="user_exp@school.edu",
        password_hash=hash_password("Pass123!"),
        full_name="Exp User",
        role=UserRole.TEACHER,
    )
    db_session.add(user)
    await db_session.commit()

    expired_token = create_access_token(
        subject=user.id,
        role=user.role.value,
        expires_delta=timedelta(seconds=-10),
    )
    res2 = await async_client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {expired_token}"},
    )
    assert res2.status_code == 401
    assert "Token has expired" in res2.json()["error"]["message"]


@pytest.mark.asyncio
async def test_wrong_token_type(async_client: AsyncClient, db_session: AsyncSession) -> None:
    """6. Wrong token type (Sending refresh token to access-token endpoint)."""
    user = User(
        email="user_type@school.edu",
        password_hash=hash_password("Pass123!"),
        full_name="Type User",
        role=UserRole.TEACHER,
    )
    db_session.add(user)
    await db_session.commit()

    refresh_token = create_refresh_token(subject=user.id, role=user.role.value)
    response = await async_client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {refresh_token}"},
    )
    assert response.status_code == 401
    assert "Expected 'access' token" in response.json()["error"]["message"]


@pytest.mark.asyncio
async def test_get_me_unauthenticated_and_authenticated(
    async_client: AsyncClient, db_session: AsyncSession
) -> None:
    """7. /me unauthenticated & 8. /me authenticated."""
    # 7. Unauthenticated
    res1 = await async_client.get("/api/v1/auth/me")
    assert res1.status_code == 401

    # 8. Authenticated
    user = User(
        email="me_user@school.edu",
        password_hash=hash_password("Pass123!"),
        full_name="Me User",
        role=UserRole.TEACHER,
    )
    db_session.add(user)
    await db_session.commit()

    token = create_access_token(subject=user.id, role=user.role.value)
    res2 = await async_client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res2.status_code == 200
    data = res2.json()
    assert data["email"] == "me_user@school.edu"
    assert data["role"] == "TEACHER"
    assert data["is_active"] is True


@pytest.mark.asyncio
async def test_rbac_permissions(async_client: AsyncClient, db_session: AsyncSession) -> None:
    """9. SUPER_ADMIN, 10. ADMIN, 11. TEACHER RBAC authorization."""
    admin = User(
        email="admin_rbac@school.edu",
        password_hash=hash_password("Pass123!"),
        full_name="Admin RBAC",
        role=UserRole.ADMIN,
    )
    teacher = User(
        email="teacher_rbac@school.edu",
        password_hash=hash_password("Pass123!"),
        full_name="Teacher RBAC",
        role=UserRole.TEACHER,
    )
    db_session.add_all([admin, teacher])
    await db_session.commit()

    admin_token = create_access_token(subject=admin.id, role=admin.role.value)
    teacher_token = create_access_token(subject=teacher.id, role=teacher.role.value)

    # Admin trying to register another teacher -> Allowed
    res_admin = await async_client.post(
        "/api/v1/auth/register",
        json={
            "email": "new_teacher@school.edu",
            "password": "NewPass123!",
            "full_name": "New Teacher",
            "role": "TEACHER",
        },
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert res_admin.status_code == 201

    # Teacher trying to register another user -> Forbidden (403)
    res_teacher = await async_client.post(
        "/api/v1/auth/register",
        json={
            "email": "unauth_reg@school.edu",
            "password": "NewPass123!",
            "full_name": "Unauth Reg",
            "role": "TEACHER",
        },
        headers={"Authorization": f"Bearer {teacher_token}"},
    )
    assert res_teacher.status_code == 403
    assert "Only administrators" in res_teacher.json()["error"]["message"]


@pytest.mark.asyncio
async def test_inactive_user_blocking(async_client: AsyncClient, db_session: AsyncSession) -> None:
    """12. Inactive user blocking."""
    inactive_user = User(
        email="inactive@school.edu",
        password_hash=hash_password("Pass123!"),
        full_name="Inactive User",
        role=UserRole.TEACHER,
        is_active=False,
    )
    db_session.add(inactive_user)
    await db_session.commit()

    # Login attempt
    login_res = await async_client.post(
        "/api/v1/auth/login",
        json={"email": "inactive@school.edu", "password": "Pass123!"},
    )
    assert login_res.status_code == 401
    assert "inactive" in login_res.json()["error"]["message"]

    # Direct token attempt
    token = create_access_token(subject=inactive_user.id, role=inactive_user.role.value)
    me_res = await async_client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert me_res.status_code == 401


@pytest.mark.asyncio
async def test_duplicate_user_registration(
    async_client: AsyncClient, db_session: AsyncSession
) -> None:
    """13. Duplicate user registration."""
    user = User(
        email="dup@school.edu",
        password_hash=hash_password("Pass123!"),
        full_name="Dup User",
        role=UserRole.ADMIN,
    )
    db_session.add(user)
    await db_session.commit()

    token = create_access_token(subject=user.id, role=user.role.value)
    res = await async_client.post(
        "/api/v1/auth/register",
        json={
            "email": "dup@school.edu",
            "password": "Pass123!",
            "full_name": "Dup User Two",
            "role": "TEACHER",
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 400
    assert "already exists" in res.json()["error"]["message"]


@pytest.mark.asyncio
async def test_refresh_token_and_logout_revocation(
    async_client: AsyncClient, db_session: AsyncSession
) -> None:
    """16. Refresh token behavior & 17. Logout/revocation behavior."""
    user = User(
        email="token_user@school.edu",
        password_hash=hash_password("Pass123!"),
        full_name="Token User",
        role=UserRole.TEACHER,
    )
    db_session.add(user)
    await db_session.commit()

    # Login to acquire tokens
    login_res = await async_client.post(
        "/api/v1/auth/login",
        json={"email": "token_user@school.edu", "password": "Pass123!"},
    )
    assert login_res.status_code == 200
    tokens = login_res.json()
    refresh_token_1 = tokens["refresh_token"]

    # 16. Refresh token to get new token pair
    ref_res = await async_client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": refresh_token_1},
    )
    assert ref_res.status_code == 200
    new_tokens = ref_res.json()
    refresh_token_2 = new_tokens["refresh_token"]
    assert refresh_token_2 != refresh_token_1

    # Attempting to reuse old refresh token_1 (should fail due to token rotation revocation)
    reuse_res = await async_client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": refresh_token_1},
    )
    assert reuse_res.status_code == 401
    assert "revoked" in reuse_res.json()["error"]["message"]

    # 17. Logout with refresh_token_2
    logout_res = await async_client.post(
        "/api/v1/auth/logout",
        json={"refresh_token": refresh_token_2},
    )
    assert logout_res.status_code == 200
    assert "logged out" in logout_res.json()["message"]

    # Attempting to use refresh_token_2 after logout (should fail)
    post_logout_res = await async_client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": refresh_token_2},
    )
    assert post_logout_res.status_code == 401

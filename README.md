# Smart Classroom Attendance System

Production-quality academic system designed for automated attendance tracking in 60-student capacity Theory and Laboratory classrooms using Computer Vision (InsightFace ArcFace embeddings), PostgreSQL, WebSockets, and React.

---

## Technical Architecture Overview

The system adheres strictly to **Clean Architecture** principles:
- **API Layer**: `backend/app/api/`
- **Service Layer**: `backend/app/services/`
- **Repository / Database Layer**: `backend/app/repositories/`, `backend/app/models/`
- **Computer Vision Subsystem**: `backend/app/cv/`
- **Configuration & Security**: `backend/app/core/`

Full system architecture and design specifications are documented in:
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)
- [`docs/DATABASE_DESIGN.md`](docs/DATABASE_DESIGN.md)
- [`docs/API_DESIGN.md`](docs/API_DESIGN.md)
- [`docs/IMPLEMENTATION_PLAN.md`](docs/IMPLEMENTATION_PLAN.md)

---

## Authentication & Authorization (RBAC)

The system uses **JWT Authentication** with password security powered by **bcrypt** (12 rounds):
- **Access Tokens**: Short-lived (60 mins), carrying subject UUID, role, token type, JTI claim, and expiration.
- **Refresh Tokens**: Long-lived (7 days), stored in the `refresh_tokens` database table with active revocation and token rotation on refresh/logout.
- **Role-Based Access Control (RBAC)**: Supported roles are `SUPER_ADMIN`, `ADMIN`, and `TEACHER`. Reusable FastAPI dependencies (`require_roles`, `get_current_active_user`) guard protected routes.

### Auth Endpoints
- `POST /api/v1/auth/login`: Authenticates credentials and returns token pair.
- `POST /api/v1/auth/register`: Restricted registration (Admin only).
- `GET /api/v1/auth/me`: Returns current user profile (never password hash).
- `POST /api/v1/auth/refresh`: Performs refresh token rotation.
- `POST /api/v1/auth/logout`: Revokes refresh token in database.

---

## Development Commands

### 1. Environment Setup
```bash
cp .env.example .env
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r backend/requirements.txt
```

### 2. Database Migrations
```bash
cd backend
alembic upgrade head
```

### 3. Running FastAPI Dev Server
```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

### 4. Running Pytest Suite
```bash
cd backend
pytest
```

---

## Interactive API Documentation

- **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)
- **OpenAPI Schema**: [http://localhost:8000/api/v1/openapi.json](http://localhost:8000/api/v1/openapi.json)

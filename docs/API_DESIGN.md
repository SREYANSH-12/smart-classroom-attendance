# API Design Specification: RESTful Endpoints & WebSockets

## 1. REST API Standards & Base Conventions

- **Base URL**: `/api/v1`
- **Content Type**: `application/json` (except multi-part image uploads for face enrollment sample validation).
- **Authentication**: `Authorization: Bearer <JWT_ACCESS_TOKEN>`
- **Standard Response Envelope**:
  ```json
  {
    "success": true,
    "data": { ... },
    "error": null,
    "timestamp": "2026-08-10T20:23:00Z"
  }
  ```
- **Error Response Envelope**:
  ```json
  {
    "success": false,
    "data": null,
    "error": {
      "code": "UNAUTHORIZED_ACCESS",
      "message": "Invalid or expired JWT token.",
      "details": null
    },
    "timestamp": "2026-08-10T20:23:00Z"
  }
  ```

---

## 2. Authentication & Authorization Endpoints (`/api/v1/auth`)

### 2.1 `POST /api/v1/auth/login`
- **Description**: Authenticate user credentials (email + password) and issue JWT access and refresh tokens.
- **Request Body**: `{ "email": "teacher@univ.edu", "password": "Pass123!" }`
- **Response Data (`200 OK`)**: TokenResponse object.

### 2.2 `GET /api/v1/auth/me`
- **Description**: Retrieve active user profile and permissions.
- **Headers**: `Authorization: Bearer <JWT_ACCESS_TOKEN>`

### 2.3 `POST /api/v1/auth/register`
- **Description**: Register a new user account (Restricted to `ADMIN`/`SUPER_ADMIN`).

### 2.4 `POST /api/v1/auth/refresh` & `POST /api/v1/auth/logout`
- **Description**: Token refresh and database revocation endpoints.

---

## 3. Student Management Endpoints (`/api/v1/students`)

### 3.1 `POST /api/v1/students`
- **Description**: Register a new student record.
- **Request Body**:
  ```json
  {
    "student_roll_number": "CS2026-001",
    "first_name": "Alice",
    "last_name": "Wong",
    "email": "alice.wong@student.edu",
    "department": "Computer Science",
    "batch_year": "2024-2028"
  }
  ```

### 3.2 `GET /api/v1/students`
- **Description**: List registered students with pagination, search, department, and enrollment filters.
- **Query Parameters**: `page`, `limit`, `search`, `department`, `enrollment_status`, `is_active`.

### 3.3 `GET /api/v1/students/{student_id}` & `PUT /api/v1/students/{student_id}`
- **Description**: Get student profile and update student attributes.

### 3.4 `POST /api/v1/students/{student_id}/deactivate`
- **Description**: Deactivate student account.

---

## 4. Biometric Consent & Privacy Endpoints (`/api/v1/students/{id}/consent`, `/biometrics`)

### 4.1 `POST /api/v1/students/{student_id}/consent`
- **Description**: Record explicit student biometric consent signature before face enrollment.
- **Request Body**: `{ "biometric_consent_given": true, "consent_policy_version": "v1.0" }`

### 4.2 `GET /api/v1/students/{student_id}/consent`
- **Description**: Retrieve biometric consent status and audit timestamp.

### 4.3 `DELETE /api/v1/students/{student_id}/consent`
- **Description**: Revoke biometric consent. Invalidates enrollment status and purges stored samples.

### 4.4 `DELETE /api/v1/students/{student_id}/biometrics`
- **Description**: **Right-to-Erasure Workflow**: Permanently deletes stored face sample embeddings, clears student representative vector, updates `enrollment_status = "BIOMETRIC_REVOKED"`, and records an immutable `AuditLog` entry.

---

## 5. Multi-Pose Face Enrollment Endpoints (`/api/v1/enrollment`)

### 5.1 `POST /api/v1/enrollment/validate-sample`
- **Description**: Upload a single face sample image during 5-pose wizard (`FRONTAL`, `LEFT`, `RIGHT`, `UP`, `DOWN`). Enforces explicit consent check, exactly 1 face detection, blur validation, illumination check, and head pose orientation validation.
- **Content-Type**: `multipart/form-data`
- **Form Fields**: `student_id` (UUID), `sample_pose` (Enum), `file` (Image binary).

### 5.2 `GET /api/v1/enrollment/status/{student_id}`
- **Description**: Retrieve list of completed poses, missing poses, and representative vector generation readiness.

### 5.3 `POST /api/v1/enrollment/finalize`
- **Description**: Computes L2-normalized centroid representative 512D ArcFace vector across all 5 pose samples and completes enrollment.

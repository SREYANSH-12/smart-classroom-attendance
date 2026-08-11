# Architecture Specification: Smart Classroom Attendance System

## 1. System Executive Summary

The **Smart Classroom Attendance System** is an enterprise-grade, high-accuracy, privacy-first computer vision and web application engineered for automated attendance management in academic environments (~60 students per classroom). It accommodates two distinct physical environments—**Theory Classrooms** (tiered or flat lecture configurations) and **Laboratory Classrooms** (workstation/bench configurations with equipment obstructions).

The system integrates real-time IP camera stream processing via OpenCV and InsightFace (ArcFace 512-dimensional embeddings), fast scalable vector search using FAISS, passive/active liveness detection, multi-frame identity verification state machines, and real-time dashboard notifications via WebSockets.

---

## 2. High-Level System Architecture

The project adheres strictly to **Clean Architecture** and **Layered Separation of Concerns**, ensuring high testability, modular maintenance, and decoupling of computer vision processing from web API endpoints.

```mermaid
graph TD
    subgraph Client Layer
        WebUI[React + TypeScript Single Page App]
        CamFeed[RTSP / IP Cameras]
    end

    subgraph API Gateway & Presentation Layer
        FastAPI[FastAPI Server]
        WSHub[WebSocket Connection Manager]
    end

    subgraph Business Logic & Service Layer
        AuthSvc[Auth & Security Service]
        EnrollSvc[Student Face Enrollment Service]
        AttendanceSvc[Attendance Management Service]
        ClassroomSvc[Classroom & Camera Geometry Service]
        ReportSvc[Pandas Analytics & Export Service]
        AuditSvc[Audit Logging Service]
    end

    subgraph Computer Vision Subsystem
        FrameCap[RTSP Frame Capture Engine]
        Detector[InsightFace SCRFD Detector]
        QualityEvaluator[Face Quality & Pose Estimator]
        Embedder[ArcFace Embedding Generator]
        FAISSSvc[FAISS Vector Indexing Manager]
        LivenessCheck[Anti-Spoofing & Liveness Engine]
        MultiFrame[Multi-Frame State Confirmation Tracker]
    end

    subgraph Data & Persistence Layer
        PostgreSQL[(PostgreSQL Relational DB)]
        FAISSIndex[(FAISS In-Memory Vector Storage)]
    end

    WebUI <-->|REST API / JSON| FastAPI
    WebUI <-->|WebSockets| WSHub
    CamFeed -->|RTSP H.264 Stream| FrameCap

    FastAPI --> AuthSvc
    FastAPI --> EnrollSvc
    FastAPI --> AttendanceSvc
    FastAPI --> ClassroomSvc
    FastAPI --> ReportSvc
    FastAPI --> AuditSvc

    AttendanceSvc <--> FrameCap
    FrameCap --> Detector
    Detector --> QualityEvaluator
    QualityEvaluator --> Embedder
    Embedder --> FAISSSvc
    FAISSSvc --> LivenessCheck
    LivenessCheck --> MultiFrame
    MultiFrame -->|Confirmed Match| AttendanceSvc

    AttendanceSvc -->|Save Record| PostgreSQL
    AttendanceSvc -->|Real-time Alert| WSHub
    EnrollSvc -->|Save Profile| PostgreSQL
    EnrollSvc -->|Add Representative Vector| FAISSSvc
    AuditSvc -->|Log Event| PostgreSQL
```

---

## 3. Layered Architectural Blueprint

The backend is structured into distinct, non-overlapping architectural layers:

```
┌─────────────────────────────────────────────────────────┐
│                    API / Routing Layer                  │
│       (FastAPI Routers, Request/Response Pydantic)      │
└───────────────────────────┬─────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────┐
│                      Service Layer                      │
│   (Business Rules, Workflows, Orchestration, Privacy)   │
└───────────────────────────┬─────────────────────────────┘
                            │
            ┌───────────────┴───────────────┐
            │                               │
┌───────────▼──────────────┐   ┌────────────▼────────────┐
│ Repository / Data Layer  │   │ Computer Vision Layer   │
│ (SQLAlchemy, PostgreSQL) │   │ (InsightFace, FAISS)    │
└──────────────────────────┘   └─────────────────────────┘
```

1. **API Layer (`app/api/v1/`)**:
   - Handles HTTP routing, input validation (Pydantic), query parsing, WebSocket protocol handling, and error response formatting.
   - Enforces authentication context via dependency injection (`Depends(get_current_user)`).

2. **Service Layer (`app/services/`)**:
   - Encapsulates pure business logic: enrollment qualification, attendance marking rules, late-threshold algorithms, report aggregation, privacy consent validation, and audit trail dispatching.

3. **Repository / Persistence Layer (`app/repositories/`)**:
   - Manages data operations using SQLAlchemy 2.0 ORM.
   - Encapsulates raw queries and database abstractions for `Student`, `Attendance`, `Classroom`, `ClassSession`, `User`, `AuditLog`, etc.

4. **Computer Vision Subsystem (`app/cv/`)**:
   - Operates isolated background processing threads for camera streams.
   - Manages model inference (RetinaFace/SCRFD face detection, ArcFace embedding generation, face landmark extraction, blur and lighting analysis).
   - Manages FAISS vector index creation, loading, updating, and similarity searching.

5. **Security & Authentication Layer (`app/core/security.py`)**:
   - Encrypts sensitive fields, hashes passwords using bcrypt, issues and verifies JWT access/refresh tokens, enforces Role-Based Access Control (RBAC).

6. **Configuration & Core Infrastructure (`app/core/config.py`)**:
   - Centralized environment setting management using `pydantic-settings`. Reads DB connection strings, JWT secrets, camera buffer sizes, FAISS threshold defaults, and threshold limits.

---

## 4. Directory Structure

```
smart-classroom-attendance/
├── docs/
│   ├── ARCHITECTURE.md
│   ├── DATABASE_DESIGN.md
│   ├── API_DESIGN.md
│   └── IMPLEMENTATION_PLAN.md
├── docker/
│   ├── Dockerfile.backend
│   ├── Dockerfile.frontend
│   ├── docker-compose.yml
│   └── postgresql.conf
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── security.py
│   │   │   ├── database.py
│   │   │   ├── exceptions.py
│   │   │   └── logging.py
│   │   ├── models/             # SQLAlchemy ORM Models
│   │   │   ├── user.py
│   │   │   ├── student.py
│   │   │   ├── face_enrollment.py
│   │   │   ├── classroom.py
│   │   │   ├── camera.py
│   │   │   ├── subject.py
│   │   │   ├── class_session.py
│   │   │   ├── attendance.py
│   │   │   └── audit_log.py
│   │   ├── schemas/            # Pydantic Request/Response Schemas
│   │   │   ├── auth.py
│   │   │   ├── student.py
│   │   │   ├── enrollment.py
│   │   │   ├── classroom.py
│   │   │   ├── camera.py
│   │   │   ├── session.py
│   │   │   ├── attendance.py
│   │   │   └── audit.py
│   │   ├── repositories/       # Database Operations
│   │   │   ├── base.py
│   │   │   ├── student_repository.py
│   │   │   ├── attendance_repository.py
│   │   │   ├── classroom_repository.py
│   │   │   └── audit_repository.py
│   │   ├── services/           # Business Logic Layer
│   │   │   ├── auth_service.py
│   │   │   ├── student_service.py
│   │   │   ├── enrollment_service.py
│   │   │   ├── recognition_service.py
│   │   │   ├── attendance_service.py
│   │   │   ├── classroom_service.py
│   │   │   ├── report_service.py
│   │   │   └── audit_service.py
│   │   ├── cv/                 # Computer Vision Subsystem
│   │   │   ├── detector.py          # InsightFace SCRFD detector wrapper
│   │   │   ├── embedder.py          # ArcFace 512D vector extractor
│   │   │   ├── quality.py           # Blur (Laplacian), light, pose validator
│   │   │   ├── faiss_manager.py     # FAISS Index FlatIP / IndexIVFFlat engine
│   │   │   ├── liveness.py          # Anti-spoofing texture/eye-blink evaluator
│   │   │   ├── multi_frame.py       # State tracker for consecutive frame verification
│   │   │   └── camera_stream.py     # Multi-threaded RTSP frame ingest
│   │   ├── api/                # REST & WebSocket API Routes
│   │   │   ├── v1/
│   │   │   │   ├── auth.py
│   │   │   │   ├── students.py
│   │   │   │   ├── enrollment.py
│   │   │   │   ├── classrooms.py
│   │   │   │   ├── cameras.py
│   │   │   │   ├── subjects.py
│   │   │   │   ├── sessions.py
│   │   │   │   ├── attendance.py
│   │   │   │   ├── reports.py
│   │   │   │   └── audit.py
│   │   │   └── websockets/
│   │   │       └── attendance_ws.py
│   │   └── utils/
│   │       ├── geometry.py          # Camera FOV & classroom coverage math
│   │       └── exporter.py          # Pandas Excel/CSV formatters
│   ├── alembic/
│   │   ├── versions/
│   │   └── env.py
│   ├── tests/
│   │   ├── unit/
│   │   ├── integration/
│   │   └── cv_benchmarks/
│   ├── requirements.txt
│   └── alembic.ini
└── frontend/
    ├── public/
    ├── src/
    │   ├── assets/
    │   ├── components/
    │   │   ├── common/         # Buttons, Modals, Badges, Tables
    │   │   ├── layout/         # Sidebar, Header, PageContainer
    │   │   ├── dashboard/      # Stat Cards, Live Feed Overlay, WS Status
    │   │   ├── enrollment/     # Multi-Pose Camera Capture Wizard
    │   │   └── classroom/      # Interactive Classroom Geometry Visualizer
    │   ├── context/            # AuthContext, WebSocketContext
    │   ├── hooks/              # useAuth, useWebSocket, useCameraFeed
    │   ├── pages/              # 10 Main Application Views
    │   │   ├── LoginPage.tsx
    │   │   ├── DashboardPage.tsx
    │   │   ├── StudentsPage.tsx
    │   │   ├── StudentEnrollmentPage.tsx
    │   │   ├── ClassroomsPage.tsx
    │   │   ├── ClassroomDetailPage.tsx
    │   │   ├── SessionsPage.tsx
    │   │   ├── LiveAttendancePage.tsx
    │   │   ├── AttendanceHistoryPage.tsx
    │   │   ├── ReportsPage.tsx
    │   │   └── AuditLogsPage.tsx
    │   ├── services/           # Axios API Client Modules
    │   │   ├── api.ts
    │   │   ├── authService.ts
    │   │   ├── studentService.ts
    │   │   ├── attendanceService.ts
    │   │   └── reportService.ts
    │   ├── types/              # TypeScript Interfaces & Enums
    │   │   ├── student.ts
    │   │   ├── attendance.ts
    │   │   ├── classroom.ts
    │   │   └── api.ts
    │   ├── utils/              # Formatting & Helper Utilities
    │   ├── App.tsx
    │   ├── main.tsx
    │   └── index.css
    ├── package.json
    ├── tsconfig.json
    ├── vite.config.ts
    └── tailwind.config.js
```

---

## 5. Computer Vision & Recognition Engine Architecture

### 5.1 Face Detection & Quality Filtering
- **Detector**: InsightFace `SCRFD` (Sample and Computation Redistribution for Face Detection) optimized for multi-face detection in crowded classrooms.
- **Quality Checks**:
  1. **Detection Count**: Exactly 1 face during enrollment capture; arbitrary faces during live frame recognition.
  2. **Resolution & Size**: Bounding box minimum width/height $\ge 80 \times 80$ pixels.
  3. **Sharpness / Blur**: Variance of Laplacian $\ge 100.0$.
  4. **Illumination**: Mean pixel luminance between $40$ and $220$ (scale 0-255).
  5. **Head Pose Estimation**: 3D Landmarks evaluation; Pitch $\le \pm 15^\circ$, Yaw $\le \pm 20^\circ$, Roll $\le \pm 15^\circ$.

```
Raw Camera Frame
   │
   ▼
[SCRFD Multi-Face Detector] ──► Bounding Boxes & 5 Landmarks (Eyes, Nose, Mouth Corners)
   │
   ▼
[Face Quality & Alignment Pipeline]
   ├── Filter 1: Min Size >= 80x80px
   ├── Filter 2: Laplacian Blur Variance >= 100
   ├── Filter 3: Illumination Range [40, 220]
   └── Filter 4: Pose Angle (Yaw/Pitch/Roll) Validation
   │
   ▼
[Similarity Alignment & Normalization] ──► 112x112 Cropped Aligned Face
```

### 5.2 Vector Embedding & Representative Profile
- **Embedding Model**: ArcFace (ResNet50 / LResNet100E-IR backbone trained on MS1MV2), producing a normalized 512-dimensional floating-point vector $v \in \mathbb{R}^{512}$ where $\|v\|_2 = 1.0$.
- **Enrollment Workflow**:
  - Requires 5 poses: **Frontal**, **Slight Left (~15-20°)**, **Slight Right (~15-20°)**, **Slightly Up (~10-15°)**, **Slightly Down (~10-15°)**.
  - Extracts 5 embedding vectors $\{v_1, v_2, v_3, v_4, v_5\}$.
  - Validates intra-vector consistency: Cosine Similarity between sample vectors must exceed $0.70$.
  - Computes **Representative Vector** $\bar{v}$ via quality-weighted centroid averaging:
    $$\bar{v} = \frac{\sum_{i=1}^5 w_i v_i}{\|\sum_{i=1}^5 w_i v_i\|_2}$$
    where $w_i$ is the normalized quality score of sample $i$.

### 5.3 Scalable Similarity Search with FAISS
- **Index Architecture**: In-memory `faiss.IndexFlatIP` (Inner Product, identical to Cosine Similarity for normalized L2 vectors) or `faiss.IndexIVFFlat` for large student bodies.
- **Index Management**:
  - On application startup, FAISS index is loaded with active student representative embeddings.
  - Mapping table maps `FAISS index_id` $\leftrightarrow$ `Student ID`.
  - Dynamic add/remove operations when students are enrolled or biometric records deleted.
- **Matching Threshold**:
  - Match Similarity Score $S = v_{\text{query}} \cdot v_{\text{enrolled}} \in [-1, 1]$.
  - Acceptance Threshold: $S \ge 0.68$ (False Accept Rate $< 0.001\%$).

### 5.3.1 PostgreSQL to FAISS Indexing Architecture
- **Primary Source of Truth**: PostgreSQL database stores the authoritative student records and encrypted `representative_vector` 512D ArcFace embeddings.
- **In-Memory Acceleration Index**: `FaceVectorIndex` (FAISS) acts as an ephemeral, high-speed similarity search layer initialized in memory.
- **Lifecycle & Rebuild**:
  1. On application startup or container restart, `FaceVectorIndex.rebuild(db)` queries PostgreSQL for all active (`is_active = True`), consent-granted (`biometric_consent_given = True`), enrolled (`enrollment_status = ENROLLED`) students with non-null representative vectors.
  2. Embeddings are validated (512-D, finite numbers, non-zero L2 norm) and loaded into FAISS `IndexFlatIP`.
  3. A thread-safe bi-directional lookup map (`faiss_id <-> student_id`) preserves mapping integrity across additions, updates, removals, and index rebuilds.
  4. When student consent is revoked or biometric data is deleted (`DELETE /students/{id}/biometrics`), the student's vector is purged immediately from the active FAISS index (`remove_student(student_id)`).

### 5.4 Liveness / Anti-Spoofing & Multi-Frame Confirmation State Machine
To guarantee defense against photo printouts, screen playback, and transient misclassifications:

1. **Liveness Verification**:
   - Multi-Scale Texture Analysis (Fourier Spectrum / LBP variance on face crops).
   - Micro-motion & blink tracking across consecutive frames.
2. **Multi-Frame Confirmation State Machine**:
   - Maintains a rolling temporal buffer of size $M=10$ frames per detected candidate trajectory.
   - Requires at least $N=5$ consistent positive recognitions for the same `Student ID` within a 3-second window before declaring identity verification.

```mermaid
stateDiagram-v2
    [*] --> Idle: Frame Arrives
    Idle --> FaceDetected: Face Bounding Box Found
    FaceDetected --> QualityCheck: Size/Blur/Light OK
    FaceDetected --> Idle: Low Quality Sample
    QualityCheck --> EmbeddingExtracted: ArcFace Vector Generated
    EmbeddingExtracted --> FAISSSearch: Vector Match in FAISS
    FAISSSearch --> LivenessCheck: Cosine Similarity >= 0.68
    FAISSSearch --> Idle: Match Rejected (< 0.68)
    LivenessCheck --> AccumulatingFrames: Liveness Passed
    LivenessCheck --> FlagSpoof: Liveness Failed (Log Alert)
    AccumulatingFrames --> IdentityConfirmed: N=5 Matches in M=10 Window
    AccumulatingFrames --> AccumulatingFrames: Count < 5
    IdentityConfirmed --> AttendanceRecorded: Prevent Duplicate check passed
    AttendanceRecorded --> Idle: Broadcast via WebSocket
```

---

## 6. Classroom Geometry & Camera Coverage Planning Model

To ensure reliable coverage in 60-student rooms without face occlusion:

- **Theory Classroom**:
  - Tiered seating rows facing a central focal point (podium).
  - Front wall elevated cameras ($Z=2.8\text{m}-3.2\text{m}$) with downward tilt angle ($\theta = 15^\circ-25^\circ$) targeting student faces without rear-head obstruction.
- **Laboratory Classroom**:
  - Horizontal workbenches with monitors/equipment.
  - Dual camera placement (Front Left & Front Right diagonal angles) to mitigate occlusion caused by computer monitors and lab apparati.

### Coverage Math Formulation
For camera $k$ at position $(X_k, Y_k, Z_k)$ with Field of View angles $(\phi_h, \phi_v)$ and orientation pitch $\theta$:

- Effective frustum projection onto desktop/row plane $Z_{seat}$:
  $$\text{Depth}_{\text{min}} = \frac{Z_k - Z_{seat}}{\tan(\theta + \phi_v/2)}, \quad \text{Depth}_{\text{max}} = \frac{Z_k - Z_{seat}}{\tan(\theta - \phi_v/2)}$$
- The system geometry engine evaluates seat matrix $(r, c)$ coordinates to ensure every student seat is within the frustum of at least 1 camera with facial resolution $\ge 80$ px.

---

## 7. Privacy, Security & Biometric Compliance Framework

The system treats biometric data with maximum security controls conforming to GDPR/FERPA guidelines:

1. **Explicit Biometric Consent**:
   - `Student` model contains `biometric_consent_given` (Boolean), `consent_timestamp`, and `consent_policy_version`.
   - Enrollment is strictly blocked unless `biometric_consent_given == True`.
2. **Secure Embedding Storage**:
   - Vector embeddings are stored as encrypted binary blobs (`BYTEA`) in PostgreSQL or isolated vector storage with restricted direct DB user access.
   - Raw embeddings are **NEVER** exposed via standard public REST API endpoints or response schemas.
3. **No Unnecessary Video Retention**:
   - Live video stream frames are processed ephemerally in RAM memory.
   - Video feeds are never recorded or written to disk, except for optional temporary debugging frames in volatile RAM buffers.
4. **Right to Erasure (Biometric Deletion)**:
   - Automated endpoint `/api/v1/students/{id}/biometrics` permanently purges face sample metadata, representative vectors, and removes the student from active FAISS indices.
5. **Role-Based Access Control (RBAC)**:
   - Roles: `SUPER_ADMIN`, `ADMIN`, `TEACHER`, `STUDENT`.
   - Strict permission checks on enrollment, camera stream management, manual attendance override, and report export.
6. **Immutable Audit Logging**:
   - Every administrative action (consent state updates, manual attendance overrides, camera edits, biometric deletions) writes an append-only log entry to `AuditLog`.

---

## 8. Real-Time WebSockets Architecture

Real-time attendance feeds are pushed to the React Frontend over authenticated WebSockets.

- **WebSocket Endpoint**: `/ws/classroom/{classroom_id}` or `/ws/session/{session_id}`
- **Authentication**: JWT token passed via connection query parameter or handshake header.
- **Message Types**:
  - `ATTENDANCE_MARKED`: Pushed when a student identity is confirmed and attendance is logged.
  - `FRAME_PREVIEW_METADATA`: Pushes bounding boxes, liveness scores, and detection counts for live dashboard visualization (without sending heavy uncompressed video streams).
  - `CAMERA_STATUS_CHANGED`: Pushes camera offline/online health events.
  - `SESSION_STATE_CHANGED`: Pushes session start, pause, and end events.

---

## 9. Technology Stack Matrix

| Domain | Technology | Justification |
| :--- | :--- | :--- |
| **Frontend Framework** | React 18 + TypeScript | Type safety, component reusability, modern hooks architecture |
| **Styling** | Tailwind CSS | Utility-first, responsive, dark-mode ready, glassmorphism design |
| **State & Routing** | React Router v6, Context API | Client-side routing, centralized auth & WS state management |
| **HTTP & WS** | Axios, Native WebSocket API | Standardized API client with interceptors, resilient auto-reconnect WS |
| **Backend API** | Python 3.12 + FastAPI | High-performance asynchronous REST endpoints, auto OpenAPI docs |
| **Database ORM** | SQLAlchemy 2.0 + AsyncPG / Psycopg3 | Type-safe ORM, async database driver support |
| **Database** | PostgreSQL 16 | Relational consistency, robust indexing, spatial/vector compatibility |
| **Computer Vision** | OpenCV, InsightFace (SCRFD/ArcFace) | Industry benchmark detection & embedding models (512D vectors) |
| **Vector Search** | FAISS (Facebook AI Similarity Search) | Ultra-fast sub-millisecond vector indexing & Cosine similarity search |
| **Data Analytics** | Pandas, OpenPyXL | High-speed attendance aggregation, flexible CSV/Excel generation |
| **Containerization** | Docker, Docker Compose | Orchestration of frontend, backend, PostgreSQL, and CV worker containers |

---

## 10. Summary & Sign-off

This architectural specification provides the complete blueprint for the **Smart Classroom Attendance System**, guaranteeing high precision recognition, sub-second latency, enterprise clean architecture, and total privacy compliance.

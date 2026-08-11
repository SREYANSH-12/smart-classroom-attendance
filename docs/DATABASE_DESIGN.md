# Database Design & Schema Specification: Smart Classroom Attendance System

## 1. Overview & ER Diagram

The database architecture is designed for **PostgreSQL 16** using **SQLAlchemy 2.0 ORM**. It guarantees relational integrity, strict multi-table constraints, fast indexing for real-time query performance, and secure handling of biometric vector metadata.

```mermaid
erDiagram
    User ||--o{ ClassSession : "teaches"
    User ||--o{ AuditLog : "initiates action"
    Student ||--o{ FaceEnrollment : "has enrollment samples"
    Student ||--o{ Attendance : "records attendance"
    Classroom ||--o{ Camera : "contains cameras"
    Classroom ||--o{ ClassSession : "hosts sessions"
    Subject ||--o{ ClassSession : "scheduled in"
    ClassSession ||--o{ Attendance : "generates attendance"
    Camera ||--o{ Attendance : "captures verification"

    User {
        uuid id PK
        string email UK
        string password_hash
        string full_name
        enum role "SUPER_ADMIN, ADMIN, TEACHER"
        boolean is_active
        datetime created_at
    }

    Student {
        uuid id PK
        string student_roll_number UK
        string first_name
        string last_name
        string email UK
        string department
        string batch_year
        boolean biometric_consent_given
        datetime consent_timestamp
        string consent_policy_version
        boolean is_enrolled
        datetime created_at
    }

    FaceEnrollment {
        uuid id PK
        uuid student_id FK
        enum sample_pose "FRONTAL, LEFT, RIGHT, UP, DOWN"
        string image_sample_path
        float quality_score
        float blur_score
        float illumination_score
        float pose_pitch
        float pose_yaw
        float pose_roll
        bytea embedding_vector
        datetime captured_at
    }

    Classroom {
        uuid id PK
        string name UK
        enum classroom_type "THEORY, LABORATORY"
        float length_meters
        float width_meters
        float height_meters
        int number_of_rows
        int total_seats
        datetime created_at
    }

    Camera {
        uuid id PK
        uuid classroom_id FK
        string name
        string rtsp_url
        float position_x
        float position_y
        float position_z
        float orientation_pitch
        float orientation_yaw
        float fov_degrees
        boolean is_active
        datetime created_at
    }

    Subject {
        uuid id PK
        string code UK
        string name
        string department
        int credits
        datetime created_at
    }

    ClassSession {
        uuid id PK
        uuid subject_id FK
        uuid classroom_id FK
        uuid teacher_id FK
        date session_date
        time start_time
        time end_time
        enum status "SCHEDULED, IN_PROGRESS, COMPLETED, CANCELLED"
        datetime created_at
    }

    Attendance {
        uuid id PK
        uuid student_id FK
        uuid session_id FK
        uuid subject_id FK
        uuid classroom_id FK
        uuid camera_id FK
        datetime timestamp
        enum status "PRESENT, LATE, ABSENT"
        float recognition_confidence
        enum verification_method "FACE_RECOGNITION, MANUAL_OVERRIDE"
        datetime created_at
    }

    AuditLog {
        uuid id PK
        uuid user_id FK
        string action
        string resource_type
        string resource_id
        jsonb details
        string ip_address
        datetime timestamp
    }
```

---

## 2. Table Schemas & Data Dictionary

### 2.1 Table: `users`
Stores administrative and teaching staff credentials and permissions.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PRIMARY KEY`, Default `gen_random_uuid()` | Unique user identifier |
| `email` | `VARCHAR(255)` | `UNIQUE`, `NOT NULL`, Indexed | User email for login |
| `password_hash` | `VARCHAR(255)` | `NOT NULL` | Bcrypt hashed password |
| `full_name` | `VARCHAR(150)` | `NOT NULL` | First and last name |
| `role` | `ENUM` | `NOT NULL` | `'SUPER_ADMIN'`, `'ADMIN'`, `'TEACHER'` |
| `is_active` | `BOOLEAN` | `NOT NULL`, Default `true` | Account activation flag |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL`, Default `NOW()` | Record creation timestamp |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL`, Default `NOW()` | Record update timestamp |

### 2.2 Table: `students`
Stores student master records and privacy/biometric consent tracking.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PRIMARY KEY`, Default `gen_random_uuid()` | Unique student identifier |
| `student_roll_number`| `VARCHAR(50)` | `UNIQUE`, `NOT NULL`, Indexed | University roll / registration number |
| `first_name` | `VARCHAR(100)` | `NOT NULL` | Student first name |
| `last_name` | `VARCHAR(100)` | `NOT NULL` | Student last name |
| `email` | `VARCHAR(255)` | `UNIQUE`, `NOT NULL`, Indexed | Academic email address |
| `department` | `VARCHAR(100)` | `NOT NULL` | Department name (e.g., Computer Science) |
| `batch_year` | `VARCHAR(20)` | `NOT NULL` | Academic batch (e.g., 2024-2028) |
| `biometric_consent_given`| `BOOLEAN` | `NOT NULL`, Default `false` | Explicit consent toggle |
| `consent_timestamp` | `TIMESTAMPTZ` | `NULLABLE` | Timestamp when consent was signed |
| `consent_policy_version`| `VARCHAR(20)`| `NULLABLE` | Version of consent document signed |
| `is_enrolled` | `BOOLEAN` | `NOT NULL`, Default `false` | True when 5 samples + vector ready |
| `representative_vector`| `BYTEA` | `NULLABLE` | Encrypted ArcFace 512D vector binary |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL`, Default `NOW()` | Creation timestamp |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL`, Default `NOW()` | Update timestamp |

### 2.3 Table: `face_enrollments`
Stores individual pose sample metadata during the multi-pose face enrollment workflow.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PRIMARY KEY`, Default `gen_random_uuid()` | Unique enrollment sample ID |
| `student_id` | `UUID` | `FOREIGN KEY (students.id) ON DELETE CASCADE`, `NOT NULL` | Reference to student |
| `sample_pose` | `ENUM` | `NOT NULL` | `'FRONTAL'`, `'LEFT'`, `'RIGHT'`, `'UP'`, `'DOWN'` |
| `quality_score` | `FLOAT` | `NOT NULL` | Overall quality metric [0.0 - 1.0] |
| `blur_score` | `FLOAT` | `NOT NULL` | Laplacian variance metric |
| `illumination_score`| `FLOAT` | `NOT NULL` | Luminance mean score [0 - 255] |
| `pose_pitch` | `FLOAT` | `NOT NULL` | Pitch angle degrees |
| `pose_yaw` | `FLOAT` | `NOT NULL` | Yaw angle degrees |
| `pose_roll` | `FLOAT` | `NOT NULL` | Roll angle degrees |
| `embedding_vector` | `BYTEA` | `NOT NULL` | ArcFace 512D vector for this sample |
| `captured_at` | `TIMESTAMPTZ` | `NOT NULL`, Default `NOW()` | Capture timestamp |

### 2.4 Table: `classrooms`
Stores physical dimension specifications and seating arrangements for coverage planning.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PRIMARY KEY`, Default `gen_random_uuid()` | Unique classroom ID |
| `name` | `VARCHAR(100)` | `UNIQUE`, `NOT NULL` | Room designation (e.g., L-101, Lab-2) |
| `classroom_type` | `ENUM` | `NOT NULL` | `'THEORY'`, `'LABORATORY'` |
| `length_meters` | `FLOAT` | `NOT NULL` | Room length in meters |
| `width_meters` | `FLOAT` | `NOT NULL` | Room width in meters |
| `height_meters` | `FLOAT` | `NOT NULL` | Ceiling height in meters |
| `number_of_rows` | `INT` | `NOT NULL` | Seating row count |
| `total_seats` | `INT` | `NOT NULL` | Total student capacity (~60) |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL`, Default `NOW()` | Creation timestamp |

### 2.5 Table: `cameras`
Stores IP camera specifications, RTSP stream URLs, and 3D positioning metadata.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PRIMARY KEY`, Default `gen_random_uuid()` | Unique camera ID |
| `classroom_id` | `UUID` | `FOREIGN KEY (classrooms.id) ON DELETE CASCADE`, `NOT NULL` | Assigned classroom |
| `name` | `VARCHAR(100)` | `NOT NULL` | Camera label (e.g., Cam-Front-Left) |
| `rtsp_url` | `VARCHAR(500)` | `NOT NULL` | RTSP network stream URI |
| `position_x` | `FLOAT` | `NOT NULL` | X coordinate (meters from origin) |
| `position_y` | `FLOAT` | `NOT NULL` | Y coordinate (meters from origin) |
| `position_z` | `FLOAT` | `NOT NULL` | Elevation height (meters) |
| `orientation_pitch`| `FLOAT` | `NOT NULL` | Downward tilt angle (degrees) |
| `orientation_yaw` | `FLOAT` | `NOT NULL` | Horizontal rotation (degrees) |
| `fov_degrees` | `FLOAT` | `NOT NULL` | Horizontal lens Field of View |
| `is_active` | `BOOLEAN` | `NOT NULL`, Default `true` | Stream active state |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL`, Default `NOW()` | Creation timestamp |

### 2.6 Table: `subjects`
Academic courses mapped to sessions and attendance records.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PRIMARY KEY`, Default `gen_random_uuid()` | Unique subject ID |
| `code` | `VARCHAR(20)` | `UNIQUE`, `NOT NULL`, Indexed | Course code (e.g., CS401) |
| `name` | `VARCHAR(200)` | `NOT NULL` | Full course title |
| `department` | `VARCHAR(100)` | `NOT NULL` | Managing department |
| `credits` | `INT` | `NOT NULL` | Credit points |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL`, Default `NOW()` | Creation timestamp |

### 2.7 Table: `class_sessions`
Represents an active or scheduled lecture or lab session.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PRIMARY KEY`, Default `gen_random_uuid()` | Unique session ID |
| `subject_id` | `UUID` | `FOREIGN KEY (subjects.id) ON DELETE RESTRICT`, `NOT NULL` | Scheduled subject |
| `classroom_id` | `UUID` | `FOREIGN KEY (classrooms.id) ON DELETE RESTRICT`, `NOT NULL` | Host classroom |
| `teacher_id` | `UUID` | `FOREIGN KEY (users.id) ON DELETE RESTRICT`, `NOT NULL` | Conducting instructor |
| `session_date` | `DATE` | `NOT NULL`, Indexed | Calendar date of session |
| `start_time` | `TIME` | `NOT NULL` | Scheduled start time |
| `end_time` | `TIME` | `NOT NULL` | Scheduled end time |
| `status` | `ENUM` | `NOT NULL`, Default `'SCHEDULED'` | `'SCHEDULED'`, `'IN_PROGRESS'`, `'COMPLETED'`, `'CANCELLED'` |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL`, Default `NOW()` | Creation timestamp |

### 2.8 Table: `attendance`
Stores verified student attendance records with full recognition provenance.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PRIMARY KEY`, Default `gen_random_uuid()` | Unique attendance ID |
| `student_id` | `UUID` | `FOREIGN KEY (students.id) ON DELETE CASCADE`, `NOT NULL` | Verified student |
| `session_id` | `UUID` | `FOREIGN KEY (class_sessions.id) ON DELETE CASCADE`, `NOT NULL` | Associated session |
| `subject_id` | `UUID` | `FOREIGN KEY (subjects.id) ON DELETE RESTRICT`, `NOT NULL` | Course reference |
| `classroom_id` | `UUID` | `FOREIGN KEY (classrooms.id) ON DELETE RESTRICT`, `NOT NULL` | Room reference |
| `camera_id` | `UUID` | `FOREIGN KEY (cameras.id) ON DELETE SET NULL`, `NULLABLE` | Verifying camera |
| `timestamp` | `TIMESTAMPTZ` | `NOT NULL`, Default `NOW()` | Moment attendance recorded |
| `status` | `ENUM` | `NOT NULL` | `'PRESENT'`, `'LATE'`, `'ABSENT'` |
| `recognition_confidence`| `FLOAT` | `NOT NULL` | Cosine similarity score [0.0 - 1.0] |
| `verification_method`| `ENUM` | `NOT NULL` | `'FACE_RECOGNITION'`, `'MANUAL_OVERRIDE'` |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL`, Default `NOW()` | Creation timestamp |

### 2.9 Table: `audit_logs`
Immutable administrative trail for privacy compliance and system security auditing.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PRIMARY KEY`, Default `gen_random_uuid()` | Unique audit log ID |
| `user_id` | `UUID` | `FOREIGN KEY (users.id) ON DELETE SET NULL`, `NULLABLE` | Actor performing action |
| `action` | `VARCHAR(100)` | `NOT NULL`, Indexed | E.g., `DELETE_BIOMETRIC_DATA`, `MANUAL_ATTENDANCE_OVERRIDE` |
| `resource_type` | `VARCHAR(100)` | `NOT NULL` | Target table/entity name |
| `resource_id` | `VARCHAR(255)` | `NULLABLE` | ID of affected entity |
| `details` | `JSONB` | `NULLABLE` | Structured parameters/changes |
| `ip_address` | `VARCHAR(45)` | `NULLABLE` | Client IP address |
| `timestamp` | `TIMESTAMPTZ` | `NOT NULL`, Default `NOW()`, Indexed | Action execution timestamp |

---

## 3. Database Constraints & Indexes

### Unique Constraints
1. **Duplicate Attendance Prevention**:
   ```sql
   ALTER TABLE attendance ADD CONSTRAINT uq_student_session UNIQUE (student_id, session_id);
   ```
2. **Student Roll Number**:
   ```sql
   ALTER TABLE students ADD CONSTRAINT uq_student_roll UNIQUE (student_roll_number);
   ```
3. **Enrollment Pose Single Sample**:
   ```sql
   ALTER TABLE face_enrollments ADD CONSTRAINT uq_student_pose UNIQUE (student_id, sample_pose);
   ```

### Query Optimization Indexes
```sql
CREATE INDEX idx_attendance_session_student ON attendance (session_id, student_id);
CREATE INDEX idx_attendance_timestamp ON attendance (timestamp DESC);
CREATE INDEX idx_class_sessions_date ON class_sessions (session_date, status);
CREATE INDEX idx_students_roll ON students (student_roll_number);
CREATE INDEX idx_audit_logs_action_time ON audit_logs (action, timestamp DESC);
CREATE INDEX idx_cameras_classroom ON cameras (classroom_id) WHERE is_active = true;
```

---

## 4. Migration Strategy

- Migration orchestration will be handled via **Alembic**.
- Initial migration script (`001_initial_schema.py`) creates all custom ENUM types, tables, foreign keys, unique constraints, and indexes.
- Rollback migrations ensure clean downgrades for test environments.

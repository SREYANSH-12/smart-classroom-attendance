"""Initial database schema migration

Revision ID: 001_initial_schema
Revises: None
Create Date: 2026-08-10 20:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "001_initial_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Create Users Table
    op.create_table(
        "users",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("full_name", sa.String(length=150), nullable=False),
        sa.Column(
            "role",
            sa.Enum("SUPER_ADMIN", "ADMIN", "TEACHER", name="user_role_enum"),
            nullable=False,
        ),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
    )
    op.create_index("idx_users_email", "users", ["email"])

    # 2. Create Students Table
    op.create_table(
        "students",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("student_roll_number", sa.String(length=50), nullable=False),
        sa.Column("first_name", sa.String(length=100), nullable=False),
        sa.Column("last_name", sa.String(length=100), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("department", sa.String(length=100), nullable=False),
        sa.Column("batch_year", sa.String(length=20), nullable=False),
        sa.Column("biometric_consent_given", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("consent_timestamp", sa.DateTime(timezone=True), nullable=True),
        sa.Column("consent_policy_version", sa.String(length=20), nullable=True),
        sa.Column("is_enrolled", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("representative_vector", sa.LargeBinary(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("student_roll_number"),
        sa.UniqueConstraint("email"),
    )
    op.create_index("idx_students_roll", "students", ["student_roll_number"])

    # 3. Create FaceEnrollments Table
    op.create_table(
        "face_enrollments",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("student_id", sa.UUID(), nullable=False),
        sa.Column(
            "sample_pose",
            sa.Enum("FRONTAL", "LEFT", "RIGHT", "UP", "DOWN", name="sample_pose_enum"),
            nullable=False,
        ),
        sa.Column("quality_score", sa.Float(), nullable=False),
        sa.Column("blur_score", sa.Float(), nullable=False),
        sa.Column("illumination_score", sa.Float(), nullable=False),
        sa.Column("pose_pitch", sa.Float(), nullable=False),
        sa.Column("pose_yaw", sa.Float(), nullable=False),
        sa.Column("pose_roll", sa.Float(), nullable=False),
        sa.Column("embedding_vector", sa.LargeBinary(), nullable=False),
        sa.Column("captured_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["student_id"], ["students.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("student_id", "sample_pose", name="uq_student_pose"),
    )

    # 4. Create Classrooms Table
    op.create_table(
        "classrooms",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column(
            "classroom_type",
            sa.Enum("THEORY", "LABORATORY", name="classroom_type_enum"),
            nullable=False,
        ),
        sa.Column("length_meters", sa.Float(), nullable=False),
        sa.Column("width_meters", sa.Float(), nullable=False),
        sa.Column("height_meters", sa.Float(), nullable=False),
        sa.Column("number_of_rows", sa.Integer(), nullable=False),
        sa.Column("total_seats", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )

    # 5. Create Cameras Table
    op.create_table(
        "cameras",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("classroom_id", sa.UUID(), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("rtsp_url", sa.String(length=500), nullable=False),
        sa.Column("position_x", sa.Float(), nullable=False),
        sa.Column("position_y", sa.Float(), nullable=False),
        sa.Column("position_z", sa.Float(), nullable=False),
        sa.Column("orientation_pitch", sa.Float(), nullable=False),
        sa.Column("orientation_yaw", sa.Float(), nullable=False),
        sa.Column("fov_degrees", sa.Float(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["classroom_id"], ["classrooms.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("idx_cameras_classroom", "cameras", ["classroom_id"])

    # 6. Create Subjects Table
    op.create_table(
        "subjects",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("code", sa.String(length=20), nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("department", sa.String(length=100), nullable=False),
        sa.Column("credits", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )

    # 7. Create ClassSessions Table
    op.create_table(
        "class_sessions",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("subject_id", sa.UUID(), nullable=False),
        sa.Column("classroom_id", sa.UUID(), nullable=False),
        sa.Column("teacher_id", sa.UUID(), nullable=False),
        sa.Column("session_date", sa.Date(), nullable=False),
        sa.Column("start_time", sa.Time(), nullable=False),
        sa.Column("end_time", sa.Time(), nullable=False),
        sa.Column(
            "status",
            sa.Enum("SCHEDULED", "IN_PROGRESS", "COMPLETED", "CANCELLED", name="session_status_enum"),
            nullable=False,
            server_default="SCHEDULED",
        ),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["subject_id"], ["subjects.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["classroom_id"], ["classrooms.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["teacher_id"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("idx_class_sessions_date", "class_sessions", ["session_date", "status"])

    # 8. Create Attendance Table
    op.create_table(
        "attendance",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("student_id", sa.UUID(), nullable=False),
        sa.Column("session_id", sa.UUID(), nullable=False),
        sa.Column("subject_id", sa.UUID(), nullable=False),
        sa.Column("classroom_id", sa.UUID(), nullable=False),
        sa.Column("camera_id", sa.UUID(), nullable=True),
        sa.Column("timestamp", sa.DateTime(timezone=True), nullable=False),
        sa.Column(
            "status",
            sa.Enum("PRESENT", "LATE", "ABSENT", name="attendance_status_enum"),
            nullable=False,
        ),
        sa.Column("recognition_confidence", sa.Float(), nullable=False),
        sa.Column(
            "verification_method",
            sa.Enum("FACE_RECOGNITION", "MANUAL_OVERRIDE", name="verification_method_enum"),
            nullable=False,
        ),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["student_id"], ["students.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["session_id"], ["class_sessions.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["subject_id"], ["subjects.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["classroom_id"], ["classrooms.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["camera_id"], ["cameras.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("student_id", "session_id", name="uq_student_session"),
    )
    op.create_index("idx_attendance_session_student", "attendance", ["session_id", "student_id"])
    op.create_index("idx_attendance_timestamp", "attendance", ["timestamp"])

    # 9. Create AuditLogs Table
    op.create_table(
        "audit_logs",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=True),
        sa.Column("action", sa.String(length=100), nullable=False),
        sa.Column("resource_type", sa.String(length=100), nullable=False),
        sa.Column("resource_id", sa.String(length=255), nullable=True),
        sa.Column("details", sa.JSON(), nullable=True),
        sa.Column("ip_address", sa.String(length=45), nullable=True),
        sa.Column("timestamp", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("idx_audit_logs_action_time", "audit_logs", ["action", "timestamp"])


def downgrade() -> None:
    op.drop_index("idx_audit_logs_action_time", table_name="audit_logs")
    op.drop_table("audit_logs")

    op.drop_index("idx_attendance_timestamp", table_name="attendance")
    op.drop_index("idx_attendance_session_student", table_name="attendance")
    op.drop_table("attendance")

    op.drop_index("idx_class_sessions_date", table_name="class_sessions")
    op.drop_table("class_sessions")

    op.drop_table("subjects")

    op.drop_index("idx_cameras_classroom", table_name="cameras")
    op.drop_table("cameras")

    op.drop_table("classrooms")
    op.drop_table("face_enrollments")

    op.drop_index("idx_students_roll", table_name="students")
    op.drop_table("students")

    op.drop_index("idx_users_email", table_name="users")
    op.drop_table("users")

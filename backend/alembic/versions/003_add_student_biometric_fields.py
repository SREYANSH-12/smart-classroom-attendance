"""Add enrollment_status and consent audit fields to students table

Revision ID: 003_add_student_biometric_fields
Revises: 002_add_refresh_tokens
Create Date: 2026-08-10 20:21:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "003_add_student_biometric_fields"
down_revision: Union[str, None] = "002_add_refresh_tokens"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create enum type for EnrollmentStatus
    enrollment_status_enum = sa.Enum(
        "NOT_ENROLLED",
        "ENROLLMENT_IN_PROGRESS",
        "ENROLLED",
        "REQUIRES_REENROLLMENT",
        "BIOMETRIC_REVOKED",
        name="enrollment_status_enum",
    )
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        enrollment_status_enum.create(bind, checkfirst=True)

    with op.batch_alter_table("students") as batch_op:
        batch_op.add_column(sa.Column("is_active", sa.Boolean(), nullable=False, server_default="true"))
        batch_op.add_column(sa.Column("consent_recorded_by_id", sa.UUID(), nullable=True))
        batch_op.add_column(sa.Column("consent_revocation_timestamp", sa.DateTime(timezone=True), nullable=True))
        batch_op.add_column(
            sa.Column(
                "enrollment_status",
                enrollment_status_enum,
                nullable=False,
                server_default="NOT_ENROLLED",
            )
        )
        batch_op.create_foreign_key(
            "fk_students_consent_recorded_by",
            "users",
            ["consent_recorded_by_id"],
            ["id"],
            ondelete="SET NULL",
        )


def downgrade() -> None:
    with op.batch_alter_table("students") as batch_op:
        batch_op.drop_constraint("fk_students_consent_recorded_by", type_="foreignkey")
        batch_op.drop_column("enrollment_status")
        batch_op.drop_column("consent_revocation_timestamp")
        batch_op.drop_column("consent_recorded_by_id")
        batch_op.drop_column("is_active")

    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        enrollment_status_enum = sa.Enum(name="enrollment_status_enum")
        enrollment_status_enum.drop(bind, checkfirst=True)

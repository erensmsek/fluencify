"""assignments: ödevler (P08-T03, akış A4)

Revision ID: 0010_a4_assignments
Revises: 0010_a4_classes
Create Date: 2026-12-13 11:00:00

Not (P23 §4): akış A4'ün ikinci migrasyonu; 0010_a4_classes'a bağlı. Zinciri eren sıraya koyar.
Denemeler ödeve `attempts.assignment_id` ile bağlanır (alan 0002'den beri var).
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0010_a4_assignments"
down_revision: str | None = "0010_a4_classes"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "assignments",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "class_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("classes.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("title", sa.String(150), nullable=False),
        sa.Column("task_id", sa.String(64), sa.ForeignKey("tasks.id"), nullable=True),
        sa.Column("exam_set_id", sa.String(64), sa.ForeignKey("exam_sets.id"), nullable=True),
        sa.Column("mode", sa.String(16), nullable=False, server_default="practice"),
        sa.Column(
            "starts_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column("due_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.CheckConstraint(
            "(task_id IS NULL) <> (exam_set_id IS NULL)", name="ck_assignments_one_target"
        ),
    )
    op.create_index("ix_assignments_class_id", "assignments", ["class_id"])
    op.create_index("ix_attempts_assignment_id", "attempts", ["assignment_id"])


def downgrade() -> None:
    op.drop_index("ix_attempts_assignment_id", table_name="attempts")
    op.drop_table("assignments")

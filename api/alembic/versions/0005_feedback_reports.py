"""feedback_reports tablosu ("Feedback melden", P04-T07)

Revision ID: 0005_feedback_reports
Revises: 0004_submissions
Create Date: 2026-12-10 10:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0005_feedback_reports"
down_revision: str | None = "0004_submissions"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "feedback_reports",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("submission_id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("reason", sa.String(length=32), nullable=False),
        sa.Column("comment", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["submission_id"], ["submissions.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_feedback_reports_submission_id"), "feedback_reports", ["submission_id"]
    )
    op.create_index(op.f("ix_feedback_reports_user_id"), "feedback_reports", ["user_id"])


def downgrade() -> None:
    op.drop_index(op.f("ix_feedback_reports_user_id"), table_name="feedback_reports")
    op.drop_index(op.f("ix_feedback_reports_submission_id"), table_name="feedback_reports")
    op.drop_table("feedback_reports")

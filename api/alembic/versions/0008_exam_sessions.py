"""exam_sessions tablosu (sınav oturumu, P06-T01)

Revision ID: 0008_exam_sessions
Revises: 0007_speech_metrics
Create Date: 2026-12-12 18:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0008_exam_sessions"
down_revision: str | None = "0007_speech_metrics"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "exam_sessions",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("exam_set_id", sa.String(length=64), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column("task_ids", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("current_index", sa.Integer(), nullable=False),
        sa.Column("current_attempt_id", sa.UUID(), nullable=True),
        sa.Column("current_deadline", sa.DateTime(timezone=True), nullable=True),
        sa.Column("draft", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("speed", sa.Integer(), nullable=False),
        sa.Column(
            "started_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("raw_score", sa.Integer(), nullable=True),
        sa.Column("max_score", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["exam_set_id"], ["exam_sets.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_exam_sessions_user_id", "exam_sessions", ["user_id"])
    op.create_index("ix_exam_sessions_exam_set_id", "exam_sessions", ["exam_set_id"])
    op.create_index("ix_attempts_exam_session_id", "attempts", ["exam_session_id"])


def downgrade() -> None:
    op.drop_index("ix_attempts_exam_session_id", table_name="attempts")
    op.drop_index("ix_exam_sessions_exam_set_id", table_name="exam_sessions")
    op.drop_index("ix_exam_sessions_user_id", table_name="exam_sessions")
    op.drop_table("exam_sessions")

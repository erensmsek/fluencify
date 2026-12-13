"""quizzes + quiz_runs: canlı quiz vitrini (P12-T01/T02, akış A4)

Revision ID: 0010_a4_quiz
Revises: 0010_a4_assignments
Create Date: 2026-12-13 11:40:00

Not (P23 §4): akış A4'ün üçüncü migrasyonu. Zinciri eren sıraya koyar.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0010_a4_quiz"
down_revision: str | None = "0010_a4_assignments"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "quizzes",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "teacher_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("title", sa.String(150), nullable=False),
        sa.Column("question_seconds", sa.Integer(), nullable=False, server_default="20"),
        sa.Column("questions", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
    )
    op.create_index("ix_quizzes_teacher_id", "quizzes", ["teacher_id"])
    op.create_table(
        "quiz_runs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "quiz_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("quizzes.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column(
            "finished_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column("leaderboard", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("question_stats", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
    )
    op.create_index("ix_quiz_runs_quiz_id", "quiz_runs", ["quiz_id"])


def downgrade() -> None:
    op.drop_table("quiz_runs")
    op.drop_table("quizzes")

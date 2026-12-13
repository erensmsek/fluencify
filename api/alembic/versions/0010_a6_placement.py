"""P18 seviye testi: placement_attempts, placement_answers, users.level (P18-T03)

Revision ID: 0010_a6_placement
Revises: 0010_a4_quiz
Create Date: 2026-12-13 18:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0010_a6_placement"
# Geçici: main'deki son migrasyon (A4). Ali'nin 0010_a7_exam_format'ı main'e girince
# down_revision "0010_a7_exam_format" yapılacak (eren'in talimatı).
down_revision: str | None = "0010_a4_quiz"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("users", sa.Column("level", sa.String(length=2), nullable=True))
    # placement | manual
    op.add_column("users", sa.Column("level_source", sa.String(length=16), nullable=True))

    op.create_table(
        "placement_attempts",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("bank_id", sa.String(length=64), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column("blocks", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("result_level", sa.String(length=2), nullable=True),
        sa.Column("ceiling_reached", sa.Boolean(), nullable=False),
        sa.Column(
            "started_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_placement_attempts_user_id", "placement_attempts", ["user_id"])

    op.create_table(
        "placement_answers",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "attempt_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("placement_attempts.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("item_id", sa.String(length=64), nullable=False),
        sa.Column("level", sa.String(length=2), nullable=False),
        sa.Column("option_id", sa.String(length=16), nullable=False),
        sa.Column("correct", sa.Boolean(), nullable=False),
        sa.Column(
            "answered_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.UniqueConstraint("attempt_id", "item_id", name="uq_placement_answer_item"),
    )
    op.create_index("ix_placement_answers_attempt_id", "placement_answers", ["attempt_id"])


def downgrade() -> None:
    op.drop_index("ix_placement_answers_attempt_id", table_name="placement_answers")
    op.drop_table("placement_answers")
    op.drop_index("ix_placement_attempts_user_id", table_name="placement_attempts")
    op.drop_table("placement_attempts")
    op.drop_column("users", "level_source")
    op.drop_column("users", "level")

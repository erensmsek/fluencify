"""speech_metrics tablosu (akıcılık metrikleri, P05-T04)

Revision ID: 0007_speech_metrics
Revises: 0006_attempt_audio_played_at
Create Date: 2026-12-12 12:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0007_speech_metrics"
down_revision: str | None = "0006_attempt_audio_played_at"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "speech_metrics",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("submission_id", sa.UUID(), nullable=False),
        sa.Column("speaking_seconds", sa.Float(), nullable=False),
        sa.Column("word_count", sa.Integer(), nullable=False),
        sa.Column("words_per_minute", sa.Float(), nullable=False),
        sa.Column("pause_count", sa.Integer(), nullable=False),
        sa.Column("long_pause_count", sa.Integer(), nullable=False),
        sa.Column("filler_count", sa.Integer(), nullable=False),
        sa.Column("speaking_time_ratio", sa.Float(), nullable=False),
        sa.Column("mean_word_confidence", sa.Float(), nullable=True),
        sa.Column("fluency_band", sa.String(length=16), nullable=False),
        sa.Column("details", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["submission_id"], ["submissions.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("submission_id"),
    )


def downgrade() -> None:
    op.drop_table("speech_metrics")

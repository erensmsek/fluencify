"""attempts.audio_played_at (sınav modunda tek dinleme, P03-T03)

Revision ID: 0006_attempt_audio_played_at
Revises: 0005_feedback_reports
Create Date: 2026-12-10 23:30:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0006_attempt_audio_played_at"
down_revision: str | None = "0005_feedback_reports"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "attempts",
        sa.Column("audio_played_at", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("attempts", "audio_played_at")

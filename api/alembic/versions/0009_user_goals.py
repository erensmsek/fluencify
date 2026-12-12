"""users: bölüm bazında hedef TDN ve öz değerlendirme seviyesi (P06-T07)

Revision ID: 0009_user_goals
Revises: 0008_exam_sessions
Create Date: 2026-12-12 20:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0009_user_goals"
down_revision: str | None = "0008_exam_sessions"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column("target_tdn_by_skill", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
    )
    op.add_column("users", sa.Column("self_level", sa.String(length=2), nullable=True))


def downgrade() -> None:
    op.drop_column("users", "self_level")
    op.drop_column("users", "target_tdn_by_skill")

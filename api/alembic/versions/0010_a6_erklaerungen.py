"""P22 konu anlatımları: erklaerung_views (P22-T03)

Revision ID: 0010_a6_erklaerungen
Revises: 0010_a6_placement
Create Date: 2026-12-13 21:00:00

Not: Aynı akışın (A6) ikinci migrasyonu; zincir 0010_a6_placement'tan devam eder.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0010_a6_erklaerungen"
down_revision: str | None = "0010_a6_placement"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "erklaerung_views",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("erklaerung_id", sa.String(length=64), nullable=False),
        sa.Column("view_count", sa.Integer(), nullable=False),
        sa.Column(
            "first_viewed_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "last_viewed_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column("check_correct", sa.Integer(), nullable=True),
        sa.Column("check_total", sa.Integer(), nullable=True),
        sa.Column("checked_at", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint("user_id", "erklaerung_id", name="uq_erklaerung_view_user"),
    )
    op.create_index("ix_erklaerung_views_user_id", "erklaerung_views", ["user_id"])


def downgrade() -> None:
    op.drop_index("ix_erklaerung_views_user_id", table_name="erklaerung_views")
    op.drop_table("erklaerung_views")

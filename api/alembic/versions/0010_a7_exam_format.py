"""users.exam_format: hazırlanılan TestDaF sürümü (P16-T02)

Revision ID: 0010_a7_exam_format
Revises: 0010_a5_cards
Create Date: 2026-12-13 22:00:00

Not: P23 §4'e göre 0010 migrasyonları 0009_user_goals'a bağlanır; 0010_a5_cards main'e
zaten girdiği için tek "head" kalsın diye ona bağlandı. Birleştirirken eren sırayı düzeltebilir.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0010_a7_exam_format"
down_revision: str | None = "0010_a5_cards"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column("exam_format", sa.String(length=10), nullable=False, server_default="digital"),
    )
    op.create_check_constraint(
        "ck_users_exam_format", "users", "exam_format IN ('digital', 'papier')"
    )


def downgrade() -> None:
    op.drop_constraint("ck_users_exam_format", "users", type_="check")
    op.drop_column("users", "exam_format")

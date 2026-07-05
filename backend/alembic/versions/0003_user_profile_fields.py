# Source of truth: _workspace/contracts/db-schema.sql (users — 0003 주석)
"""users 프로필 확장 (F-ACCOUNT-002) — school·phone·email_notifications·marketing_opt_in

Revision ID: 0003
Revises: 0002
Create Date: 2026-07-04
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0003"
down_revision: str | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("users", sa.Column("school", sa.String(120), nullable=True))
    op.add_column("users", sa.Column("phone", sa.String(20), nullable=True))
    op.add_column(
        "users",
        sa.Column(
            "email_notifications", sa.Boolean(), nullable=False, server_default=sa.text("true")
        ),
    )
    op.add_column(
        "users",
        sa.Column(
            "marketing_opt_in", sa.Boolean(), nullable=False, server_default=sa.text("false")
        ),
    )


def downgrade() -> None:
    op.drop_column("users", "marketing_opt_in")
    op.drop_column("users", "email_notifications")
    op.drop_column("users", "phone")
    op.drop_column("users", "school")

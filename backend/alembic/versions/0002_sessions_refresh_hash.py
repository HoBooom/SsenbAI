# Source of truth: _workspace/contracts/db-schema.sql (sessions — 0002 주석)
"""sessions.refresh_token_hash — refresh 해시를 세션 단위로 저장 (다중 기기·OAuth 지원)

Revision ID: 0002
Revises: 0001
Create Date: 2026-07-02
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "sessions",
        sa.Column("refresh_token_hash", sa.String(255), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("sessions", "refresh_token_hash")

"""lessons에 커리큘럼 표시용 선택 필드 3종 (F-CURR-001 — math 트랙 태그 필터)

Revision ID: 0004
Revises: 0003
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision: str = "0004"
down_revision: Union[str, None] = "0003"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("lessons", sa.Column("curriculum_tags", JSONB, nullable=True))
    op.add_column("lessons", sa.Column("key_concepts", JSONB, nullable=True))
    op.add_column("lessons", sa.Column("ai_links", JSONB, nullable=True))


def downgrade() -> None:
    op.drop_column("lessons", "ai_links")
    op.drop_column("lessons", "key_concepts")
    op.drop_column("lessons", "curriculum_tags")

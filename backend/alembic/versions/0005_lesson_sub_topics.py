"""lessons.sub_topics — 커리큘럼 세부 목차([{title, summary}], math 트랙 우선)

Revision ID: 0005
Revises: 0004
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision: str = "0005"
down_revision: Union[str, None] = "0004"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("lessons", sa.Column("sub_topics", JSONB, nullable=True))


def downgrade() -> None:
    op.drop_column("lessons", "sub_topics")

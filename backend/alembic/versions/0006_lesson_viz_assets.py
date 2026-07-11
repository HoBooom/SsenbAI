"""lessons.viz_assets — 시각화 HTML 에셋({viz_id: html}, self-contained, content-schema §6)

Revision ID: 0006
Revises: 0005
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision: str = "0006"
down_revision: Union[str, None] = "0005"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("lessons", sa.Column("viz_assets", JSONB, nullable=True))


def downgrade() -> None:
    op.drop_column("lessons", "viz_assets")

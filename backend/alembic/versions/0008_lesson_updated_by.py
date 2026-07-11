"""lessons.updated_by — 인라인 편집 편집자 귀속(F-CONTENT-001, api-spec §7 / db-schema 0008)

updated_at(낙관적 잠금 토큰)은 0001에서 이미 존재하므로 컬럼 추가 없음.

Revision ID: 0008
Revises: 0007
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0008"
down_revision: Union[str, None] = "0007"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "lessons",
        sa.Column("updated_by", postgresql.UUID(as_uuid=True), nullable=True),
    )
    op.create_foreign_key(
        "fk_lessons_updated_by_users",
        "lessons",
        "users",
        ["updated_by"],
        ["id"],
    )


def downgrade() -> None:
    op.drop_constraint("fk_lessons_updated_by_users", "lessons", type_="foreignkey")
    op.drop_column("lessons", "updated_by")

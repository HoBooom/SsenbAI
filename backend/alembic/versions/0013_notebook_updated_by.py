"""notebooks.updated_by — 노트북 인라인 편집 편집자 귀속(F-CONTENT-001 슬라이스4 §4.4)

notebooks.updated_at은 TimestampMixin(0001)으로 이미 존재하므로 컬럼 추가 없음.
그 컬럼이 개념(lessons.updated_at)과 **분리된** 노트북 전용 낙관적 잠금 토큰이다(계약 D-A).

lessons.updated_by(0008)와 동형.

Revision ID: 0013
Revises: 0012
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0013"
down_revision: Union[str, None] = "0012"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "notebooks",
        sa.Column("updated_by", postgresql.UUID(as_uuid=True), nullable=True),
    )
    op.create_foreign_key(
        "fk_notebooks_updated_by_users",
        "notebooks",
        "users",
        ["updated_by"],
        ["id"],
    )


def downgrade() -> None:
    op.drop_constraint("fk_notebooks_updated_by_users", "notebooks", type_="foreignkey")
    op.drop_column("notebooks", "updated_by")

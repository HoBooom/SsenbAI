"""cell_variants.outputs — typed 셀 출력(additive)

계약: _workspace/contracts/notebook-cell-outputs.md §7.2-1 (D1·D8)

`static_output`(Text, 필수)은 **불변**이며 typed output은 형제 컬럼 `outputs JSONB NULL`로
추가한다. 기본값 없음·백필 없음 — 기존 1037 변형은 NULL로 남고 `variant_to_dict`가
값 있을 때만 키를 방출하므로 시드 왕복 deep-diff==0이 그대로 성립한다.

다운그레이드는 컬럼 드롭(저작 데이터 유실이므로 typed 저작분이 생긴 뒤에는 파괴적).

Revision ID: 0016
Revises: 0015
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0016"
down_revision: Union[str, None] = "0015"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "cell_variants",
        sa.Column("outputs", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("cell_variants", "outputs")

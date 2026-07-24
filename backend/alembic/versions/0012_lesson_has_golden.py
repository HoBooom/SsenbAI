"""lessons.has_golden — manifest의 golden 선언을 실제 골든 자산 존재로 판정

기존에는 `_lesson_manifest`가 "노트북이 있으면 golden 선언"이었으나, MVP는 골든을
사용하지 않으므로(content-schema — 골든 생성은 [향후 고도화 — AI 컴파일러], static_output으로 대체)
노트북만 있고 `golden/`이 없는 레슨에서 왕복 검증이 깨졌다.

시드가 콘텐츠 디렉터리의 `golden/` 실재를 이 컬럼에 기록하고, 직렬화는 이 컬럼만 본다.
(`golden_outputs` 테이블은 P-Gate 자산이라 MVP에서 한 행도 적재되지 않으므로 신호로 쓸 수 없다.)

Revision ID: 0012
Revises: 0011
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0012"
down_revision: Union[str, None] = "0011"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "lessons",
        sa.Column("has_golden", sa.Boolean(), nullable=False, server_default=sa.text("false")),
    )
    # 기존 행 백필 — 이관 시점에 골든을 가진 레슨은 노트북 보유 레슨 중 실제 golden/이 있는
    # 레퍼런스 레슨(cv.image-classifier-cnn)뿐이다. 시드 재실행이 디렉터리 실재로 덮어쓴다.
    op.execute("UPDATE lessons SET has_golden = true WHERE lesson_id = 'cv.image-classifier-cnn'")


def downgrade() -> None:
    op.drop_column("lessons", "has_golden")

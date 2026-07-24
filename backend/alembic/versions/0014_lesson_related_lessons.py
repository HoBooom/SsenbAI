"""lessons.related_lessons — "관련 개념 같이보기" 관계 데이터

lesson.json metadata의 선택 필드 `related_lessons`([{lesson_id, note?}], content-schema §2)를
그대로 담는다. prerequisites(권장 선행)와 별개 축 — 타 교과목 챕터가 이 챕터의 배경 개념을
설명할 때 그 챕터를 가리키며, 학습 페이지가 해당 개념 문서를 탭으로 띄운다.

NULL = 픽스처에 키 없음(왕복 시 키 생략). 백필 불요 — 시드가 픽스처에서 채운다.

Revision ID: 0014
Revises: 0013
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision: str = "0014"
down_revision: Union[str, None] = "0013"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("lessons", sa.Column("related_lessons", JSONB(), nullable=True))


def downgrade() -> None:
    op.drop_column("lessons", "related_lessons")

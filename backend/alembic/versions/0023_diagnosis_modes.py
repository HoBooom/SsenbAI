"""diagnosis subject pools, session scope and repeat sessions

Revision ID: 0023
Revises: 0022

F-DIAG-002 — 진단 재설계(계약: api-spec §8.7).
진단이 "고정 8문항 1회"에서 "과목 풀에서 모드별 랜덤 출제, 반복 응시"로 바뀐다.
그러려면 문항은 어느 과목 소속인지 알아야 하고(subject), 세션은 어떤 모드로
출제됐는지 기억해야 한다(scope·item_count) — 이력 목록이 그 값으로 렌더된다.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0023"
down_revision: str | None = "0022"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # 문항의 과목 — 시드가 binds_lesson/concept_tags 접두사에서 산출해 채운다.
    # 출제 쿼리가 매번 문자열을 파싱하지 않도록 컬럼으로 승격한다(§8.7.1).
    op.add_column(
        "diagnostic_items", sa.Column("subject", sa.String(length=20), nullable=True)
    )
    op.create_index(
        "ix_diagnostic_items_subject_pool",
        "diagnostic_items",
        ["subject", "status", "answer_format"],
    )
    op.execute(
        """
        UPDATE diagnostic_items
        SET subject = split_part(
            COALESCE(binds_lesson, concept_tags->>0, ''), '.', 1
        )
        WHERE subject IS NULL
        """
    )

    # 세션이 어떤 모드로 출제됐는지 — 결과 헤더·이력 목록의 표기 근거.
    # 기존 행은 전부 구 고정 뱅크이므로 full로 채우고 실제 출제 수를 센다.
    op.add_column(
        "diagnostic_sessions",
        sa.Column("scope", sa.String(length=20), nullable=False, server_default="full"),
    )
    op.add_column(
        "diagnostic_sessions", sa.Column("item_count", sa.Integer(), nullable=True)
    )
    op.execute(
        "UPDATE diagnostic_sessions SET item_count = jsonb_array_length(item_ids) "
        "WHERE item_count IS NULL"
    )
    # 이력 목록은 "내 완료 세션을 최신순"으로만 읽는다.
    op.create_index(
        "ix_diagnostic_sessions_user_completed",
        "diagnostic_sessions",
        ["user_id", "completed_at"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_diagnostic_sessions_user_completed", table_name="diagnostic_sessions"
    )
    op.drop_column("diagnostic_sessions", "item_count")
    op.drop_column("diagnostic_sessions", "scope")
    op.drop_index("ix_diagnostic_items_subject_pool", table_name="diagnostic_items")
    op.drop_column("diagnostic_items", "subject")

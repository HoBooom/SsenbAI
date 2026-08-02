"""news.v2 — 수동 주간 Tech News 공개 계약 전환

Revision ID: 0017
Revises: 0016

기존 news.v1 행은 새 계약으로 무손실 변환할 수 없어 삭제한다. 실행 전 root가
`/tmp/ssenbai-news-v1-before-0017.sql`에 기존 테이블을 백업한다.
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0017"
down_revision: Union[str, None] = "0016"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_constraint("ck_news_items_category", "news_items", type_="check")

    op.add_column("news_items", sa.Column("week_start", sa.Date(), nullable=True))
    op.add_column("news_items", sa.Column("rank", sa.SmallInteger(), nullable=True))
    op.add_column(
        "news_items", sa.Column("tags", postgresql.ARRAY(sa.Text()), nullable=True)
    )
    op.add_column(
        "news_items", sa.Column("tldr", postgresql.ARRAY(sa.Text()), nullable=True)
    )
    op.add_column("news_items", sa.Column("source_name", sa.Text(), nullable=True))
    op.add_column("news_items", sa.Column("original_url", sa.Text(), nullable=True))
    op.add_column(
        "news_items", sa.Column("source_published_at", sa.Date(), nullable=True)
    )

    # 구형 요약은 공식 근거 URL·세 문장 TLDR가 없어 v2로 승격할 수 없다.
    op.execute("DELETE FROM news_items")

    for column in (
        "week_start",
        "rank",
        "tags",
        "tldr",
        "source_name",
        "original_url",
        "source_published_at",
    ):
        op.alter_column("news_items", column, nullable=False)

    for column in ("category", "level", "summary", "source", "date", "related_lesson"):
        op.drop_column("news_items", column)

    op.alter_column(
        "news_items",
        "news_key",
        existing_type=sa.String(length=80),
        type_=sa.String(length=160),
        existing_nullable=False,
    )

    op.create_check_constraint(
        "ck_news_items_week_start_monday",
        "news_items",
        "extract(isodow FROM week_start) = 1",
    )
    op.create_check_constraint(
        "ck_news_items_rank", "news_items", "rank BETWEEN 1 AND 10"
    )
    op.create_check_constraint(
        "ck_news_items_tags_cardinality",
        "news_items",
        "cardinality(tags) BETWEEN 1 AND 4",
    )
    op.create_check_constraint(
        "ck_news_items_title_nonempty", "news_items", "btrim(title) <> ''"
    )
    op.create_check_constraint(
        "ck_news_items_tldr_cardinality",
        "news_items",
        "cardinality(tldr) BETWEEN 3 AND 5",
    )
    op.create_check_constraint(
        "ck_news_items_source_name_nonempty",
        "news_items",
        "btrim(source_name) <> ''",
    )
    op.create_check_constraint(
        "ck_news_items_original_url_https",
        "news_items",
        "original_url ~ '^https://'",
    )
    op.create_check_constraint(
        "ck_news_items_source_date_in_week",
        "news_items",
        "source_published_at BETWEEN week_start AND (week_start + 6)",
    )
    op.create_unique_constraint(
        "uq_news_items_original_url", "news_items", ["original_url"]
    )
    op.create_unique_constraint(
        "uq_news_items_week_rank", "news_items", ["week_start", "rank"]
    )
    op.create_index(
        "ix_news_items_week_rank",
        "news_items",
        [sa.text("week_start DESC"), sa.text("rank ASC")],
    )


def downgrade() -> None:
    op.drop_index("ix_news_items_week_rank", table_name="news_items")
    op.drop_constraint("uq_news_items_week_rank", "news_items", type_="unique")
    op.drop_constraint("uq_news_items_original_url", "news_items", type_="unique")
    for constraint in (
        "ck_news_items_source_date_in_week",
        "ck_news_items_original_url_https",
        "ck_news_items_source_name_nonempty",
        "ck_news_items_tldr_cardinality",
        "ck_news_items_title_nonempty",
        "ck_news_items_tags_cardinality",
        "ck_news_items_rank",
        "ck_news_items_week_start_monday",
    ):
        op.drop_constraint(constraint, "news_items", type_="check")

    op.add_column("news_items", sa.Column("category", sa.String(20), nullable=True))
    op.add_column("news_items", sa.Column("level", sa.String(20), nullable=True))
    op.add_column("news_items", sa.Column("summary", sa.Text(), nullable=True))
    op.add_column("news_items", sa.Column("source", sa.String(200), nullable=True))
    op.add_column("news_items", sa.Column("date", sa.Date(), nullable=True))
    op.add_column(
        "news_items", sa.Column("related_lesson", sa.String(120), nullable=True)
    )

    # v2 행도 구형 category/summary 계약으로 역변환할 수 없다.
    op.execute("DELETE FROM news_items")
    op.execute(
        "UPDATE news_items SET category='research', level='', summary='', source='', "
        "date=CURRENT_DATE"
    )
    for column in ("category", "level", "summary", "source", "date"):
        op.alter_column("news_items", column, nullable=False)

    for column in (
        "source_published_at",
        "original_url",
        "source_name",
        "tldr",
        "tags",
        "rank",
        "week_start",
    ):
        op.drop_column("news_items", column)

    op.alter_column(
        "news_items",
        "news_key",
        existing_type=sa.String(length=160),
        type_=sa.String(length=80),
        existing_nullable=False,
    )
    op.create_check_constraint(
        "ck_news_items_category",
        "news_items",
        "category IN ('research','industry','policy','oss')",
    )

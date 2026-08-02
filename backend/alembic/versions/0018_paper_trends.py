"""paper trends canonical metadata and editorial ranking snapshots

Revision ID: 0018
Revises: 0017
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0018"
down_revision: str | None = "0017"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _pk() -> sa.Column:
    return sa.Column(
        "id",
        postgresql.UUID(as_uuid=True),
        primary_key=True,
        server_default=sa.text("gen_random_uuid()"),
        nullable=False,
    )


def _created_at() -> sa.Column:
    return sa.Column(
        "created_at",
        sa.TIMESTAMP(timezone=True),
        server_default=sa.text("now()"),
        nullable=False,
    )


def _updated_at() -> sa.Column:
    return sa.Column(
        "updated_at",
        sa.TIMESTAMP(timezone=True),
        server_default=sa.text("now()"),
        nullable=False,
    )


def upgrade() -> None:
    # 0001의 RAG용 최소 papers 테이블을 canonical metadata 계약으로 확장한다.
    op.alter_column(
        "papers",
        "url",
        new_column_name="canonical_url",
        existing_type=sa.String(length=500),
        type_=sa.String(length=1000),
        existing_nullable=True,
    )
    op.add_column("papers", sa.Column("paper_key", sa.String(length=180), nullable=True))
    op.add_column(
        "papers",
        sa.Column(
            "source_provider",
            sa.String(length=24),
            nullable=True,
            server_default=sa.text("'other'"),
        ),
    )
    op.add_column("papers", sa.Column("external_id", sa.String(length=255), nullable=True))
    op.add_column("papers", sa.Column("doi", sa.String(length=255), nullable=True))
    op.add_column(
        "papers",
        sa.Column(
            "license_code",
            sa.String(length=80),
            nullable=True,
            server_default=sa.text("'unknown'"),
        ),
    )
    op.add_column("papers", sa.Column("license_url", sa.String(length=1000), nullable=True))
    op.add_column(
        "papers", sa.Column("license_checked_at", sa.TIMESTAMP(timezone=True), nullable=True)
    )
    op.add_column("papers", sa.Column("venue", sa.String(length=255), nullable=True))

    # 기존 RAG 행도 손실 없이 식별 가능하게 보존한다. legacy.invalid는 재호스팅 URL이
    # 아니라 과거 null URL을 명시하는 reserved placeholder다; Paper 발행 게이트는 이 행을 차단한다.
    op.execute(
        """
        UPDATE papers
           SET paper_key = 'legacy:' || id::text,
               external_id = id::text,
               canonical_url = COALESCE(canonical_url, 'https://legacy.invalid/papers/' || id::text)
         WHERE paper_key IS NULL OR external_id IS NULL OR canonical_url IS NULL
        """
    )
    op.alter_column("papers", "paper_key", nullable=False)
    op.alter_column("papers", "source_provider", nullable=False, server_default=None)
    op.alter_column("papers", "external_id", nullable=False)
    op.alter_column("papers", "canonical_url", nullable=False)
    op.alter_column("papers", "license_code", nullable=False, server_default=sa.text("'unknown'"))
    op.create_unique_constraint("uq_papers_paper_key", "papers", ["paper_key"])
    op.create_unique_constraint("uq_papers_doi", "papers", ["doi"])
    op.create_unique_constraint(
        "uq_papers_source_provider_external_id",
        "papers",
        ["source_provider", "external_id"],
    )
    op.create_check_constraint(
        "ck_papers_source_provider",
        "papers",
        "source_provider IN ('arxiv','openalex','crossref','publisher','other')",
    )

    op.create_table(
        "paper_issues",
        _pk(),
        sa.Column("issue_key", sa.String(length=10), nullable=False),
        sa.Column("iso_year", sa.SmallInteger(), nullable=False),
        sa.Column("iso_week", sa.SmallInteger(), nullable=False),
        sa.Column("window_start", sa.Date(), nullable=False),
        sa.Column("window_end", sa.Date(), nullable=False),
        sa.Column("status", sa.String(length=20), server_default=sa.text("'draft'"), nullable=False),
        sa.Column("content_version", sa.Integer(), server_default=sa.text("0"), nullable=False),
        sa.Column("git_sha", sa.String(length=64), nullable=True),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id")),
        sa.Column("reviewed_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id")),
        sa.Column("published_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id")),
        sa.Column("reviewed_at", sa.TIMESTAMP(timezone=True), nullable=True),
        sa.Column("published_at", sa.TIMESTAMP(timezone=True), nullable=True),
        _created_at(),
        _updated_at(),
        sa.Column("deleted_at", sa.TIMESTAMP(timezone=True), nullable=True),
        sa.UniqueConstraint("issue_key", name="uq_paper_issues_issue_key"),
        sa.UniqueConstraint("iso_year", "iso_week", name="uq_paper_issues_iso_year_iso_week"),
        sa.UniqueConstraint("window_start", "window_end", name="uq_paper_issues_window"),
        sa.CheckConstraint("iso_year >= 2026", name="ck_paper_issues_iso_year"),
        sa.CheckConstraint("iso_week BETWEEN 1 AND 53", name="ck_paper_issues_iso_week"),
        sa.CheckConstraint(
            "window_start >= DATE '2026-01-01'", name="ck_paper_issues_window_start"
        ),
        sa.CheckConstraint("window_end >= window_start", name="ck_paper_issues_window_order"),
        sa.CheckConstraint(
            "status IN ('draft','in_review','approved','published')",
            name="ck_paper_issues_status",
        ),
        sa.CheckConstraint("content_version >= 0", name="ck_paper_issues_content_version"),
        sa.CheckConstraint(
            "(status <> 'published') OR "
            "(content_version >= 1 AND reviewed_by IS NOT NULL AND reviewed_at IS NOT NULL "
            "AND published_at IS NOT NULL)",
            name="ck_paper_issues_published_review",
        ),
    )

    op.create_table(
        "paper_issue_items",
        _pk(),
        sa.Column(
            "issue_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("paper_issues.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "paper_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("papers.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("weekly_rank", sa.SmallInteger(), nullable=False),
        sa.Column("weekly_rationale", sa.Text(), server_default=sa.text("''"), nullable=False),
        sa.Column("tldr_lines", postgresql.JSONB(), nullable=False),
        sa.Column("related_lesson", sa.String(length=120), nullable=True),
        _created_at(),
        _updated_at(),
        sa.UniqueConstraint("paper_id", name="uq_paper_issue_items_paper_id"),
        sa.UniqueConstraint("issue_id", "weekly_rank", name="uq_paper_issue_items_issue_rank"),
        sa.UniqueConstraint("issue_id", "paper_id", name="uq_paper_issue_items_issue_paper"),
        sa.CheckConstraint("weekly_rank BETWEEN 1 AND 5", name="ck_paper_issue_items_rank"),
        sa.CheckConstraint("jsonb_typeof(tldr_lines) = 'array'", name="ck_paper_issue_items_tldr_array"),
        sa.CheckConstraint(
            "jsonb_array_length(tldr_lines) BETWEEN 3 AND 5",
            name="ck_paper_issue_items_tldr_length",
        ),
    )

    op.create_table(
        "paper_period_rankings",
        _pk(),
        sa.Column("period_type", sa.String(length=10), nullable=False),
        sa.Column("period_start", sa.Date(), nullable=False),
        sa.Column("period_end", sa.Date(), nullable=False),
        sa.Column("ranking_as_of", sa.Date(), nullable=False),
        sa.Column("content_version", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(length=20), server_default=sa.text("'draft'"), nullable=False),
        sa.Column(
            "paper_issue_item_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("paper_issue_items.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("rank_position", sa.Integer(), nullable=False),
        sa.Column("citation_count", sa.Integer(), server_default=sa.text("0"), nullable=False),
        sa.Column("metrics_source", sa.String(length=20), nullable=False),
        sa.Column("citation_checked_at", sa.TIMESTAMP(timezone=True), nullable=False),
        sa.Column("venue_tier", sa.String(length=20), server_default=sa.text("'unranked'"), nullable=False),
        sa.Column("venue_score", sa.Numeric(5, 2), nullable=False),
        sa.Column("influence_score", sa.Numeric(5, 2), nullable=False),
        sa.Column("editorial_score", sa.Numeric(5, 2), nullable=False),
        sa.Column("total_score", sa.Numeric(5, 2), nullable=False),
        sa.Column("ranking_policy_version", sa.String(length=40), nullable=False),
        sa.Column("rationale", sa.Text(), server_default=sa.text("''"), nullable=False),
        sa.Column("ranked_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id")),
        sa.Column("reviewed_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id")),
        sa.Column("published_at", sa.TIMESTAMP(timezone=True), nullable=True),
        _created_at(),
        _updated_at(),
        sa.UniqueConstraint(
            "period_type",
            "period_start",
            "content_version",
            "rank_position",
            name="uq_paper_period_rankings_position",
        ),
        sa.UniqueConstraint(
            "period_type",
            "period_start",
            "content_version",
            "paper_issue_item_id",
            name="uq_paper_period_rankings_item",
        ),
        sa.CheckConstraint("period_type IN ('month','year')", name="ck_paper_period_rankings_type"),
        sa.CheckConstraint(
            "period_start >= DATE '2026-01-01'", name="ck_paper_period_rankings_start"
        ),
        sa.CheckConstraint("period_end >= period_start", name="ck_paper_period_rankings_end"),
        sa.CheckConstraint(
            "ranking_as_of >= period_start",
            name="ck_paper_period_rankings_as_of",
        ),
        sa.CheckConstraint("content_version >= 1", name="ck_paper_period_rankings_version"),
        sa.CheckConstraint(
            "status IN ('draft','in_review','approved','published')",
            name="ck_paper_period_rankings_status",
        ),
        sa.CheckConstraint("rank_position >= 1", name="ck_paper_period_rankings_rank"),
        sa.CheckConstraint("citation_count >= 0", name="ck_paper_period_rankings_citations"),
        sa.CheckConstraint(
            "metrics_source IN ('openalex','crossref','arxiv','manual')",
            name="ck_paper_period_rankings_metrics_source",
        ),
        sa.CheckConstraint("venue_score BETWEEN 0 AND 100", name="ck_paper_period_rankings_venue_score"),
        sa.CheckConstraint("influence_score BETWEEN 0 AND 100", name="ck_paper_period_rankings_influence_score"),
        sa.CheckConstraint("editorial_score BETWEEN 0 AND 100", name="ck_paper_period_rankings_editorial_score"),
        sa.CheckConstraint("total_score BETWEEN 0 AND 100", name="ck_paper_period_rankings_total_score"),
        sa.CheckConstraint(
            "(status <> 'published') OR (reviewed_by IS NOT NULL AND published_at IS NOT NULL)",
            name="ck_paper_period_rankings_published_review",
        ),
    )
    op.create_index(
        "idx_paper_issues_public",
        "paper_issues",
        [sa.text("window_start DESC")],
        postgresql_where=sa.text("status = 'published' AND deleted_at IS NULL"),
    )
    op.create_index(
        "idx_paper_period_rankings_public",
        "paper_period_rankings",
        ["period_type", "period_start", sa.text("content_version DESC"), "rank_position"],
        postgresql_where=sa.text("status = 'published'"),
    )


def downgrade() -> None:
    op.drop_index("idx_paper_period_rankings_public", table_name="paper_period_rankings")
    op.drop_index("idx_paper_issues_public", table_name="paper_issues")
    op.drop_table("paper_period_rankings")
    op.drop_table("paper_issue_items")
    op.drop_table("paper_issues")

    op.drop_constraint("ck_papers_source_provider", "papers", type_="check")
    op.drop_constraint("uq_papers_source_provider_external_id", "papers", type_="unique")
    op.drop_constraint("uq_papers_doi", "papers", type_="unique")
    op.drop_constraint("uq_papers_paper_key", "papers", type_="unique")
    for column in (
        "venue",
        "license_checked_at",
        "license_url",
        "license_code",
        "doi",
        "external_id",
        "source_provider",
        "paper_key",
    ):
        op.drop_column("papers", column)
    op.alter_column(
        "papers",
        "canonical_url",
        new_column_name="url",
        existing_type=sa.String(length=1000),
        type_=sa.String(length=500),
        existing_nullable=False,
        nullable=True,
    )

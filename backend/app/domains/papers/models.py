"""F-PAPER-001 ORM — 정본: _workspace/contracts/db-schema.sql."""

from __future__ import annotations

import datetime as dt
from decimal import Decimal
from typing import Any
from uuid import UUID

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base, PKMixin, TimestampMixin


class Paper(PKMixin, TimestampMixin, Base):
    __tablename__ = "papers"
    __table_args__ = (
        CheckConstraint(
            "source_provider IN ('arxiv','openalex','crossref','publisher','other')",
            name="ck_papers_source_provider",
        ),
        UniqueConstraint(
            "source_provider",
            "external_id",
            name="uq_papers_source_provider_external_id",
        ),
        CheckConstraint(
            "identity_status IN ('active','merged','identity_conflict')",
            name="ck_papers_identity_status",
        ),
        CheckConstraint(
            "((identity_status = 'merged' AND merged_into_id IS NOT NULL) OR "
            "(identity_status <> 'merged' AND merged_into_id IS NULL))",
            name="ck_papers_merged_target",
        ),
        CheckConstraint(
            "merged_into_id IS NULL OR merged_into_id <> id",
            name="ck_papers_not_self_merged",
        ),
    )

    paper_key: Mapped[str] = mapped_column(String(180), unique=True)
    source_provider: Mapped[str] = mapped_column(String(24))
    external_id: Mapped[str] = mapped_column(String(255))
    doi: Mapped[str | None] = mapped_column(String(255), unique=True)
    title: Mapped[str] = mapped_column(Text)
    title_ko: Mapped[str] = mapped_column(Text)
    authors: Mapped[Any] = mapped_column(JSONB, server_default=text("'[]'::jsonb"))
    abstract: Mapped[str] = mapped_column(Text, server_default=text("''"))
    canonical_url: Mapped[str] = mapped_column(String(1000))
    license_code: Mapped[str] = mapped_column(String(80), server_default=text("'unknown'"))
    license_url: Mapped[str | None] = mapped_column(String(1000))
    license_checked_at: Mapped[dt.datetime | None]
    venue: Mapped[str | None] = mapped_column(String(255))
    published_at: Mapped[dt.date | None] = mapped_column(Date)
    first_public_at: Mapped[dt.date | None] = mapped_column(Date)
    summary: Mapped[str] = mapped_column(Text, server_default=text("''"))
    identity_status: Mapped[str] = mapped_column(
        String(24), server_default=text("'active'")
    )
    merged_into_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("papers.id", ondelete="RESTRICT")
    )

    issue_item: Mapped[PaperIssueItem | None] = relationship(back_populates="paper")
    ingestion_records: Mapped[list[PaperIngestionRecord]] = relationship(
        back_populates="paper"
    )
    identifiers: Mapped[list[PaperIdentifier]] = relationship(
        back_populates="paper", cascade="all, delete-orphan"
    )
    publications: Mapped[list[PaperPublication]] = relationship(
        back_populates="paper", cascade="all, delete-orphan"
    )
    links: Mapped[list[PaperLink]] = relationship(
        back_populates="paper", cascade="all, delete-orphan"
    )


class PaperIngestionRecord(PKMixin, TimestampMixin, Base):
    __tablename__ = "paper_ingestion_records"
    __table_args__ = (
        CheckConstraint(
            "provider IN ('arxiv','openalex','crossref','publisher','manual','other')",
            name="ck_paper_ingestion_records_provider",
        ),
        CheckConstraint(
            "candidate_state IN ('discovered','matched','merged','rejected','identity_conflict')",
            name="ck_paper_ingestion_records_state",
        ),
        CheckConstraint(
            "((candidate_state IN ('matched','merged')) = (paper_id IS NOT NULL))",
            name="ck_paper_ingestion_records_match",
        ),
        UniqueConstraint(
            "provider", "external_id", name="uq_paper_ingestion_records_provider_external"
        ),
        Index(
            "idx_paper_ingestion_candidates",
            "candidate_state",
            "provider",
            text("fetched_at DESC"),
        ),
    )

    provider: Mapped[str] = mapped_column(String(24))
    external_id: Mapped[str] = mapped_column(String(255))
    source_url: Mapped[str] = mapped_column(String(1000))
    source_license_code: Mapped[str | None] = mapped_column(String(80))
    candidate_state: Mapped[str] = mapped_column(
        String(24), server_default=text("'discovered'")
    )
    paper_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("papers.id", ondelete="SET NULL")
    )
    metadata_snapshot: Mapped[Any] = mapped_column(
        JSONB, server_default=text("'{}'::jsonb")
    )
    fetched_at: Mapped[dt.datetime]
    identity_checked_at: Mapped[dt.datetime | None]

    paper: Mapped[Paper | None] = relationship(back_populates="ingestion_records")
    identifiers: Mapped[list[PaperIdentifier]] = relationship(back_populates="source_record")
    publications: Mapped[list[PaperPublication]] = relationship(back_populates="source_record")
    links: Mapped[list[PaperLink]] = relationship(back_populates="source_record")


class PaperIdentifier(PKMixin, TimestampMixin, Base):
    __tablename__ = "paper_identifiers"
    __table_args__ = (
        CheckConstraint(
            "identifier_type IN ('doi','openalex','arxiv','publisher')",
            name="ck_paper_identifiers_type",
        ),
        UniqueConstraint(
            "identifier_type", "normalized_value", name="uq_paper_identifiers_hard_key"
        ),
        UniqueConstraint(
            "paper_id",
            "identifier_type",
            "normalized_value",
            name="uq_paper_identifiers_paper_key",
        ),
        Index("idx_paper_identifiers_paper", "paper_id"),
    )

    paper_id: Mapped[UUID] = mapped_column(ForeignKey("papers.id", ondelete="CASCADE"))
    identifier_type: Mapped[str] = mapped_column(String(20))
    normalized_value: Mapped[str] = mapped_column(String(500))
    source_record_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("paper_ingestion_records.id", ondelete="SET NULL")
    )
    resolver_url: Mapped[str | None] = mapped_column(String(1000))
    verified_at: Mapped[dt.datetime]

    paper: Mapped[Paper] = relationship(back_populates="identifiers")
    source_record: Mapped[PaperIngestionRecord | None] = relationship(
        back_populates="identifiers"
    )
    publications: Mapped[list[PaperPublication]] = relationship(
        back_populates="doi_identifier"
    )


class PaperPublication(PKMixin, TimestampMixin, Base):
    __tablename__ = "paper_publications"
    __table_args__ = (
        CheckConstraint(
            "publication_type IN ('journal','conference','preprint','other')",
            name="ck_paper_publications_type",
        ),
        CheckConstraint(
            "review_status IN ('peer_reviewed','preprint','unknown')",
            name="ck_paper_publications_review",
        ),
        CheckConstraint(
            "landing_url_kind IN ('official','doi_resolver','arxiv')",
            name="ck_paper_publications_landing_kind",
        ),
        CheckConstraint(
            "access_status IN ('free','open_access','subscription','unknown')",
            name="ck_paper_publications_access",
        ),
        CheckConstraint(
            "metadata_source IN ('arxiv','openalex','crossref','publisher','manual','other')",
            name="ck_paper_publications_metadata_source",
        ),
        CheckConstraint(
            "((publication_type = 'preprint') = (review_status = 'preprint'))",
            name="ck_paper_publications_preprint_pair",
        ),
        CheckConstraint(
            "review_status <> 'peer_reviewed' OR "
            "(publication_type IN ('journal','conference') AND review_evidence_url IS NOT NULL)",
            name="ck_paper_publications_peer_reviewed_evidence",
        ),
        CheckConstraint(
            "((landing_url_kind = 'arxiv') = (publication_type = 'preprint'))",
            name="ck_paper_publications_arxiv_kind",
        ),
        Index(
            "uq_paper_publications_primary",
            "paper_id",
            unique=True,
            postgresql_where=text("is_primary"),
        ),
        Index(
            "uq_paper_publications_doi",
            "doi_identifier_id",
            unique=True,
            postgresql_where=text("doi_identifier_id IS NOT NULL"),
        ),
    )

    paper_id: Mapped[UUID] = mapped_column(ForeignKey("papers.id", ondelete="CASCADE"))
    source_record_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("paper_ingestion_records.id", ondelete="SET NULL")
    )
    publication_type: Mapped[str] = mapped_column(String(20))
    review_status: Mapped[str] = mapped_column(String(20))
    venue_name: Mapped[str | None] = mapped_column(String(255))
    publisher_name: Mapped[str | None] = mapped_column(String(255))
    publication_date: Mapped[dt.date | None] = mapped_column(Date)
    doi_identifier_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("paper_identifiers.id", ondelete="SET NULL")
    )
    landing_url: Mapped[str] = mapped_column(String(1000))
    landing_url_kind: Mapped[str] = mapped_column(String(20))
    access_status: Mapped[str] = mapped_column(
        String(20), server_default=text("'unknown'")
    )
    license_code: Mapped[str | None] = mapped_column(String(80))
    license_url: Mapped[str | None] = mapped_column(String(1000))
    license_checked_at: Mapped[dt.datetime | None]
    metadata_source: Mapped[str] = mapped_column(String(24))
    metadata_checked_at: Mapped[dt.datetime]
    review_evidence_url: Mapped[str | None] = mapped_column(String(1000))
    is_primary: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))

    paper: Mapped[Paper] = relationship(back_populates="publications")
    source_record: Mapped[PaperIngestionRecord | None] = relationship(
        back_populates="publications"
    )
    doi_identifier: Mapped[PaperIdentifier | None] = relationship(
        back_populates="publications"
    )


class PaperLink(PKMixin, TimestampMixin, Base):
    __tablename__ = "paper_links"
    __table_args__ = (
        CheckConstraint(
            "link_kind IN ('arxiv','publisher','repository','openalex','crossref','other')",
            name="ck_paper_links_kind",
        ),
        CheckConstraint(
            "access_status IN ('free','open_access','subscription','unknown')",
            name="ck_paper_links_access",
        ),
        UniqueConstraint("paper_id", "url", name="uq_paper_links_paper_url"),
        Index("idx_paper_links_paper", "paper_id", "link_kind"),
    )

    paper_id: Mapped[UUID] = mapped_column(ForeignKey("papers.id", ondelete="CASCADE"))
    source_record_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("paper_ingestion_records.id", ondelete="SET NULL")
    )
    link_kind: Mapped[str] = mapped_column(String(20))
    label: Mapped[str] = mapped_column(String(80))
    url: Mapped[str] = mapped_column(String(1000))
    access_status: Mapped[str] = mapped_column(
        String(20), server_default=text("'unknown'")
    )
    license_code: Mapped[str | None] = mapped_column(String(80))
    license_url: Mapped[str | None] = mapped_column(String(1000))
    license_checked_at: Mapped[dt.datetime | None]

    paper: Mapped[Paper] = relationship(back_populates="links")
    source_record: Mapped[PaperIngestionRecord | None] = relationship(back_populates="links")


class PaperIssue(PKMixin, TimestampMixin, Base):
    __tablename__ = "paper_issues"
    __table_args__ = (
        CheckConstraint("iso_year >= 2026", name="ck_paper_issues_iso_year"),
        CheckConstraint("iso_week BETWEEN 1 AND 53", name="ck_paper_issues_iso_week"),
        CheckConstraint(
            "window_start >= DATE '2026-01-01'", name="ck_paper_issues_window_start"
        ),
        CheckConstraint("window_end >= window_start", name="ck_paper_issues_window_order"),
        CheckConstraint(
            "status IN ('draft','in_review','approved','published')",
            name="ck_paper_issues_status",
        ),
        CheckConstraint("content_version >= 0", name="ck_paper_issues_content_version"),
        CheckConstraint(
            "(status <> 'published') OR "
            "(content_version >= 1 AND reviewed_by IS NOT NULL AND reviewed_at IS NOT NULL "
            "AND published_at IS NOT NULL)",
            name="ck_paper_issues_published_review",
        ),
        UniqueConstraint("iso_year", "iso_week", name="uq_paper_issues_iso_year_iso_week"),
        UniqueConstraint("window_start", "window_end", name="uq_paper_issues_window"),
        Index(
            "idx_paper_issues_public",
            text("window_start DESC"),
            postgresql_where=text("status = 'published' AND deleted_at IS NULL"),
        ),
    )

    issue_key: Mapped[str] = mapped_column(String(10), unique=True)
    iso_year: Mapped[int] = mapped_column(SmallInteger)
    iso_week: Mapped[int] = mapped_column(SmallInteger)
    window_start: Mapped[dt.date] = mapped_column(Date)
    window_end: Mapped[dt.date] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(20), server_default=text("'draft'"))
    content_version: Mapped[int] = mapped_column(Integer, server_default=text("0"))
    git_sha: Mapped[str | None] = mapped_column(String(64))
    created_by: Mapped[UUID | None] = mapped_column(ForeignKey("users.id"))
    reviewed_by: Mapped[UUID | None] = mapped_column(ForeignKey("users.id"))
    published_by: Mapped[UUID | None] = mapped_column(ForeignKey("users.id"))
    reviewed_at: Mapped[dt.datetime | None]
    published_at: Mapped[dt.datetime | None]
    deleted_at: Mapped[dt.datetime | None]

    items: Mapped[list[PaperIssueItem]] = relationship(
        back_populates="issue", cascade="all, delete-orphan"
    )


class PaperIssueItem(PKMixin, TimestampMixin, Base):
    __tablename__ = "paper_issue_items"
    __table_args__ = (
        CheckConstraint("weekly_rank BETWEEN 1 AND 5", name="ck_paper_issue_items_rank"),
        CheckConstraint(
            "jsonb_typeof(tldr_lines) = 'array'", name="ck_paper_issue_items_tldr_array"
        ),
        CheckConstraint(
            "jsonb_array_length(tldr_lines) = 4",
            name="ck_paper_issue_items_tldr_length",
        ),
        UniqueConstraint("issue_id", "weekly_rank", name="uq_paper_issue_items_issue_rank"),
        UniqueConstraint("issue_id", "paper_id", name="uq_paper_issue_items_issue_paper"),
    )

    issue_id: Mapped[UUID] = mapped_column(ForeignKey("paper_issues.id", ondelete="CASCADE"))
    paper_id: Mapped[UUID] = mapped_column(
        ForeignKey("papers.id", ondelete="RESTRICT"), unique=True
    )
    weekly_rank: Mapped[int] = mapped_column(SmallInteger)
    weekly_rationale: Mapped[str] = mapped_column(Text, server_default=text("''"))
    tldr_lines: Mapped[Any] = mapped_column(JSONB)
    related_lesson: Mapped[str | None] = mapped_column(String(120))

    issue: Mapped[PaperIssue] = relationship(back_populates="items")
    paper: Mapped[Paper] = relationship(back_populates="issue_item")
    period_rankings: Mapped[list[PaperPeriodRanking]] = relationship(
        back_populates="issue_item", cascade="all, delete-orphan"
    )


class PaperPeriodRanking(PKMixin, TimestampMixin, Base):
    __tablename__ = "paper_period_rankings"
    __table_args__ = (
        CheckConstraint("period_type IN ('month','year')", name="ck_paper_period_rankings_type"),
        CheckConstraint(
            "period_start >= DATE '2026-01-01'", name="ck_paper_period_rankings_start"
        ),
        CheckConstraint("period_end >= period_start", name="ck_paper_period_rankings_end"),
        CheckConstraint(
            "ranking_as_of >= period_start",
            name="ck_paper_period_rankings_as_of",
        ),
        CheckConstraint("content_version >= 1", name="ck_paper_period_rankings_version"),
        CheckConstraint(
            "status IN ('draft','in_review','approved','published')",
            name="ck_paper_period_rankings_status",
        ),
        CheckConstraint("rank_position >= 1", name="ck_paper_period_rankings_rank"),
        CheckConstraint("citation_count >= 0", name="ck_paper_period_rankings_citations"),
        CheckConstraint(
            "metrics_source IN ('openalex','crossref','arxiv','manual')",
            name="ck_paper_period_rankings_metrics_source",
        ),
        CheckConstraint(
            "venue_score BETWEEN 0 AND 100", name="ck_paper_period_rankings_venue_score"
        ),
        CheckConstraint(
            "influence_score BETWEEN 0 AND 100",
            name="ck_paper_period_rankings_influence_score",
        ),
        CheckConstraint(
            "editorial_score BETWEEN 0 AND 100",
            name="ck_paper_period_rankings_editorial_score",
        ),
        CheckConstraint(
            "total_score BETWEEN 0 AND 100", name="ck_paper_period_rankings_total_score"
        ),
        CheckConstraint(
            "(status <> 'published') OR (reviewed_by IS NOT NULL AND published_at IS NOT NULL)",
            name="ck_paper_period_rankings_published_review",
        ),
        UniqueConstraint(
            "period_type",
            "period_start",
            "content_version",
            "rank_position",
            name="uq_paper_period_rankings_position",
        ),
        UniqueConstraint(
            "period_type",
            "period_start",
            "content_version",
            "paper_issue_item_id",
            name="uq_paper_period_rankings_item",
        ),
        Index(
            "idx_paper_period_rankings_public",
            "period_type",
            "period_start",
            text("content_version DESC"),
            "rank_position",
            postgresql_where=text("status = 'published'"),
        ),
    )

    period_type: Mapped[str] = mapped_column(String(10))
    period_start: Mapped[dt.date] = mapped_column(Date)
    period_end: Mapped[dt.date] = mapped_column(Date)
    ranking_as_of: Mapped[dt.date] = mapped_column(Date)
    content_version: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(20), server_default=text("'draft'"))
    paper_issue_item_id: Mapped[UUID] = mapped_column(
        ForeignKey("paper_issue_items.id", ondelete="CASCADE")
    )
    rank_position: Mapped[int] = mapped_column(Integer)
    citation_count: Mapped[int] = mapped_column(Integer, server_default=text("0"))
    metrics_source: Mapped[str] = mapped_column(String(20))
    citation_checked_at: Mapped[dt.datetime]
    venue_tier: Mapped[str] = mapped_column(String(20), server_default=text("'unranked'"))
    venue_score: Mapped[Decimal] = mapped_column(Numeric(5, 2))
    influence_score: Mapped[Decimal] = mapped_column(Numeric(5, 2))
    editorial_score: Mapped[Decimal] = mapped_column(Numeric(5, 2))
    total_score: Mapped[Decimal] = mapped_column(Numeric(5, 2))
    ranking_policy_version: Mapped[str] = mapped_column(String(40))
    rationale: Mapped[str] = mapped_column(Text, server_default=text("''"))
    ranked_by: Mapped[UUID | None] = mapped_column(ForeignKey("users.id"))
    reviewed_by: Mapped[UUID | None] = mapped_column(ForeignKey("users.id"))
    published_at: Mapped[dt.datetime | None]

    issue_item: Mapped[PaperIssueItem] = relationship(back_populates="period_rankings")

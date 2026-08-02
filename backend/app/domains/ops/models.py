# Source of truth: _workspace/contracts/db-schema.sql
from __future__ import annotations

import datetime as dt
from decimal import Decimal
from typing import Any
from uuid import UUID

from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    ARRAY,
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
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base, PKMixin, TimestampMixin


class Architecture(PKMixin, TimestampMixin, Base):
    __tablename__ = "architectures"

    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(160))
    graph_json: Mapped[Any] = mapped_column(JSONB, server_default=text("'{}'::jsonb"))


class Prediction(PKMixin, Base):
    __tablename__ = "predictions"

    architecture_id: Mapped[UUID] = mapped_column(
        ForeignKey("architectures.id", ondelete="CASCADE")
    )
    predicted_metrics: Mapped[Any] = mapped_column(JSONB, server_default=text("'{}'::jsonb"))
    created_at: Mapped[dt.datetime] = mapped_column(server_default=func.now())


class Paper(PKMixin, TimestampMixin, Base):
    __tablename__ = "papers"

    title: Mapped[str] = mapped_column(Text)
    authors: Mapped[Any] = mapped_column(JSONB, server_default=text("'[]'::jsonb"))
    abstract: Mapped[str] = mapped_column(Text, server_default=text("''"))
    url: Mapped[str | None] = mapped_column(String(500))
    published_at: Mapped[dt.date | None] = mapped_column(Date)
    summary: Mapped[str] = mapped_column(Text, server_default=text("''"))


class PaperEmbedding(PKMixin, Base):
    __tablename__ = "paper_embeddings"
    __table_args__ = (
        UniqueConstraint("paper_id", "chunk_idx", name="uq_paper_embeddings_paper_id_chunk_idx"),
    )

    paper_id: Mapped[UUID] = mapped_column(ForeignKey("papers.id", ondelete="CASCADE"))
    chunk_idx: Mapped[int] = mapped_column(Integer)
    chunk_text: Mapped[str] = mapped_column(Text)
    embedding: Mapped[Any | None] = mapped_column(Vector(1536))
    created_at: Mapped[dt.datetime] = mapped_column(server_default=func.now())


class AnalysisReport(PKMixin, TimestampMixin, Base):
    __tablename__ = "analysis_reports"

    paper_id: Mapped[UUID] = mapped_column(ForeignKey("papers.id", ondelete="CASCADE"))
    content: Mapped[Any] = mapped_column(JSONB, server_default=text("'{}'::jsonb"))


class NewsItem(PKMixin, TimestampMixin, Base):
    __tablename__ = "news_items"
    __table_args__ = (
        CheckConstraint(
            "extract(isodow FROM week_start) = 1",
            name="ck_news_items_week_start_monday",
        ),
        CheckConstraint("rank BETWEEN 1 AND 10", name="ck_news_items_rank"),
        CheckConstraint(
            "cardinality(tags) BETWEEN 1 AND 4", name="ck_news_items_tags_cardinality"
        ),
        CheckConstraint("btrim(title) <> ''", name="ck_news_items_title_nonempty"),
        CheckConstraint("cardinality(tldr) = 3", name="ck_news_items_tldr_cardinality"),
        CheckConstraint(
            "btrim(source_name) <> ''", name="ck_news_items_source_name_nonempty"
        ),
        CheckConstraint(
            "original_url ~ '^https://'", name="ck_news_items_original_url_https"
        ),
        CheckConstraint(
            "source_published_at BETWEEN week_start AND (week_start + 6)",
            name="ck_news_items_source_date_in_week",
        ),
        UniqueConstraint("original_url", name="uq_news_items_original_url"),
        UniqueConstraint("week_start", "rank", name="uq_news_items_week_rank"),
        Index("ix_news_items_week_rank", text("week_start DESC"), text("rank ASC")),
    )

    # Canonical JSON의 안정 문자열 ID. 공개 ``id``로 직렬화하며 UUID PK는 내부용이다.
    news_key: Mapped[str] = mapped_column(String(160), unique=True)
    week_start: Mapped[dt.date] = mapped_column(Date)
    rank: Mapped[int] = mapped_column(SmallInteger)
    tags: Mapped[list[str]] = mapped_column(ARRAY(Text))
    title: Mapped[str] = mapped_column(Text)
    tldr: Mapped[list[str]] = mapped_column(ARRAY(Text))
    source_name: Mapped[str] = mapped_column(Text)
    original_url: Mapped[str] = mapped_column(Text)
    source_published_at: Mapped[dt.date] = mapped_column(Date)


class LlmUsageLog(PKMixin, Base):
    __tablename__ = "llm_usage_logs"

    user_id: Mapped[UUID | None] = mapped_column(ForeignKey("users.id"))
    cell_id: Mapped[UUID | None] = mapped_column(ForeignKey("cells.id"))
    course_id: Mapped[UUID | None] = mapped_column(ForeignKey("courses.id"))
    model: Mapped[str] = mapped_column(String(80))
    tokens_in: Mapped[int] = mapped_column(Integer, server_default=text("0"))
    tokens_out: Mapped[int] = mapped_column(Integer, server_default=text("0"))
    cost_usd: Mapped[Decimal] = mapped_column(Numeric(10, 6), server_default=text("0"))
    cache_hit: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))
    created_at: Mapped[dt.datetime] = mapped_column(server_default=func.now())


class AuditLog(PKMixin, Base):
    __tablename__ = "audit_logs"

    actor_id: Mapped[UUID | None] = mapped_column(ForeignKey("users.id"))
    action: Mapped[str] = mapped_column(String(80))
    resource: Mapped[str] = mapped_column(String(160))
    detail: Mapped[Any] = mapped_column(JSONB, server_default=text("'{}'::jsonb"))
    created_at: Mapped[dt.datetime] = mapped_column(server_default=func.now())


class Experiment(PKMixin, TimestampMixin, Base):
    __tablename__ = "experiments"
    __table_args__ = (
        CheckConstraint(
            "status IN ('draft','running','done')", name="ck_experiments_status"
        ),
    )

    key: Mapped[str] = mapped_column(String(80), unique=True)
    name: Mapped[str] = mapped_column(String(200))
    config: Mapped[Any] = mapped_column(JSONB, server_default=text("'{}'::jsonb"))
    status: Mapped[str] = mapped_column(String(20), server_default=text("'draft'"))

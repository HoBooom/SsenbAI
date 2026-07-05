# Source of truth: _workspace/contracts/db-schema.sql
from __future__ import annotations

import datetime as dt
from decimal import Decimal
from typing import Any
from uuid import UUID

from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    ForeignKey,
    Integer,
    Numeric,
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
            "category IN ('research','industry','policy','oss')",
            name="ck_news_items_category",
        ),
    )

    news_key: Mapped[str] = mapped_column(String(80), unique=True)
    category: Mapped[str] = mapped_column(String(20))
    level: Mapped[str] = mapped_column(String(20))
    title: Mapped[str] = mapped_column(Text)
    summary: Mapped[str] = mapped_column(Text, server_default=text("''"))
    source: Mapped[str] = mapped_column(String(200), server_default=text("''"))
    date: Mapped[dt.date] = mapped_column(Date)
    related_lesson: Mapped[str | None] = mapped_column(String(120))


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

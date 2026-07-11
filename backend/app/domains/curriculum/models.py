# Source of truth: _workspace/contracts/db-schema.sql
from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base, PKMixin, TimestampMixin
from app.shared.ltree import LtreeType


class Track(PKMixin, TimestampMixin, Base):
    __tablename__ = "tracks"

    track_key: Mapped[str] = mapped_column(String(20), unique=True)
    title: Mapped[str] = mapped_column(String(120))
    position: Mapped[int] = mapped_column(Integer, server_default=text("0"))


class Course(PKMixin, TimestampMixin, Base):
    __tablename__ = "courses"
    __table_args__ = (
        UniqueConstraint("track_id", "level", name="uq_courses_track_id_level"),
    )

    track_id: Mapped[UUID] = mapped_column(ForeignKey("tracks.id", ondelete="CASCADE"))
    level: Mapped[str] = mapped_column(String(10))
    title: Mapped[str] = mapped_column(String(160))
    position: Mapped[int] = mapped_column(Integer, server_default=text("0"))


class Lesson(PKMixin, TimestampMixin, Base):
    __tablename__ = "lessons"
    __table_args__ = (
        CheckConstraint(
            "status IN ('draft','in_review','approved','published')",
            name="ck_lessons_status",
        ),
        Index("ix_lessons_course", "course_id"),
        Index("ix_lessons_status", "status"),
    )

    course_id: Mapped[UUID] = mapped_column(ForeignKey("courses.id", ondelete="CASCADE"))
    track_id: Mapped[UUID] = mapped_column(ForeignKey("tracks.id"))
    lesson_id: Mapped[str] = mapped_column(String(120), unique=True)
    slug: Mapped[str] = mapped_column(String(100))
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text, server_default=text("''"))
    level: Mapped[str] = mapped_column(String(10))
    position: Mapped[int] = mapped_column(Integer, server_default=text("0"))
    is_model_lesson: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))
    prerequisites: Mapped[Any] = mapped_column(JSONB, server_default=text("'[]'::jsonb"))
    tags: Mapped[Any] = mapped_column(JSONB, server_default=text("'[]'::jsonb"))
    # 0004 (F-CURR-001) — 커리큘럼 표시용 선택 필드(math 트랙): 정규 태그·주요 개념·AI 연결
    curriculum_tags: Mapped[Any | None] = mapped_column(JSONB)
    key_concepts: Mapped[Any | None] = mapped_column(JSONB)
    ai_links: Mapped[Any | None] = mapped_column(JSONB)
    sub_topics: Mapped[Any | None] = mapped_column(JSONB)  # 0005 — [{title, summary}]
    status: Mapped[str] = mapped_column(String(20), server_default=text("'draft'"))
    content_version: Mapped[int] = mapped_column(Integer, server_default=text("1"))
    concept: Mapped[Any | None] = mapped_column(JSONB)
    applied: Mapped[Any | None] = mapped_column(JSONB)
    viz_index: Mapped[Any | None] = mapped_column(JSONB)
    viz_assets: Mapped[Any | None] = mapped_column(JSONB)  # 0006 — {viz_id: html}
    # 0008 (F-CONTENT-001) 인라인 편집 최근 편집자 귀속. updated_at(TimestampMixin)은 낙관적 잠금 토큰.
    updated_by: Mapped[UUID | None] = mapped_column(ForeignKey("users.id"))
    deleted_at: Mapped[datetime | None]

    notebook: Mapped[Notebook | None] = relationship(back_populates="lesson")


class Notebook(PKMixin, TimestampMixin, Base):
    __tablename__ = "notebooks"

    lesson_id: Mapped[UUID] = mapped_column(
        ForeignKey("lessons.id", ondelete="CASCADE"), unique=True
    )
    schema_version: Mapped[str] = mapped_column(
        String(20), server_default=text("'notebook.v1'")
    )

    lesson: Mapped[Lesson] = relationship(back_populates="notebook")
    cells: Mapped[list[Cell]] = relationship(back_populates="notebook")


class Cell(PKMixin, TimestampMixin, Base):
    __tablename__ = "cells"
    __table_args__ = (
        CheckConstraint("type IN ('code','markdown')", name="ck_cells_type"),
        UniqueConstraint("notebook_id", "cell_key", name="uq_cells_notebook_id_cell_key"),
        Index("ix_cells_path", "path", postgresql_using="gist"),
    )

    notebook_id: Mapped[UUID] = mapped_column(ForeignKey("notebooks.id", ondelete="CASCADE"))
    cell_key: Mapped[str] = mapped_column(String(80))
    type: Mapped[str] = mapped_column(String(10))
    position: Mapped[int] = mapped_column(Integer, server_default=text("0"))
    source: Mapped[str | None] = mapped_column(Text)
    intentional_error: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))
    learning_objective: Mapped[str | None] = mapped_column(Text)
    path: Mapped[str] = mapped_column(LtreeType(), nullable=False)
    deleted_at: Mapped[datetime | None]

    notebook: Mapped[Notebook] = relationship(back_populates="cells")
    variants: Mapped[list[CellVariant]] = relationship(back_populates="cell")


class CellVariant(PKMixin, TimestampMixin, Base):
    __tablename__ = "cell_variants"
    __table_args__ = (
        CheckConstraint(
            "framework IN ('numpy','pytorch','tensorflow')",
            name="ck_cell_variants_framework",
        ),
        CheckConstraint(
            "difficulty IN ('easy','medium','hard')",
            name="ck_cell_variants_difficulty",
        ),
        UniqueConstraint(
            "cell_id", "framework", "difficulty",
            name="uq_cell_variants_cell_id_framework_difficulty",
        ),
    )

    cell_id: Mapped[UUID] = mapped_column(ForeignKey("cells.id", ondelete="CASCADE"))
    framework: Mapped[str] = mapped_column(String(20))
    difficulty: Mapped[str] = mapped_column(String(10))
    full_solution: Mapped[str] = mapped_column(Text)
    slots: Mapped[Any] = mapped_column(JSONB)
    block_split: Mapped[Any] = mapped_column(JSONB)
    distractors: Mapped[Any | None] = mapped_column(JSONB)
    static_output: Mapped[str] = mapped_column(Text)
    reveal_on_complete: Mapped[bool] = mapped_column(Boolean)
    hints: Mapped[Any | None] = mapped_column(JSONB)

    cell: Mapped[Cell] = relationship(back_populates="variants")


class GoldenOutput(PKMixin, TimestampMixin, Base):
    __tablename__ = "golden_outputs"
    __table_args__ = (
        CheckConstraint(
            "status IN ('draft','generated','verified','stale')",
            name="ck_golden_outputs_status",
        ),
        CheckConstraint(
            "difficulty IN ('easy','medium','hard')",
            name="ck_golden_outputs_difficulty",
        ),
        CheckConstraint(
            "framework IN ('numpy','pytorch','tensorflow')",
            name="ck_golden_outputs_framework",
        ),
        CheckConstraint("source IN ('llm','rule','fixed')", name="ck_golden_outputs_source"),
    )

    cell_id: Mapped[UUID] = mapped_column(ForeignKey("cells.id", ondelete="CASCADE"))
    cache_key: Mapped[str] = mapped_column(String(128), unique=True)
    status: Mapped[str] = mapped_column(String(20), server_default=text("'draft'"))
    content_version: Mapped[int] = mapped_column(Integer)
    difficulty: Mapped[str] = mapped_column(String(10))
    framework: Mapped[str] = mapped_column(String(20))
    seed: Mapped[int] = mapped_column(Integer, server_default=text("42"))
    source: Mapped[str] = mapped_column(String(10), server_default=text("'fixed'"))
    content: Mapped[Any] = mapped_column(JSONB, server_default=text("'{}'::jsonb"))
    reviewed_at: Mapped[datetime | None]
    reviewer_id: Mapped[UUID | None] = mapped_column(ForeignKey("users.id"))


class ContentVersion(PKMixin, Base):
    __tablename__ = "content_versions"
    __table_args__ = (
        CheckConstraint(
            "status IN ('draft','in_review','approved','published')",
            name="ck_content_versions_status",
        ),
        UniqueConstraint("lesson_id", "version", name="uq_content_versions_lesson_id_version"),
    )

    lesson_id: Mapped[UUID] = mapped_column(ForeignKey("lessons.id", ondelete="CASCADE"))
    version: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(20))
    changelog: Mapped[str] = mapped_column(Text, server_default=text("''"))
    published_at: Mapped[datetime | None]
    created_by: Mapped[UUID | None] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class ReviewTask(PKMixin, TimestampMixin, Base):
    __tablename__ = "review_tasks"
    __table_args__ = (
        CheckConstraint(
            "status IN ('pending','approved','changes_requested')",
            name="ck_review_tasks_status",
        ),
    )

    lesson_id: Mapped[UUID] = mapped_column(ForeignKey("lessons.id", ondelete="CASCADE"))
    content_version: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(24), server_default=text("'pending'"))
    reviewer_id: Mapped[UUID | None] = mapped_column(ForeignKey("users.id"))
    notes: Mapped[str] = mapped_column(Text, server_default=text("''"))


class CodeDictionaryOverride(PKMixin, TimestampMixin, Base):
    """코드 미니 사전 항목 오버라이드(2026-07-09) — 관리자 인라인 편집분.

    정적 사전(frontend lib/code-dictionary)이 시드/폴백이고, 이 테이블의 doc이
    같은 키를 덮어쓴다. dict_key = "entry:{canonical}"(예: entry:numpy.array)
    또는 "param:{name}"(예: param:axis). git dual-write 대상:
    {content_dir}/code-dictionary-overrides.json (재시드 무손실).
    """

    __tablename__ = "code_dictionary_overrides"

    dict_key: Mapped[str] = mapped_column(String(200), unique=True, index=True)
    doc: Mapped[Any] = mapped_column(JSONB)
    updated_by: Mapped[UUID | None] = mapped_column(ForeignKey("users.id"))

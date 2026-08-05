# Source of truth: _workspace/contracts/db-schema.sql
from __future__ import annotations

import datetime as dt
from decimal import Decimal
from uuid import UUID

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    ForeignKey,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base, PKMixin, TimestampMixin
from app.domains.curriculum.schemas import STACK_CHECK_SQL


class Enrollment(PKMixin, TimestampMixin, Base):
    __tablename__ = "enrollments"
    __table_args__ = (
        CheckConstraint(
            "status IN ('active','completed','dropped')", name="ck_enrollments_status"
        ),
        UniqueConstraint("user_id", "course_id", name="uq_enrollments_user_id_course_id"),
    )

    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    course_id: Mapped[UUID] = mapped_column(ForeignKey("courses.id", ondelete="CASCADE"))
    status: Mapped[str] = mapped_column(String(20), server_default=text("'active'"))
    enrolled_at: Mapped[dt.datetime] = mapped_column(server_default=func.now())


class Progress(PKMixin, TimestampMixin, Base):
    __tablename__ = "progress"
    __table_args__ = (
        CheckConstraint("status IN ('started','completed')", name="ck_progress_status"),
        UniqueConstraint("user_id", "lesson_id", name="uq_progress_user_id_lesson_id"),
    )

    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    lesson_id: Mapped[UUID] = mapped_column(ForeignKey("lessons.id", ondelete="CASCADE"))
    status: Mapped[str] = mapped_column(String(20), server_default=text("'started'"))
    score: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    last_run_at: Mapped[dt.datetime | None]


class UserCellState(PKMixin, TimestampMixin, Base):
    __tablename__ = "user_cell_state"
    __table_args__ = (
        CheckConstraint(
            STACK_CHECK_SQL,
            name="ck_user_cell_state_stack",
        ),
        CheckConstraint(
            "difficulty IN ('easy','medium','hard')",
            name="ck_user_cell_state_difficulty",
        ),
        CheckConstraint(
            "status IN ('attempted','correct')", name="ck_user_cell_state_status"
        ),
        UniqueConstraint(
            "user_id", "cell_id", "stack", "difficulty",
            name="uq_user_cell_state_user_id_cell_id_stack_difficulty",
        ),
    )

    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    cell_id: Mapped[UUID] = mapped_column(ForeignKey("cells.id", ondelete="CASCADE"))
    stack: Mapped[str] = mapped_column(String(24))
    difficulty: Mapped[str] = mapped_column(String(10))
    status: Mapped[str] = mapped_column(String(20), server_default=text("'correct'"))
    attempts: Mapped[int] = mapped_column(Integer, server_default=text("1"))
    correct_at: Mapped[dt.datetime | None]
    last_run_at: Mapped[dt.datetime] = mapped_column(server_default=func.now())


class UserSectionState(PKMixin, TimestampMixin, Base):
    """섹션 단위 진도(세부 목차 페이지, 0007) — studying→completed 업그레이드 전용."""

    __tablename__ = "user_section_states"
    __table_args__ = (
        CheckConstraint(
            "status IN ('studying','completed')", name="ck_user_section_states_status"
        ),
        UniqueConstraint(
            "user_id", "lesson_id", "section_id",
            name="uq_user_section_states_user_id_lesson_id_section_id",
        ),
    )

    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    lesson_id: Mapped[UUID] = mapped_column(ForeignKey("lessons.id", ondelete="CASCADE"))
    section_id: Mapped[str] = mapped_column(String(80))
    status: Mapped[str] = mapped_column(String(20), server_default=text("'studying'"))


class UserSectionQuiz(PKMixin, TimestampMixin, Base):
    """절별 점검 문제 성적(0025) — 커리큘럼 진행 도트의 노랑/초록을 가른다.

    `UserSectionState`가 "열어 봤는가"라면 이쪽은 "소화했는가"다. 둘을 한 테이블에
    합치지 않은 이유는 강등 규칙이 반대이기 때문이다 — 열람은 완료를 되돌리지 않지만,
    성적은 다시 풀어 더 잘하면 갱신돼야 한다.
    """

    __tablename__ = "user_section_quiz"
    __table_args__ = (
        CheckConstraint("total > 0", name="ck_user_section_quiz_total"),
        CheckConstraint(
            "correct >= 0 AND correct <= total", name="ck_user_section_quiz_correct"
        ),
        UniqueConstraint(
            "user_id", "lesson_id", "section_id",
            name="uq_user_section_quiz_user_id_lesson_id_section_id",
        ),
    )

    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    lesson_id: Mapped[UUID] = mapped_column(ForeignKey("lessons.id", ondelete="CASCADE"))
    section_id: Mapped[str] = mapped_column(String(80))
    total: Mapped[int] = mapped_column(Integer)
    correct: Mapped[int] = mapped_column(Integer)
    attempts: Mapped[int] = mapped_column(Integer, server_default=text("1"))


class RetentionMetric(PKMixin, TimestampMixin, Base):
    __tablename__ = "retention_metrics"
    __table_args__ = (
        CheckConstraint(
            "max_difficulty_depth IN ('easy','medium','hard')",
            name="ck_retention_metrics_max_difficulty_depth",
        ),
        UniqueConstraint(
            "user_id", "metric_date", name="uq_retention_metrics_user_id_metric_date"
        ),
    )

    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    metric_date: Mapped[dt.date] = mapped_column(Date)
    visited: Mapped[bool] = mapped_column(Boolean, server_default=text("true"))
    max_difficulty_depth: Mapped[str | None] = mapped_column(String(10))

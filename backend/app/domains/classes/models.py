# Source of truth: _workspace/contracts/db-schema.sql
from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from sqlalchemy import (
    ForeignKey,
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


class Class(PKMixin, TimestampMixin, Base):
    __tablename__ = "classes"

    instructor_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    name: Mapped[str] = mapped_column(String(160))
    join_code: Mapped[str | None] = mapped_column(String(20), unique=True)
    deleted_at: Mapped[datetime | None]


class ClassMember(PKMixin, Base):
    __tablename__ = "class_members"
    __table_args__ = (
        UniqueConstraint("class_id", "user_id", name="uq_class_members_class_id_user_id"),
    )

    class_id: Mapped[UUID] = mapped_column(ForeignKey("classes.id", ondelete="CASCADE"))
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class Assignment(PKMixin, TimestampMixin, Base):
    __tablename__ = "assignments"

    class_id: Mapped[UUID] = mapped_column(ForeignKey("classes.id", ondelete="CASCADE"))
    lesson_id: Mapped[UUID] = mapped_column(ForeignKey("lessons.id"))
    title: Mapped[str] = mapped_column(String(200))
    due_at: Mapped[datetime | None]


class Submission(PKMixin, TimestampMixin, Base):
    __tablename__ = "submissions"
    __table_args__ = (
        UniqueConstraint(
            "assignment_id", "user_id", name="uq_submissions_assignment_id_user_id"
        ),
    )

    assignment_id: Mapped[UUID] = mapped_column(
        ForeignKey("assignments.id", ondelete="CASCADE")
    )
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    payload: Mapped[Any] = mapped_column(JSONB, server_default=text("'{}'::jsonb"))
    submitted_at: Mapped[datetime] = mapped_column(server_default=func.now())


class Grade(PKMixin, TimestampMixin, Base):
    __tablename__ = "grades"

    submission_id: Mapped[UUID] = mapped_column(
        ForeignKey("submissions.id", ondelete="CASCADE"), unique=True
    )
    grader_id: Mapped[UUID | None] = mapped_column(ForeignKey("users.id"))
    score: Mapped[Decimal] = mapped_column(Numeric(5, 2))
    feedback: Mapped[str] = mapped_column(Text, server_default=text("''"))
    graded_at: Mapped[datetime] = mapped_column(server_default=func.now())

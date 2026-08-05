# Source of truth: _workspace/contracts/db-schema.sql
from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, CheckConstraint, SmallInteger, String, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base, PKMixin, TimestampMixin

if TYPE_CHECKING:
    from app.domains.auth.models import AuthIdentity, AuthSession


class User(PKMixin, TimestampMixin, Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint(
            "role IN ('learner','instructor','org_admin','super_admin')",
            name="ck_users_role",
        ),
        CheckConstraint("status IN ('active','suspended')", name="ck_users_status"),
        # 가입 온보딩 프로필(F-AUTH-003, 복원 2026-08-05).
        # 대학생이면 대학·학과·학년이 모두 있어야 하고, 아니면 모두 비어야 한다 —
        # 애플리케이션 검증만 두면 어느 쪽도 아닌 반쪽 데이터가 쌓여 통계가 망가진다.
        CheckConstraint("academic_year BETWEEN 1 AND 6", name="ck_users_academic_year"),
        CheckConstraint(
            """
            (is_university_student IS TRUE
              AND university IS NOT NULL AND length(btrim(university)) > 0
              AND major IS NOT NULL AND length(btrim(major)) > 0
              AND academic_year IS NOT NULL)
            OR
            (is_university_student IS NOT TRUE
              AND university IS NULL AND major IS NULL AND academic_year IS NULL)
            """,
            name="ck_users_student_profile",
        ),
        CheckConstraint(
            """
            onboarding_completed_at IS NULL
            OR (is_worker IS NOT NULL AND is_university_student IS NOT NULL)
            """,
            name="ck_users_onboarding_complete",
        ),
    )

    email: Mapped[str] = mapped_column(String(255), unique=True)
    name: Mapped[str] = mapped_column(String(120), server_default=text("''"))
    role: Mapped[str] = mapped_column(String(20), server_default=text("'learner'"))
    status: Mapped[str] = mapped_column(String(20), server_default=text("'active'"))
    school: Mapped[str | None] = mapped_column(String(120))  # 0003 (F-ACCOUNT-002)
    phone: Mapped[str | None] = mapped_column(String(20))  # 0003 일반 가입 시 수집
    # 0024 가입 온보딩 프로필 — 기존 계정은 전부 NULL(미완료)로 남는다.
    is_worker: Mapped[bool | None] = mapped_column(Boolean)
    is_university_student: Mapped[bool | None] = mapped_column(Boolean)
    university: Mapped[str | None] = mapped_column(String(160))
    major: Mapped[str | None] = mapped_column(String(160))
    academic_year: Mapped[int | None] = mapped_column(SmallInteger)
    onboarding_completed_at: Mapped[datetime | None]
    email_notifications: Mapped[bool] = mapped_column(Boolean, server_default=text("true"))
    marketing_opt_in: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))
    deleted_at: Mapped[datetime | None]

    identities: Mapped[list[AuthIdentity]] = relationship(back_populates="user")
    sessions: Mapped[list[AuthSession]] = relationship(back_populates="user")

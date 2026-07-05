# Source of truth: _workspace/contracts/db-schema.sql
from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, CheckConstraint, String, text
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
    )

    email: Mapped[str] = mapped_column(String(255), unique=True)
    name: Mapped[str] = mapped_column(String(120), server_default=text("''"))
    role: Mapped[str] = mapped_column(String(20), server_default=text("'learner'"))
    status: Mapped[str] = mapped_column(String(20), server_default=text("'active'"))
    school: Mapped[str | None] = mapped_column(String(120))  # 0003 (F-ACCOUNT-002)
    phone: Mapped[str | None] = mapped_column(String(20))  # 0003 일반 가입 시 수집
    email_notifications: Mapped[bool] = mapped_column(Boolean, server_default=text("true"))
    marketing_opt_in: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))
    deleted_at: Mapped[datetime | None]

    identities: Mapped[list[AuthIdentity]] = relationship(back_populates="user")
    sessions: Mapped[list[AuthSession]] = relationship(back_populates="user")

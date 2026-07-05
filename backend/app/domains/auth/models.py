# Source of truth: _workspace/contracts/db-schema.sql
from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import ForeignKey, Index, String, UniqueConstraint, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base, PKMixin, TimestampMixin

if TYPE_CHECKING:
    from app.domains.users.models import User


class AuthIdentity(PKMixin, TimestampMixin, Base):
    __tablename__ = "auth_identities"
    __table_args__ = (
        UniqueConstraint("user_id", "provider", name="uq_auth_identities_user_id_provider"),
    )

    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    provider: Mapped[str] = mapped_column(String(30), server_default=text("'password'"))
    provider_subject: Mapped[str | None] = mapped_column(String(255))
    password_hash: Mapped[str | None] = mapped_column(String(255))
    refresh_token_hash: Mapped[str | None] = mapped_column(String(255))
    refresh_expires_at: Mapped[datetime | None]

    user: Mapped[User] = relationship(back_populates="identities")


class AuthSession(PKMixin, TimestampMixin, Base):
    __tablename__ = "sessions"
    __table_args__ = (Index("ix_sessions_user", "user_id"),)

    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    refresh_jti: Mapped[str] = mapped_column(String(64), unique=True)
    # sha256(불투명 refresh) — 세션 단위 회전·다중 기기 (0002). auth_identities의 동명 컬럼은 사용 중단.
    refresh_token_hash: Mapped[str | None] = mapped_column(String(255))
    expires_at: Mapped[datetime]
    revoked_at: Mapped[datetime | None]

    user: Mapped[User] = relationship(back_populates="sessions")

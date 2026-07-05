# Source of truth: _workspace/contracts/db-schema.sql
from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Index,
    Integer,
    String,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base, PKMixin, TimestampMixin


class Plan(PKMixin, TimestampMixin, Base):
    __tablename__ = "plans"
    __table_args__ = (
        CheckConstraint("period IN ('month','year')", name="ck_plans_period"),
        CheckConstraint("status IN ('active','retired')", name="ck_plans_status"),
    )

    code: Mapped[str] = mapped_column(String(40), unique=True)
    name: Mapped[str] = mapped_column(String(120))
    price_krw: Mapped[int] = mapped_column(Integer, server_default=text("0"))
    period: Mapped[str] = mapped_column(String(10), server_default=text("'month'"))
    status: Mapped[str] = mapped_column(String(20), server_default=text("'active'"))


class Subscription(PKMixin, TimestampMixin, Base):
    __tablename__ = "subscriptions"
    __table_args__ = (
        CheckConstraint(
            "status IN ('active','past_due','canceled','expired')",
            name="ck_subscriptions_status",
        ),
        Index("ix_subscriptions_user", "user_id"),
    )

    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    plan_id: Mapped[UUID] = mapped_column(ForeignKey("plans.id"))
    status: Mapped[str] = mapped_column(String(20), server_default=text("'active'"))
    current_period_start: Mapped[datetime | None]
    current_period_end: Mapped[datetime | None]
    pg_ref: Mapped[str | None] = mapped_column(String(255))


class Payment(PKMixin, TimestampMixin, Base):
    __tablename__ = "payments"
    __table_args__ = (
        CheckConstraint(
            "status IN ('pending','paid','failed','refunded')",
            name="ck_payments_status",
        ),
    )

    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    subscription_id: Mapped[UUID | None] = mapped_column(ForeignKey("subscriptions.id"))
    amount: Mapped[int] = mapped_column(Integer)
    currency: Mapped[str] = mapped_column(String(3), server_default=text("'KRW'"))
    status: Mapped[str] = mapped_column(String(20), server_default=text("'pending'"))
    pg_ref: Mapped[str | None] = mapped_column(String(255))
    paid_at: Mapped[datetime | None]


class WebhookEvent(PKMixin, Base):
    __tablename__ = "webhook_events"
    __table_args__ = (
        UniqueConstraint("provider", "event_id", name="uq_webhook_events_provider_event_id"),
    )

    provider: Mapped[str] = mapped_column(String(30))
    event_id: Mapped[str] = mapped_column(String(255))
    payload: Mapped[Any] = mapped_column(JSONB, server_default=text("'{}'::jsonb"))
    processed_at: Mapped[datetime | None]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

# Source of truth: _workspace/contracts/db-schema.sql (0010 — F-DIAG-001)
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
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base, PKMixin, TimestampMixin

ITEM_TYPES = (
    "math_model_link",
    "code_reading",
    "data_eval_judgment",
    "ai_code_verification",
    "next_prompt_choice",
    "pipeline_judgment",
)

FUNNEL_EVENT_TYPES = (
    "diag_start",
    "diag_complete",
    "signup",
    "recommended_chapter_start",
    "roadmap_visit",
    "chapter_complete",
    "pro_cta_click",
    "payment",
)


class DiagnosticItem(PKMixin, TimestampMixin, Base):
    """assessment.v1 문항 적재(진단 뱅크 + 레슨 퀴즈 겸용 — usage로 구분)."""

    __tablename__ = "diagnostic_items"
    __table_args__ = (
        CheckConstraint(
            "item_type IN ('math_model_link','code_reading','data_eval_judgment',"
            "'ai_code_verification','next_prompt_choice','pipeline_judgment',"
            "'concept_check')",
            name="ck_diagnostic_items_item_type",
        ),
        CheckConstraint(
            "difficulty IN ('easy','medium','hard')", name="ck_diagnostic_items_difficulty"
        ),
        CheckConstraint(
            "answer_format IN ('single_choice','multi_choice','block_placement','true_false')",
            name="ck_diagnostic_items_answer_format",
        ),
        CheckConstraint(
            "status IN ('draft','in_review','approved','published')",
            name="ck_diagnostic_items_status",
        ),
        # 레슨 퀴즈는 섹션 말미에 붙는 것이 존재 이유다 — 바인딩 없는 lesson_quiz는
        # 어느 화면에도 나갈 수 없으므로 저장 자체를 막는다(계약 §4 · seed 게이트 G20).
        CheckConstraint(
            "NOT (usage @> '[\"lesson_quiz\"]'::jsonb) OR bound_section IS NOT NULL",
            name="ck_diagnostic_items_lesson_quiz_binding",
        ),
        Index("ix_diagnostic_items_status_type", "status", "item_type"),
        Index("ix_diagnostic_items_lesson_section", "binds_lesson", "bound_section"),
        # 진단 출제 풀 조회 축(F-DIAG-002 §8.7.2) — 과목 × 서빙 상태 × 답안 형식.
        Index("ix_diagnostic_items_subject_pool", "subject", "status", "answer_format"),
    )

    item_key: Mapped[str] = mapped_column(String(120), unique=True)  # assessment.v1 items[].id
    usage: Mapped[Any] = mapped_column(JSONB, server_default=text("'[\"diagnostic\"]'"))
    # 진단 과목(math|ml|dl|llm|mlops) — 시드가 binds_lesson·concept_tags 접두사에서 산출.
    subject: Mapped[str | None] = mapped_column(String(20))
    item_type: Mapped[str] = mapped_column(String(40))
    difficulty: Mapped[str] = mapped_column(String(10))
    concept_tags: Mapped[Any] = mapped_column(JSONB)  # ["{track}.{concept-slug}", ...] 1개+
    gap_tag: Mapped[str | None] = mapped_column(String(80))  # 뱅크 gap_tag 문안("행렬곱 shape" 등)
    binds_lesson: Mapped[str | None] = mapped_column(String(120))
    # lesson_quiz 전용 — concept.json sections[].id. seed가 실존을 검증한다(G20).
    bound_section: Mapped[str | None] = mapped_column(String(120))
    stem_md: Mapped[str] = mapped_column(Text)
    stimulus: Mapped[Any | None] = mapped_column(JSONB)  # {code, language, intentional_error?}
    answer_format: Mapped[str] = mapped_column(String(20))
    options: Mapped[Any | None] = mapped_column(JSONB)  # [{id, body_md, correct, explanation_md}]
    block_placement: Mapped[Any | None] = mapped_column(JSONB)  # MVP 뱅크 미사용
    explanation_md: Mapped[str | None] = mapped_column(Text)  # 종합 해설(결과에서만 노출)
    hint_md: Mapped[str | None] = mapped_column(Text)  # 선택 — 있을 때만 모달에 힌트 버튼
    viz_ref: Mapped[str | None] = mapped_column(String(120))  # 선택 — 섹션 시각자료 재사용
    status: Mapped[str] = mapped_column(String(20), server_default=text("'draft'"))
    content_version: Mapped[int] = mapped_column(Integer, server_default=text("1"))


class DiagnosticSession(PKMixin, TimestampMixin, Base):
    __tablename__ = "diagnostic_sessions"
    __table_args__ = (
        CheckConstraint(
            "status IN ('active','completed')", name="ck_diagnostic_sessions_status"
        ),
        Index("ix_diagnostic_sessions_user", "user_id", "status"),
        Index("ix_diagnostic_sessions_user_completed", "user_id", "completed_at"),
    )

    user_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE")
    )  # NULL = 익명(claim 전)
    anon_token_hash: Mapped[str | None] = mapped_column(String(64), unique=True)
    bank_slug: Mapped[str] = mapped_column(String(80), server_default=text("'diag-core-v1'"))
    # 진단 모드(F-DIAG-002 §8.7.2) — "full" 또는 과목 key. 이력 목록 표기의 근거.
    scope: Mapped[str] = mapped_column(String(20), server_default=text("'full'"))
    item_count: Mapped[int | None] = mapped_column(Integer)  # 실제 출제 수
    item_ids: Mapped[Any] = mapped_column(JSONB)  # [diagnostic_items.id ...] 출제 순서 고정
    status: Mapped[str] = mapped_column(String(20), server_default=text("'active'"))
    result: Mapped[Any | None] = mapped_column(JSONB)  # 채점 결과 통저장(결과 페이지 단일 read)
    started_at: Mapped[datetime] = mapped_column(server_default=func.now())
    completed_at: Mapped[datetime | None]
    claimed_at: Mapped[datetime | None]


class DiagnosticResponse(PKMixin, Base):
    """문항별 응답(문항 분석 — 오답률·변별도). created/updated 없음(계약 DDL 그대로)."""

    __tablename__ = "diagnostic_responses"
    __table_args__ = (
        UniqueConstraint("session_id", "item_id", name="uq_diagnostic_responses_session_item"),
    )

    session_id: Mapped[UUID] = mapped_column(
        ForeignKey("diagnostic_sessions.id", ondelete="CASCADE")
    )
    item_id: Mapped[UUID] = mapped_column(ForeignKey("diagnostic_items.id", ondelete="CASCADE"))
    chosen_option_id: Mapped[str] = mapped_column(String(20))
    is_correct: Mapped[bool] = mapped_column(Boolean)
    answered_at: Mapped[datetime] = mapped_column(server_default=func.now())


class FunnelEvent(PKMixin, Base):
    """퍼널 지표 근간 — session_id는 FK 아님(이벤트는 세션 삭제와 독립 보존)."""

    __tablename__ = "funnel_events"
    __table_args__ = (
        CheckConstraint(
            "event_type IN ('diag_start','diag_complete','signup','recommended_chapter_start',"
            "'roadmap_visit','chapter_complete','pro_cta_click','payment')",
            name="ck_funnel_events_event_type",
        ),
        Index("ix_funnel_events_type_time", "event_type", "created_at"),
        Index("ix_funnel_events_user", "user_id"),
    )

    event_type: Mapped[str] = mapped_column(String(40))
    user_id: Mapped[UUID | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    anon_id: Mapped[str | None] = mapped_column(String(64))
    session_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True))
    properties: Mapped[Any] = mapped_column(JSONB, server_default=text("'{}'"))
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

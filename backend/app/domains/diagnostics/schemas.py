"""F-DIAG-001 진단 스키마 — 정본: shared-types.md 진단 타입 · api-spec §8.3.

리댁션 원칙: 세션 시작 응답 옵션(`RedactedOption`)에는 correct·explanation_md
**필드 자체가 없다**(exclude가 아니라 모델에 미정의) — 해설은 result.review에서만 노출.
"""

from __future__ import annotations

from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, Field, model_serializer

DiagnosticItemType = Literal[
    "math_model_link",
    "code_reading",
    "data_eval_judgment",
    "ai_code_verification",
    "next_prompt_choice",
    "pipeline_judgment",
]

FunnelEventType = Literal[
    "diag_start",
    "diag_complete",
    "signup",
    "recommended_chapter_start",
    "roadmap_visit",
    "chapter_complete",
    "pro_cta_click",
    "payment",
]

Difficulty = Literal["easy", "medium", "hard"]


# ---- 세션 시작 ----

class StartSessionIn(BaseModel):
    bank: str = "diag-core-v1"


class StimulusOut(BaseModel):
    code: str
    language: str
    intentional_error: bool | None = None

    @model_serializer
    def _ser(self) -> dict:
        # shared-types: intentional_error?는 optional — 부재 시 null 대신 키 생략
        doc: dict = {"code": self.code, "language": self.language}
        if self.intentional_error is not None:
            doc["intentional_error"] = self.intentional_error
        return doc


class RedactedOption(BaseModel):
    """세션 시작 응답 옵션 — correct·explanation_md 필드가 존재하지 않는다."""

    id: str
    body_md: str


class DiagnosisItemOut(BaseModel):
    id: str  # diagnostic_items.id(UUID) — answers.item_id로 회신
    item_key: str  # assessment.v1 items[].id
    item_type: DiagnosticItemType
    difficulty: Difficulty
    stem_md: str
    stimulus: StimulusOut | None
    options: list[RedactedOption]


class DiagnosisSessionOut(BaseModel):
    session_id: str
    anon_token: str | None  # 비로그인만 1회 발급 — 로그인 세션은 null
    items: list[DiagnosisItemOut]


# ---- 제출 ----

class DiagnosisAnswer(BaseModel):
    item_id: str
    option_id: str


class SubmitAnswersIn(BaseModel):
    answers: list[DiagnosisAnswer]


# ---- 결과 (result shape — 제출/조회/claim 공통) ----

class DiagnosisAreaScore(BaseModel):
    item_type: DiagnosticItemType
    label: str  # 한글 영역명(서버 제공)
    correct: int
    total: int
    pct: int


class ChosenOptionOut(BaseModel):
    id: str
    body_md: str
    explanation_md: str  # 오답이면 "왜 아닌지"


class LessonRefOut(BaseModel):
    lesson_id: str
    title: str


class DiagnosisReviewItem(BaseModel):
    item_id: str
    item_type: DiagnosticItemType
    stem_md: str
    correct: bool
    chosen_option: ChosenOptionOut
    correct_option: RedactedOption
    explanation_md: str  # 종합 해설
    gap_tag: str | None  # 오답 문항의 concept_tags[0], 정답이면 null
    recommended_lesson: LessonRefOut | None


class RecommendedStartOut(BaseModel):
    lesson_id: str
    title: str
    track: str
    level: str


class DiagnosisResultOut(BaseModel):
    readiness_pct: int
    areas: list[DiagnosisAreaScore]  # 항상 6원소 고정
    review: list[DiagnosisReviewItem]
    recommended_start: RecommendedStartOut | None
    claimed: bool
    completed_at: str


# ---- claim ----

class ClaimIn(BaseModel):
    anon_token: str


# ---- 퍼널 이벤트 ----

class FunnelEventIn(BaseModel):
    event_type: FunnelEventType
    anon_id: str | None = Field(default=None, max_length=64)
    session_id: UUID | None = None  # 진단 세션 연관(FK 아님)
    properties: dict[str, Any] = Field(default_factory=dict)

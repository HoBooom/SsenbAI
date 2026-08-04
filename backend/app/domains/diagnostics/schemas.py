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
    # 개념 이해 확인 — 기존 6종은 전부 엔지니어링 판단형이라 담을 그릇이 없었다
    # (F-QUIZ-001 계약 §2-1).
    "concept_check",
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

ItemStatus = Literal["draft", "in_review", "approved", "published"]

AnswerFormat = Literal[
    "single_choice", "multi_choice", "block_placement", "true_false"
]

AssessmentUsage = Literal["diagnostic", "lesson_quiz"]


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


# ---- 관리 콘솔 (F-CONTENT-001 진단 문항 검수·발행 — api-spec §8.6) ----
# 관리자 뷰 전용 out 모델 — 학습자 리댁션 스키마(RedactedOption 등)와 재사용 금지.
# correct·explanation_md를 그대로 포함한다(검수자는 정답·해설을 봐야 한다).

class AdminOptionOut(BaseModel):
    id: str
    body_md: str
    correct: bool
    explanation_md: str | None = None  # 실뱅크는 전 옵션 보유 — 부재 시 null


class AdminDiagnosticItemOut(BaseModel):
    id: str  # diagnostic_items.id(UUID)
    item_key: str  # assessment.v1 items[].id
    item_type: DiagnosticItemType
    difficulty: Difficulty
    status: ItemStatus
    usage: list[str]
    concept_tags: list[str]
    gap_tag: str | None
    binds_lesson: str | None
    bound_section: str | None  # lesson_quiz — concept.json sections[].id
    stem_md: str
    stimulus: dict[str, Any] | None  # 원본 JSONB 그대로(무손실 관리자 뷰)
    answer_format: AnswerFormat
    options: list[AdminOptionOut]
    explanation_md: str | None  # 종합 해설
    hint_md: str | None
    viz_ref: str | None
    content_version: int
    updated_at: str  # ISO …Z


class AdminItemListOut(BaseModel):
    items: list[AdminDiagnosticItemOut]


# ---- 레슨 퀴즈 (F-QUIZ-001 — 계약 _workspace/contracts/decision-section-quiz.md §5) ----
# 채점이 결정론이고 "문항마다 즉시 정답 공개"가 확정 사양이라 클라이언트가 그대로
# 판정한다 → 진단과 달리 리댁션하지 않는다. 시험이 아니라 학습 점검이므로 정답 노출은
# 위협 모델 밖이다. 성적 반영이 생기면 서버 채점 엔드포인트로 되돌린다(계약 §7).

class QuizOptionOut(BaseModel):
    id: str
    body_md: str
    correct: bool
    explanation_md: str | None = None


class QuizItemOut(BaseModel):
    item_key: str
    item_type: DiagnosticItemType
    difficulty: Difficulty
    answer_format: AnswerFormat
    concept_tags: list[str]
    stem_md: str
    stimulus: dict[str, Any] | None
    options: list[QuizOptionOut]
    explanation_md: str | None
    hint_md: str | None
    viz_ref: str | None


class LessonQuizOut(BaseModel):
    schema_version: Literal["lesson-quiz.v1"] = "lesson-quiz.v1"
    lesson_id: str
    sections: dict[str, list[QuizItemOut]]  # section_id → 문항(item_key 오름차순)


class AdminStatusUpdateIn(BaseModel):
    status: ItemStatus


class AdminStatusUpdateOut(BaseModel):
    item_key: str
    status: ItemStatus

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

DiagnosisScope = str  # "full" | 과목 key — 유효성은 service가 레지스트리로 판정(§8.7.2)

SubjectKey = Literal["math", "ml", "dl", "llm", "mlops"]


class StartSessionIn(BaseModel):
    """F-DIAG-002 — 모드 선택. `bank`은 구 계약 하위호환으로 받되 쓰지 않는다."""

    scope: str = "full"
    length: int = 15
    bank: str | None = None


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


class RedactedSlot(BaseModel):
    """빈칸 — `answer`가 없다. `token`은 masked_solution에서 이 빈칸의 자리 표식이다."""

    id: str
    token: str
    note: str | None = None


class RedactedBlockPlacement(BaseModel):
    """정답을 지운 블록 배치(§8.7.7) — 세션 문항에 실려도 답이 새지 않는다.

    `masked_solution`은 정답 자리를 `token`으로 바꾼 코드이고, `blocks`는 정답 블록과
    오답 블록을 **서버가 섞어** 합친 팔레트다(배열 순서로 정답을 유추할 수 없다).
    """

    masked_solution: str
    slots: list[RedactedSlot]
    blocks: list[str]
    has_distractors: bool


class DiagnosisItemOut(BaseModel):
    id: str  # diagnostic_items.id(UUID) — answers.item_id로 회신
    item_key: str  # assessment.v1 items[].id
    item_type: DiagnosticItemType
    difficulty: Difficulty
    stem_md: str
    stimulus: StimulusOut | None
    answer_format: AnswerFormat
    options: list[RedactedOption]
    block_placement: RedactedBlockPlacement | None = None


class DiagnosisSessionOut(BaseModel):
    session_id: str
    anon_token: str | None  # 비로그인만 1회 발급 — 로그인 세션은 null
    scope: str
    scope_label: str
    item_count: int  # 실제 출제 수(풀 부족 시 요청 length보다 작을 수 있다)
    items: list[DiagnosisItemOut]


# ---- 과목 가용성 (GET /diagnostics/subjects — §8.7.5) ----

class SubjectInfoOut(BaseModel):
    subject: SubjectKey
    label: str
    detail_enabled: bool  # = MVP 학습 가능 교과목
    available: int
    lengths: list[int]  # 풀이 감당하는 길이만 — 그 외 버튼은 프론트에서 비활성


class FullScopeInfoOut(BaseModel):
    available: int
    lengths: list[int]


class DiagnosisSubjectsOut(BaseModel):
    subjects: list[SubjectInfoOut]
    full: FullScopeInfoOut


# ---- 제출 ----

class DiagnosisAnswer(BaseModel):
    """선택형은 `option_id`, 블록 배치는 `slot_values`(슬롯 id → 배치한 블록) — §8.7.7."""

    item_id: str
    option_id: str | None = None
    slot_values: dict[str, str] | None = None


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
    """고른 보기. 잠금 세션의 오답 문항은 explanation_md가 **없다**(§8.7.4 리댁션)."""

    id: str
    body_md: str
    explanation_md: str | None = None  # 오답이면 "왜 아닌지"

    @model_serializer
    def _ser(self) -> dict:
        doc: dict = {"id": self.id, "body_md": self.body_md}
        if self.explanation_md is not None:
            doc["explanation_md"] = self.explanation_md
        return doc


class LessonRefOut(BaseModel):
    lesson_id: str
    title: str


class BlockSlotReviewOut(BaseModel):
    """슬롯별 채점 — 잠금 시 `answer`·`note`는 빠진다(정답이므로)."""

    slot_id: str
    placed: str | None
    correct: bool
    answer: str | None = None
    note: str | None = None

    @model_serializer
    def _ser(self) -> dict:
        doc: dict = {"slot_id": self.slot_id, "placed": self.placed, "correct": self.correct}
        if self.answer is not None:
            doc["answer"] = self.answer
        if self.note is not None:
            doc["note"] = self.note
        return doc


class BlockReviewOut(BaseModel):
    """블록 배치 문항의 리뷰. `solution`은 잠금 시 null(완성 코드 = 정답)."""

    slots: list[BlockSlotReviewOut]
    solution: str | None = None
    static_output: str | None = None


class DiagnosisReviewItem(BaseModel):
    item_id: str
    item_type: DiagnosticItemType
    answer_format: AnswerFormat = "single_choice"
    stem_md: str
    correct: bool
    chosen_option: ChosenOptionOut
    block_review: BlockReviewOut | None = None
    # 잠금(비귀속) 세션의 오답 문항은 서버가 지운다 — 필드 자체가 빠진다(§8.7.4).
    correct_option: RedactedOption | None = None
    explanation_md: str | None = None  # 종합 해설
    gap_tag: str | None  # 오답 문항의 concept_tags[0], 정답이면 null
    recommended_lesson: LessonRefOut | None

    @model_serializer
    def _ser(self) -> dict:
        doc: dict = {
            "item_id": self.item_id,
            "item_type": self.item_type,
            "answer_format": self.answer_format,
            "stem_md": self.stem_md,
            "correct": self.correct,
            "chosen_option": self.chosen_option.model_dump(),
            "block_review": self.block_review.model_dump() if self.block_review else None,
            "gap_tag": self.gap_tag,
            "recommended_lesson": (
                self.recommended_lesson.model_dump() if self.recommended_lesson else None
            ),
        }
        # 잠긴 필드는 null이 아니라 **부재**로 나간다 — 프론트가 모자이크 분기의 근거로 쓴다.
        if self.correct_option is not None:
            doc["correct_option"] = self.correct_option.model_dump()
        if self.explanation_md is not None:
            doc["explanation_md"] = self.explanation_md
        return doc


class RecommendedStartOut(BaseModel):
    lesson_id: str
    title: str
    track: str
    level: str


# ---- F-DIAG-002 결과 확장 (api-spec §8.7.3) ----

class DiagnosisSubjectScoreOut(BaseModel):
    subject: SubjectKey
    label: str
    correct: int
    total: int
    pct: int


class DiagnosisGroupScoreOut(BaseModel):
    """장(레슨) 단위 강·약점 묶음. 레슨이 없는 과목은 과목 자체가 한 묶음이다."""

    key: str
    label: str
    subject: SubjectKey
    correct: int
    total: int
    pct: int


class DiagnosisRoadmapStepOut(BaseModel):
    step: int
    lesson_id: str | None  # null = 학습 콘텐츠 미저작(프론트 /curriculum 폴백)
    title: str
    track: str | None
    subject: SubjectKey
    level: str | None
    wrong_count: int
    gap_tags: list[str]
    reason: str


class LockedCountsOut(BaseModel):
    explanations: int
    roadmap_steps: int


class DiagnosisResultOut(BaseModel):
    readiness_pct: int
    areas: list[DiagnosisAreaScore]  # 항상 6원소 고정
    review: list[DiagnosisReviewItem]
    recommended_start: RecommendedStartOut | None
    claimed: bool
    completed_at: str
    # ---- F-DIAG-002 확장 ----
    scope: str
    scope_label: str
    item_count: int
    subjects: list[DiagnosisSubjectScoreOut]
    strengths: list[DiagnosisGroupScoreOut]
    weaknesses: list[DiagnosisGroupScoreOut]
    roadmap: list[DiagnosisRoadmapStepOut]  # 잠금 시 []
    locked: bool
    locked_fields: list[str]
    locked_counts: LockedCountsOut


# ---- 계정별 진단 이력 (GET /me/diagnoses — §8.7.5) ----

class WeakestSubjectOut(BaseModel):
    subject: SubjectKey
    label: str
    pct: int


class DiagnosisHistoryItemOut(BaseModel):
    session_id: str
    scope: str
    scope_label: str
    item_count: int
    readiness_pct: int
    weakest_subject: WeakestSubjectOut | None
    completed_at: str | None


class DiagnosisHistoryOut(BaseModel):
    items: list[DiagnosisHistoryItemOut]
    total: int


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
    # 블록 배치 문항의 코드·슬롯·팔레트(2026-08-06 누락 수정).
    #
    # 진단(diagnosis)에서는 정답을 가려 내보내지만(_redact_block_placement) 절 점검은
    # **브라우저가 직접 채점**한다 — 고른 즉시 정오와 해설을 띄우는 것이 확정 사양이고,
    # 선택지 문항도 이미 `correct`를 그대로 실어 보낸다. 여기만 payload를 빼면 문항이
    # 지문만 뜬 채 답할 수단이 없어 **퀴즈 자체가 진행되지 않는다**(실제로 그랬다).
    block_placement: dict[str, Any] | None = None
    explanation_md: str | None
    hint_md: str | None
    viz_ref: str | None


class LessonQuizOut(BaseModel):
    schema_version: Literal["lesson-quiz.v1"] = "lesson-quiz.v1"
    lesson_id: str
    sections: dict[str, list[QuizItemOut]]  # section_id → 문항(item_key 오름차순)
    # 비로그인이라 잠긴 절의 문항이 빠졌음을 알린다(2026-08-06). 이 필드가 없으면
    # 프론트가 "문항이 아직 없는 절"과 "로그인해야 보이는 절"을 구분하지 못한다.
    locked: bool = False


class AdminStatusUpdateIn(BaseModel):
    status: ItemStatus


class AdminStatusUpdateOut(BaseModel):
    item_key: str
    status: ItemStatus

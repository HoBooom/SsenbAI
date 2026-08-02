"""F-LEARN-001 응답 스키마 — 정본: frontend/src/lib/types.ts (shared-types.md 대응표).

문서형 응답(curriculum/lesson/news)은 service가 dict로 재조립해 반환하고,
이 스키마들은 계약 검증(시드 왕복 검증·테스트)에 사용한다.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any, Literal, get_args
from urllib.parse import urlparse

from pydantic import BaseModel, ConfigDict, Field, model_validator

ContentStatus = Literal["draft", "in_review", "approved", "published"]
NEWS_ALLOWED_TAGS = {
    "AI 기술",
    "AI 사회",
    "GitHub",
    "LLM",
    "에이전트",
    "멀티모달",
    "생성형 AI",
    "오픈소스",
    "연구",
    "산업",
    "정책·규제",
    "보안",
    "로보틱스",
    "인프라",
}

# 등록 스택 enum — content-schema §4.0. 이 목록이 backend 단일 진실 원천이며
# frontend `Stack` 타입 · engine `Stack` Literal · DB CHECK와 문자열 집합이 정확히 일치해야 한다.
Stack = Literal[
    "python",
    "numpy",
    "pandas",
    "sql",
    "matplotlib",
    "seaborn",
    "sklearn",
    "xgboost",
    "pytorch",
    "torchvision",
    "transformers",
    "openai_compat_api",
    "diffusers",
    "gymnasium",
    "dockerfile",
    "yaml",
    "cli",
    "onnx",
    "cpp",
    # 보존 전용 — 신규 저작 금지(content-schema §4.0). archived_implementations[]에만 올 수 있으며
    # implementations[]에 오면 시드가 반려한다(_assert_stacks). enum에는 등록되어 있으므로
    # DB CHECK·Pydantic·경계면 4곳의 문자열 집합은 예외 없이 일치한다.
    "tensorflow",
]
STACKS: tuple[str, ...] = get_args(Stack)

# 보존 전용 스택 — 기존 저작분 보존만 허용하고 신규 렌더·검증 경로 진입은 금지.
PRESERVED_ONLY_STACKS: frozenset[str] = frozenset({"tensorflow"})

# DB CHECK 본문은 위 Literal에서 파생 — 목록이 두 곳에 존재하지 않게 한다(§6.4 경계면 일치).
STACK_CHECK_SQL = "stack IN (" + ",".join(f"'{s}'" for s in STACKS) + ")"

# practice = 실무(기본) / scratch = 원리
ImplementationRole = Literal["practice", "scratch"]
IMPLEMENTATION_ROLES: tuple[str, ...] = get_args(ImplementationRole)

Difficulty = Literal["easy", "medium", "hard"]


class LessonRefDoc(BaseModel):
    slug: str
    title: str
    is_model_lesson: bool
    prerequisites: list[str]
    status: ContentStatus
    description: str | None = None  # 빈 값이면 응답에서 키 생략(픽스처 동형)


class LevelDoc(BaseModel):
    level: str
    title: str
    lessons: list[LessonRefDoc]


class TrackDoc(BaseModel):
    id: str
    title: str
    levels: list[LevelDoc]


class CurriculumDoc(BaseModel):
    schema_version: str
    tracks: list[TrackDoc]


class RelatedLessonRefDoc(BaseModel):
    lesson_id: str  # "{track}.{slug}" 정규형 — 저작 콘텐츠가 실재하는 레슨만(content-schema §2)
    note: str | None = None  # 드롭다운 한 줄 이유(선택)


class LessonMetadataDoc(BaseModel):
    track: str
    level: str
    title: str
    slug: str
    prerequisites: list[str]
    related_lessons: list[RelatedLessonRefDoc] | None = None  # 0014 — 부재 시 키 생략
    tags: list[str]
    is_model_lesson: bool
    content_version: int
    status: ContentStatus
    updated_at: str | None = None  # 0008 — 낙관적 잠금 토큰(편집자에게만 노출, 부재 시 키 생략)


class LessonDoc(BaseModel):
    schema_version: str
    lesson_id: str
    metadata: LessonMetadataDoc
    manifest: dict[str, str]


class NewsItemDoc(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    week_start: str
    rank: int = Field(ge=1, le=10)
    tags: list[str] = Field(min_length=1, max_length=4)
    title: str
    tldr: tuple[str, ...] = Field(min_length=3, max_length=5)
    source_name: str
    original_url: str
    source_published_at: str

    @model_validator(mode="after")
    def validate_news_invariants(self) -> "NewsItemDoc":
        if not self.id.strip() or not self.title.strip() or not self.source_name.strip():
            raise ValueError("id, title, source_name은 비어 있을 수 없습니다")
        if len(set(self.tags)) != len(self.tags) or any(not tag.strip() for tag in self.tags):
            raise ValueError("tags는 비어 있지 않은 고유 문자열이어야 합니다")
        unknown_tags = set(self.tags) - NEWS_ALLOWED_TAGS
        if unknown_tags:
            raise ValueError(f"허용되지 않은 news tag: {sorted(unknown_tags)}")
        if any(not line.strip() for line in self.tldr):
            raise ValueError("tldr 각 항목은 비어 있을 수 없습니다")
        if any(len(line) > 120 for line in self.tldr):
            raise ValueError("tldr 각 항목은 120자 이하여야 합니다")
        parsed_url = urlparse(self.original_url)
        if parsed_url.scheme != "https" or not parsed_url.netloc:
            raise ValueError("original_url은 절대 HTTPS URL이어야 합니다")
        try:
            week_start = date.fromisoformat(self.week_start)
            published_at = date.fromisoformat(self.source_published_at)
        except ValueError as exc:
            raise ValueError("week_start와 source_published_at은 YYYY-MM-DD여야 합니다") from exc
        if week_start.weekday() != 0:
            raise ValueError("week_start는 월요일이어야 합니다")
        if not week_start <= published_at <= week_start + timedelta(days=6):
            raise ValueError("source_published_at은 해당 주차 안에 있어야 합니다")
        return self


class NewsDoc(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: Literal["news.v2"]
    items: list[NewsItemDoc]

    @model_validator(mode="after")
    def validate_news_uniqueness(self) -> "NewsDoc":
        ids = [item.id for item in self.items]
        urls = [item.original_url for item in self.items]
        week_ranks = [(item.week_start, item.rank) for item in self.items]
        if len(ids) != len(set(ids)):
            raise ValueError("news id는 고유해야 합니다")
        if len(urls) != len(set(urls)):
            raise ValueError("original_url은 고유해야 합니다")
        if len(week_ranks) != len(set(week_ranks)):
            raise ValueError("week_start와 rank 조합은 고유해야 합니다")
        return self


# ---------- 콘텐츠 인라인 편집 (F-CONTENT-001 §7, shared-types.md) ----------


class ConceptEditRequest(BaseModel):
    concept: dict[str, Any]  # concept.v1 전체 문서(구조 단언은 service.validate_concept)
    expected_updated_at: str | None = None  # 선택 — 낙관적 잠금(advisory)


class ConceptEditResponse(BaseModel):
    lesson_id: str
    status: ContentStatus  # 편집으로 불변(draft|in_review)
    content_version: int  # 편집은 미증분 — 발행 시에만 ++
    updated_at: str  # 다음 저장의 expected_updated_at 토큰
    concept: dict[str, Any]  # 저장된 문서 에코


class NotebookEditRequest(BaseModel):
    """PUT /lessons/{key}/notebook — notebook.v1 전체 문서(구조 단언은 service.validate_notebook).

    부분 PATCH를 받지 않는 이유: 잠금 필드 diff 가드를 수행할 기준이 요청에 없어
    "무엇이 바뀌었는가"를 서버가 판정할 수 없다(계약 §2.1).
    """

    notebook: dict[str, Any]
    expected_updated_at: str | None = None  # 선택 — 토큰 소스는 notebooks.updated_at(§2.5)


class NotebookEditResponse(BaseModel):
    lesson_id: str
    status: ContentStatus  # 편집으로 불변(draft|in_review)
    content_version: int  # 편집은 미증분 — 발행 시에만 ++
    updated_at: str  # notebooks.updated_at — 다음 저장의 expected_updated_at
    notebook: dict[str, Any]  # 요청 에코가 아니라 DB 재조립 문서(§2.3)


class DictEditRequest(BaseModel):
    """PUT /code-dictionary/{key} — 오버라이드 문서(검증은 service._validate_dict_doc)."""

    doc: dict[str, Any]

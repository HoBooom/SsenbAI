"""F-LEARN-001 응답 스키마 — 정본: frontend/src/lib/types.ts (shared-types.md 대응표).

문서형 응답(curriculum/lesson/news)은 service가 dict로 재조립해 반환하고,
이 스키마들은 계약 검증(시드 왕복 검증·테스트)에 사용한다.
"""

from __future__ import annotations

from typing import Any, Literal, get_args

from pydantic import BaseModel

ContentStatus = Literal["draft", "in_review", "approved", "published"]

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
    id: str
    category: Literal["research", "industry", "policy", "oss"]
    level: str
    title: str
    summary: str
    source: str
    date: str  # ISO "YYYY-MM-DD"
    related_lesson: str | None  # null 유지(키 생략 금지 — types.ts 계약)


class NewsDoc(BaseModel):
    schema_version: str
    items: list[NewsItemDoc]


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

"""F-LEARN-001 응답 스키마 — 정본: frontend/src/lib/types.ts (shared-types.md 대응표).

문서형 응답(curriculum/lesson/news)은 service가 dict로 재조립해 반환하고,
이 스키마들은 계약 검증(시드 왕복 검증·테스트)에 사용한다.
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel

ContentStatus = Literal["draft", "in_review", "approved", "published"]
Framework = Literal["numpy", "pytorch", "tensorflow"]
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


class LessonMetadataDoc(BaseModel):
    track: str
    level: str
    title: str
    slug: str
    prerequisites: list[str]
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


class DictEditRequest(BaseModel):
    """PUT /code-dictionary/{key} — 오버라이드 문서(검증은 service._validate_dict_doc)."""

    doc: dict[str, Any]

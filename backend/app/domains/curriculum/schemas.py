"""F-LEARN-001 응답 스키마 — 정본: frontend/src/lib/types.ts (shared-types.md 대응표).

문서형 응답(curriculum/lesson/news)은 service가 dict로 재조립해 반환하고,
이 스키마들은 계약 검증(시드 왕복 검증·테스트)에 사용한다.
"""

from __future__ import annotations

from typing import Literal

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

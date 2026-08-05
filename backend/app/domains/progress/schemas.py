"""F-LEARN-001 진도 스키마 — 정본: shared-types.md ProgressDoc/ProgressUpdate."""

from typing import Literal

from pydantic import BaseModel, Field

from app.domains.curriculum.schemas import Difficulty, Stack


class CellState(BaseModel):
    stack: Stack
    difficulty: Difficulty
    correct_at: str  # ISO datetime


class SectionStateOut(BaseModel):
    status: Literal["studying", "completed"]
    updated_at: str  # ISO datetime


class SectionQuizOut(BaseModel):
    """절별 점검 문제 최고 성적(0025) — 진행 도트가 노랑/초록을 가르는 근거."""

    total: int
    correct: int
    updated_at: str  # ISO datetime


class ProgressDoc(BaseModel):
    completed_lessons: list[str]  # lesson_id[]
    cell_states: dict[str, CellState]  # key = "{lesson_id}::{cell_id}"
    section_states: dict[str, SectionStateOut]  # key = "{lesson_id}::{section_id}"
    section_quiz: dict[str, SectionQuizOut]  # key = "{lesson_id}::{section_id}"


class ProgressUpdate(BaseModel):
    lesson_id: str
    cell_id: str  # cell_key
    stack: Stack
    difficulty: Difficulty
    correct: Literal[True]


class SectionProgressUpdate(BaseModel):
    """섹션 단위 진도 갱신(api-spec §4, 2026-07-05) — cell_id 부재로 유니온 판별."""

    lesson_id: str
    section_id: str
    state: Literal["studying", "completed"]


class SectionQuizResult(BaseModel):
    """한 절의 채점 결과 — 절 점검·장 점검이 공통으로 보낸다."""

    section_id: str
    total: int = Field(gt=0)
    correct: int = Field(ge=0)


class SectionQuizUpdate(BaseModel):
    """PUT /me/progress/quiz — 한 레슨의 절별 성적을 한 번에 올린다.

    장 점검은 절 여럿을 한 번에 채점하므로 배열로 받는다. 절 점검은 원소 하나짜리
    배열이 된다 — 경로를 둘로 나누면 같은 upsert 규칙이 두 벌 생긴다.
    """

    lesson_id: str
    sections: list[SectionQuizResult] = Field(min_length=1, max_length=64)

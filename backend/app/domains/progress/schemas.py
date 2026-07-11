"""F-LEARN-001 진도 스키마 — 정본: shared-types.md ProgressDoc/ProgressUpdate."""

from typing import Literal

from pydantic import BaseModel

from app.domains.curriculum.schemas import Difficulty, Framework


class CellState(BaseModel):
    framework: Framework
    difficulty: Difficulty
    correct_at: str  # ISO datetime


class SectionStateOut(BaseModel):
    status: Literal["studying", "completed"]
    updated_at: str  # ISO datetime


class ProgressDoc(BaseModel):
    completed_lessons: list[str]  # lesson_id[]
    cell_states: dict[str, CellState]  # key = "{lesson_id}::{cell_id}"
    section_states: dict[str, SectionStateOut]  # key = "{lesson_id}::{section_id}"


class ProgressUpdate(BaseModel):
    lesson_id: str
    cell_id: str  # cell_key
    framework: Framework
    difficulty: Difficulty
    correct: Literal[True]


class SectionProgressUpdate(BaseModel):
    """섹션 단위 진도 갱신(api-spec §4, 2026-07-05) — cell_id 부재로 유니온 판별."""

    lesson_id: str
    section_id: str
    state: Literal["studying", "completed"]

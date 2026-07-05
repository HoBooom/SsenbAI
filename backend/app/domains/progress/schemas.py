"""F-LEARN-001 진도 스키마 — 정본: shared-types.md ProgressDoc/ProgressUpdate."""

from typing import Literal

from pydantic import BaseModel

from app.domains.curriculum.schemas import Difficulty, Framework


class CellState(BaseModel):
    framework: Framework
    difficulty: Difficulty
    correct_at: str  # ISO datetime


class ProgressDoc(BaseModel):
    completed_lessons: list[str]  # lesson_id[]
    cell_states: dict[str, CellState]  # key = "{lesson_id}::{cell_id}"


class ProgressUpdate(BaseModel):
    lesson_id: str
    cell_id: str  # cell_key
    framework: Framework
    difficulty: Difficulty
    correct: Literal[True]

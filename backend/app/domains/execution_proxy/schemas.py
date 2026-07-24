"""F-BLOCK-001 요청 스키마 — 정본: frontend/src/lib/types.ts VerifyRequest."""

from pydantic import BaseModel

from app.domains.curriculum.schemas import Difficulty, Stack


class VerifyRequest(BaseModel):
    notebook_id: str  # = lesson_id (프로토타입 시맨틱 유지)
    cell_id: str
    stack: Stack
    difficulty: Difficulty
    placements: list[str]

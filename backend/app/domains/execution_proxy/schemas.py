"""F-BLOCK-001 요청 스키마 — 정본: frontend/src/lib/types.ts VerifyRequest."""

from pydantic import BaseModel

from app.domains.curriculum.schemas import Difficulty, Framework


class VerifyRequest(BaseModel):
    notebook_id: str  # = lesson_id (프로토타입 시맨틱 유지)
    cell_id: str
    framework: Framework
    difficulty: Difficulty
    placements: list[str]

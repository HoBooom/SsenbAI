"""F-BLOCK-001: 블록 검증 프록시 (api-spec.md §3).

Core는 검증을 수행하지 않는다 — DB에서 variant를 찾아 engine `/validate`에 위임하고
응답을 그대로 패스스루한다(200/422 포함). engine 다운·타임아웃(2s)은 502 ENGINE_UNAVAILABLE.
"""

from __future__ import annotations

from typing import Any

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.domains.curriculum.models import Cell, CellVariant, Notebook
from app.domains.curriculum.service import get_visible_lesson, variant_to_dict
from app.domains.execution_proxy.schemas import VerifyRequest
from app.domains.users.models import User
from app.shared.errors import ApiError

ENGINE_TIMEOUT_SEC = 2.0


def engine_client() -> httpx.AsyncClient:
    """테스트에서 monkeypatch 가능한 단일 생성 지점."""
    return httpx.AsyncClient(base_url=get_settings().engine_url, timeout=ENGINE_TIMEOUT_SEC)


async def validate_cell(
    db: AsyncSession, user: User, lesson_key: str, cell_key: str, req: VerifyRequest
) -> tuple[int, Any]:
    """(engine status_code, engine 응답 JSON) 반환 — 라우터가 그대로 패스스루."""
    lesson = await get_visible_lesson(db, lesson_key, user)  # 학습자 미발행 → 404 LESSON_NOT_FOUND

    notebook = await db.scalar(select(Notebook).where(Notebook.lesson_id == lesson.id))
    cell = None
    if notebook is not None:
        cell = await db.scalar(
            select(Cell).where(
                Cell.notebook_id == notebook.id,
                Cell.cell_key == cell_key,
                Cell.type == "code",
                Cell.deleted_at.is_(None),
            )
        )
    if cell is None:
        raise ApiError(404, "CELL_NOT_FOUND", f"코드 셀을 찾을 수 없습니다: {cell_key}")

    async def _variant(difficulty: str) -> CellVariant | None:
        return await db.scalar(
            select(CellVariant).where(
                CellVariant.cell_id == cell.id,
                CellVariant.stack == req.stack,
                CellVariant.difficulty == difficulty,
                # 보존된 미렌더 구현은 검증 대상이 아니다 — 요청이 오면 404.
                CellVariant.archived.is_(False),
            )
        )

    variant = await _variant(req.difficulty)
    served_difficulty = req.difficulty
    if variant is None and req.difficulty == "hard":
        # hard 폴백(계약 §3.2·D6) — hard 미저작 구현(scratch 2변형)은 medium을 서빙한다.
        variant = await _variant("medium")
        served_difficulty = "medium"
    if variant is None:
        raise ApiError(
            404, "VARIANT_NOT_FOUND",
            f"변형이 없습니다: {cell_key}/{req.stack}/{req.difficulty}",
        )

    # 엔진에는 **실제 서빙된 행의 난이도**를 보낸다. 엔진의 콘텐츠 정합 규칙
    # (matcher.validate_content)은 받은 difficulty 기준으로 적용되므로, 폴백된 medium
    # 변형에 "hard"를 붙여 보내면 medium 필수 조건(distractors 존재)이 hard 금지 조건에
    # 걸려 항상 422 CONTENT_INVALID가 난다 — 학습자가 해당 셀을 졸업할 수 없다.
    payload = {
        "cell_id": cell_key,
        "difficulty": served_difficulty,
        "stack": req.stack,
        "intentional_error": cell.intentional_error,
        "variant": variant_to_dict(variant),
        "placements": req.placements,
    }
    try:
        async with engine_client() as client:
            res = await client.post("/validate", json=payload)
    except httpx.RequestError as e:
        raise ApiError(502, "ENGINE_UNAVAILABLE", "검증 엔진에 연결할 수 없습니다") from e

    body = res.json()
    # 응답의 difficulty만 요청 회차로 되돌린다 — 판정은 실제 변형 기준, 진도 축은 hard 유지.
    if served_difficulty != req.difficulty and res.status_code == 200 and isinstance(body, dict):
        body["difficulty"] = req.difficulty
    return res.status_code, body

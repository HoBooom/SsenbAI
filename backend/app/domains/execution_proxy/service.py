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

    variant = await db.scalar(
        select(CellVariant).where(
            CellVariant.cell_id == cell.id,
            CellVariant.framework == req.framework,
            CellVariant.difficulty == req.difficulty,
        )
    )
    if variant is None:
        raise ApiError(
            404, "VARIANT_NOT_FOUND",
            f"변형이 없습니다: {cell_key}/{req.framework}/{req.difficulty}",
        )

    payload = {
        "cell_id": cell_key,
        "difficulty": req.difficulty,
        "framework": req.framework,
        "intentional_error": cell.intentional_error,
        "variant": variant_to_dict(variant),
        "placements": req.placements,
    }
    try:
        async with engine_client() as client:
            res = await client.post("/validate", json=payload)
    except httpx.RequestError as e:
        raise ApiError(502, "ENGINE_UNAVAILABLE", "검증 엔진에 연결할 수 없습니다") from e
    return res.status_code, res.json()

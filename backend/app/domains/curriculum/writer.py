"""notebook.v1 셀·변형 영속화 (F-CONTENT-001 슬라이스4 §4.2).

`scripts/seed.py`의 셀 적재 로직을 추출한 **공용 writer**다. 시드와 인라인 편집이
같은 함수를 호출해야 "시드로 넣은 노트북"과 "편집으로 저장한 노트북"이 갈라지지 않는다
(계약 §4.2 — 중복 구현 금지).

추출 시 seed의 동작은 바꾸지 않았다. 시드 왕복 무손실 검증이 이 함수의 회귀 감지기다.
"""

from __future__ import annotations

from typing import Any

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.domains.curriculum.models import Cell, CellVariant, Notebook
from app.domains.ops.models import LlmUsageLog
from app.shared.ltree import lesson_cell_path


async def _upsert_impl(
    db: AsyncSession, cell: Cell, impl: dict[str, Any], *, position: int, archived: bool
) -> set[tuple[str, str]]:
    """구현 1개(= 난이도별 variant 행 N개)를 적재하고 유지할 (stack, difficulty) 키를 반환."""
    stack, role = impl["stack"], impl["role"]
    keep: set[tuple[str, str]] = set()
    for diff, var in impl["variants"].items():
        # 원본 variant dict 보존 적재 — optional 키(distractors/outputs/hints)는 없으면 NULL
        v_values = dict(
            role=role,
            position=position,
            archived=archived,
            full_solution=var["full_solution"],
            slots=var["slots"],
            block_split=var["block_split"],
            distractors=var.get("distractors"),
            static_output=var["static_output"],
            outputs=var.get("outputs"),
            reveal_on_complete=var["reveal_on_complete"],
            hints=var.get("hints"),
        )
        row = await db.scalar(
            select(CellVariant).where(
                CellVariant.cell_id == cell.id,
                CellVariant.stack == stack,
                CellVariant.difficulty == diff,
            )
        )
        if row is None:
            db.add(CellVariant(cell_id=cell.id, stack=stack, difficulty=diff, **v_values))
        else:
            for k, v in v_values.items():
                setattr(row, k, v)
        keep.add((stack, diff))
    return keep


async def write_notebook_cells(
    db: AsyncSession,
    notebook: Notebook,
    *,
    track: str,
    slug: str,
    cells: list[dict[str, Any]],
) -> None:
    """notebook.v1 `cells[]`를 cells/cell_variants 행으로 upsert + 프루닝(§4.2).

    - 셀 upsert: (notebook_id, cell_key). position은 요청 배열 인덱스.
    - 변형 upsert: (cell_id, stack, difficulty). position은 implementations[] /
      archived_implementations[] **배열별로** 0부터(직렬화도 배열별 정렬이라 충돌 없음).
    - 변형 프루닝: 요청에 없는 (stack, difficulty) 삭제.
    - 셀 프루닝: 요청에 없는 cell_key 삭제. cell_variants/golden_outputs/user_cell_state는
      FK ON DELETE CASCADE로 정리되고, llm_usage_logs.cell_id만 CASCADE가 아니므로
      (P-Gate 자산) 삭제 전 명시적으로 NULL 처리한다.
    """
    keep_cell_keys: set[str] = set()
    for pos, cell_doc in enumerate(cells):
        keep_cell_keys.add(cell_doc["id"])
        values = dict(
            type=cell_doc["type"],
            position=pos,
            source=cell_doc.get("source"),
            intentional_error=cell_doc.get("intentional_error", False),
            learning_objective=cell_doc.get("learning_objective"),
            path=lesson_cell_path(track, slug, cell_doc["id"]),
        )
        cell = await db.scalar(
            select(Cell).where(Cell.notebook_id == notebook.id, Cell.cell_key == cell_doc["id"])
        )
        if cell is None:
            cell = Cell(notebook_id=notebook.id, cell_key=cell_doc["id"], **values)
            db.add(cell)
            await db.flush()
        else:
            for k, v in values.items():
                setattr(cell, k, v)

        keep: set[tuple[str, str]] = set()
        for ipos, impl in enumerate(cell_doc.get("implementations", [])):
            keep |= await _upsert_impl(db, cell, impl, position=ipos, archived=False)
        for ipos, impl in enumerate(cell_doc.get("archived_implementations", [])):
            keep |= await _upsert_impl(db, cell, impl, position=ipos, archived=True)

        # 프루닝 — 사라진 (stack, difficulty) 행 삭제.
        # 미프루닝 시 직렬화 왕복 diff가 깨진다(레슨 프루닝과 같은 이유).
        await db.flush()
        for row in await db.scalars(select(CellVariant).where(CellVariant.cell_id == cell.id)):
            if (row.stack, row.difficulty) not in keep:
                await db.delete(row)

    # 프루닝 — 사라진 cell_key 행 삭제(변형 프루닝과 같은 패턴).
    # 재저작으로 셀 id가 바뀌면 구 행이 남아 직렬화 왕복 diff가 깨진다(셀 수 부풀림).
    await db.flush()
    stale_cells = (
        await db.scalars(
            select(Cell).where(
                Cell.notebook_id == notebook.id, Cell.cell_key.not_in(keep_cell_keys)
            )
        )
    ).all()
    if stale_cells:
        stale_ids = [c.id for c in stale_cells]
        await db.execute(
            update(LlmUsageLog).where(LlmUsageLog.cell_id.in_(stale_ids)).values(cell_id=None)
        )
        for stale_cell in stale_cells:
            await db.delete(stale_cell)
        await db.flush()

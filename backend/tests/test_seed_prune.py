"""시드 프루닝 회귀 — 픽스처에서 사라진 셀은 DB에서도 사라져야 한다.

재저작으로 cell_key가 바뀐 레슨을 재시드했을 때 구 Cell 행이 남으면
직렬화 왕복 diff가 셀 수 부풀림으로 깨진다(cells len 104 != 91).
"""

import copy

import pytest
from sqlalchemy import func, select

from app.domains.curriculum.models import Cell, CellVariant, Lesson, Notebook
from scripts.seed import seed_content_lesson
from tests.app_fixtures import db_session, test_db  # noqa: F401
from tests.content_fixtures import fixtures, seeded  # noqa: F401

pytestmark = pytest.mark.integration


def _notebook_bundle(fixtures):
    """노트북이 있는 콘텐츠 번들 1개(레퍼런스 레슨)."""
    for bundle in fixtures["content_lessons"]:
        if bundle["notebook"] and len(bundle["notebook"]["cells"]) >= 2:
            return bundle
    pytest.skip("노트북 셀 2개 이상인 픽스처 없음")


async def _cell_keys(db, lesson_key):
    lesson = await db.scalar(select(Lesson).where(Lesson.lesson_id == lesson_key))
    notebook = await db.scalar(select(Notebook).where(Notebook.lesson_id == lesson.id))
    rows = await db.scalars(select(Cell.cell_key).where(Cell.notebook_id == notebook.id))
    return set(rows), notebook.id


async def test_removed_cell_is_pruned(db_session, seeded):
    """셀이 있는 픽스처로 시드 → 셀을 뺀 픽스처로 재시드 → DB에서도 사라진다."""
    bundle = _notebook_bundle(seeded)
    lesson_key = bundle["lesson"]["lesson_id"]

    before, notebook_id = await _cell_keys(db_session, lesson_key)
    dropped = bundle["notebook"]["cells"][-1]["id"]
    assert dropped in before

    # 재저작 시뮬레이션 — 마지막 셀 제거 + 첫 셀 id 변경(신규 키 대체)
    pruned = copy.deepcopy(bundle)
    pruned["notebook"]["cells"] = pruned["notebook"]["cells"][:-1]
    renamed_from = pruned["notebook"]["cells"][0]["id"]
    pruned["notebook"]["cells"][0]["id"] = "rewritten-cell-1"

    await seed_content_lesson(db_session, pruned)
    await db_session.flush()

    after, _ = await _cell_keys(db_session, lesson_key)
    assert dropped not in after
    assert renamed_from not in after
    assert "rewritten-cell-1" in after
    assert len(after) == len(before) - 1

    # 변형은 FK ON DELETE CASCADE로 함께 정리 — 고아 행이 남지 않는다.
    orphans = await db_session.scalar(
        select(func.count())
        .select_from(CellVariant)
        .outerjoin(Cell, Cell.id == CellVariant.cell_id)
        .where(Cell.id.is_(None))
    )
    assert orphans == 0


async def test_reseed_is_idempotent(db_session, seeded):
    """같은 픽스처 재시드는 셀 수를 바꾸지 않는다(프루닝이 정상 셀을 지우지 않음)."""
    bundle = _notebook_bundle(seeded)
    lesson_key = bundle["lesson"]["lesson_id"]

    before, _ = await _cell_keys(db_session, lesson_key)
    await seed_content_lesson(db_session, copy.deepcopy(bundle))
    await db_session.flush()
    after, _ = await _cell_keys(db_session, lesson_key)
    assert after == before

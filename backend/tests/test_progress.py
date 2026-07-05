"""F-LEARN-001 검증: PUT/GET /me/progress — 멱등 upsert, 리텐션 깊이, 레슨 완료 전이."""

import pytest
from sqlalchemy import select

from app.domains.curriculum.models import Cell, Lesson, Notebook
from app.domains.progress.models import RetentionMetric, UserCellState
from app.domains.users.models import User
from tests.app_fixtures import client, db_session, login_tokens, make_user, test_db  # noqa: F401
from tests.content_fixtures import fixtures, seeded  # noqa: F401

pytestmark = pytest.mark.integration

LESSON = "cv.image-classifier-cnn"


def _code_cells(fixtures) -> list[str]:
    return [c["id"] for c in fixtures["notebook"]["cells"] if c["type"] == "code"]


async def _learner(client, db, email):
    """진도는 사용자별 상태라 테스트마다 격리된 사용자를 만든다."""
    user = await make_user(db, email)
    tokens = await login_tokens(client, email)
    return user, {"Authorization": f"Bearer {tokens['access_token']}"}


def _update(cell_id, framework="pytorch", difficulty="easy"):
    return {
        "lesson_id": LESSON, "cell_id": cell_id,
        "framework": framework, "difficulty": difficulty, "correct": True,
    }


async def test_put_then_get_reflects_state(client, db_session, seeded):
    _, headers = await _learner(client, db_session, "prog-basic@t.dev")
    res = await client.put("/me/progress", json=_update("cell-data-load"), headers=headers)
    assert res.status_code == 204

    res = await client.get("/me/progress", headers=headers)
    assert res.status_code == 200
    doc = res.json()
    assert doc["completed_lessons"] == []  # 아직 일부 셀만 correct
    state = doc["cell_states"][f"{LESSON}::cell-data-load"]
    assert state["framework"] == "pytorch"
    assert state["difficulty"] == "easy"
    assert state["correct_at"]  # ISO datetime


async def test_put_is_idempotent_upsert(client, db_session, seeded):
    user, headers = await _learner(client, db_session, "prog-idem@t.dev")
    for _ in range(3):
        res = await client.put("/me/progress", json=_update("cell-train"), headers=headers)
        assert res.status_code == 204

    lesson = await db_session.scalar(select(Lesson).where(Lesson.lesson_id == LESSON))
    notebook = await db_session.scalar(select(Notebook).where(Notebook.lesson_id == lesson.id))
    cell = await db_session.scalar(
        select(Cell).where(Cell.notebook_id == notebook.id, Cell.cell_key == "cell-train")
    )
    rows = (
        await db_session.scalars(
            select(UserCellState).where(
                UserCellState.user_id == user.id, UserCellState.cell_id == cell.id
            )
        )
    ).all()
    assert len(rows) == 1  # 단일 행 유지(멱등)
    assert rows[0].attempts == 3  # 재수신마다 attempts 증가
    assert rows[0].status == "correct"

    res = await client.get("/me/progress", headers=headers)
    assert list(res.json()["cell_states"]) == [f"{LESSON}::cell-train"]


async def test_all_code_cells_correct_completes_lesson(client, db_session, seeded):
    _, headers = await _learner(client, db_session, "prog-complete@t.dev")
    code_cells = _code_cells(seeded)
    for i, cell_id in enumerate(code_cells):
        res = await client.put("/me/progress", json=_update(cell_id), headers=headers)
        assert res.status_code == 204
        if i < len(code_cells) - 1:  # 마지막 셀 전까지는 미완료
            doc = (await client.get("/me/progress", headers=headers)).json()
            assert doc["completed_lessons"] == []

    doc = (await client.get("/me/progress", headers=headers)).json()
    assert doc["completed_lessons"] == [LESSON]
    assert len(doc["cell_states"]) == len(code_cells)


async def test_retention_depth_only_deepens(client, db_session, seeded):
    user, headers = await _learner(client, db_session, "prog-depth@t.dev")

    async def depth():
        metric = await db_session.scalar(
            select(RetentionMetric).where(RetentionMetric.user_id == user.id)
        )
        return metric.visited, metric.max_difficulty_depth

    await client.put("/me/progress", json=_update("cell-data-load", difficulty="easy"), headers=headers)
    assert await depth() == (True, "easy")
    await client.put("/me/progress", json=_update("cell-data-load", difficulty="hard"), headers=headers)
    assert await depth() == (True, "hard")
    await client.put("/me/progress", json=_update("cell-data-load", difficulty="medium"), headers=headers)
    assert await depth() == (True, "hard")  # 얕은 난이도로는 되돌리지 않음


async def test_unknown_cell_404(client, db_session, seeded):
    _, headers = await _learner(client, db_session, "prog-nocell@t.dev")
    res = await client.put("/me/progress", json=_update("cell-nope"), headers=headers)
    assert res.status_code == 404
    assert res.json()["error"]["code"] == "CELL_NOT_FOUND"


async def test_unknown_lesson_404(client, db_session, seeded):
    _, headers = await _learner(client, db_session, "prog-noles@t.dev")
    body = _update("cell-data-load")
    body["lesson_id"] = "cv.does-not-exist"
    res = await client.put("/me/progress", json=body, headers=headers)
    assert res.status_code == 404
    assert res.json()["error"]["code"] == "LESSON_NOT_FOUND"


async def test_requires_auth(client, seeded):
    assert (await client.get("/me/progress")).status_code == 401
    assert (await client.put("/me/progress", json=_update("cell-data-load"))).status_code == 401


async def test_correct_false_rejected(client, db_session, seeded):
    _, headers = await _learner(client, db_session, "prog-false@t.dev")
    body = _update("cell-data-load")
    body["correct"] = False
    res = await client.put("/me/progress", json=body, headers=headers)
    assert res.status_code == 422

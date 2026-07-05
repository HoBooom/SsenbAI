"""F-BLOCK-001 검증: 검증 프록시 — 조회·404·502·패스스루 (engine은 MockTransport로 대체).

실제 engine 연동 E2E는 리더가 수행한다.
"""

import json

import httpx
import pytest
from sqlalchemy import delete, select

from app.domains.curriculum.models import Cell, CellVariant, Lesson, Notebook
from app.domains.execution_proxy import service as proxy_service
from tests.app_fixtures import client, db_session, login_tokens, make_user, test_db  # noqa: F401
from tests.content_fixtures import fixtures, seeded  # noqa: F401

pytestmark = pytest.mark.integration

LESSON = "cv.image-classifier-cnn"
URL = f"/notebooks/{LESSON}/cells/{{cell}}/validate"

ENGINE_RESPONSE = {
    "cell_id": "cell-data-load",
    "difficulty": "easy",
    "framework": "pytorch",
    "correct": True,
    "slot_results": [{"slot_id": "s1", "placed": "x", "correct": True}],
    "outputs": [{"type": "stream", "text": "ok"}],
    "reveal_on_complete": False,
    "meta": {"deterministic": True, "llm_cost_usd": 0},
}


def _body(cell_id="cell-data-load", framework="pytorch", difficulty="easy"):
    return {
        "notebook_id": LESSON, "cell_id": cell_id,
        "framework": framework, "difficulty": difficulty, "placements": ["x"],
    }


async def _auth(client):
    tokens = await login_tokens(client, "learner@ssenbai.dev", "ssenbai-dev")
    return {"Authorization": f"Bearer {tokens['access_token']}"}


@pytest.fixture
def engine_mock(monkeypatch):
    """engine 호출을 MockTransport로 대체 — 수신 payload를 기록하고 canned 응답 반환."""
    calls: list[dict] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(json.loads(request.content))
        return httpx.Response(200, json=ENGINE_RESPONSE)

    monkeypatch.setattr(
        proxy_service, "engine_client",
        lambda: httpx.AsyncClient(
            transport=httpx.MockTransport(handler), base_url="http://engine"
        ),
    )
    return calls


async def test_passthrough_and_engine_payload(client, db_session, seeded, engine_mock):
    headers = await _auth(client)
    res = await client.post(URL.format(cell="cell-data-load"), json=_body(), headers=headers)
    assert res.status_code == 200
    assert res.json() == ENGINE_RESPONSE  # 응답 JSON 그대로 패스스루

    # engine에 전달된 payload: 계약 (api-spec §3 Engine) 준수 + variant 원본 보존
    assert len(engine_mock) == 1
    payload = engine_mock[0]
    assert set(payload) == {
        "cell_id", "difficulty", "framework", "intentional_error", "variant", "placements",
    }
    assert payload["cell_id"] == "cell-data-load"
    assert payload["intentional_error"] is False
    assert payload["placements"] == ["x"]
    fixture_variant = next(
        c for c in seeded["notebook"]["cells"] if c["id"] == "cell-data-load"
    )["frameworks"]["pytorch"]["variants"]["easy"]
    assert payload["variant"] == fixture_variant  # optional 키 생략 포함 동형


async def test_engine_422_passthrough(client, seeded, monkeypatch):
    body_422 = {"error": {"code": "CONTENT_INVALID", "message": "block_split mismatch"}}
    monkeypatch.setattr(
        proxy_service, "engine_client",
        lambda: httpx.AsyncClient(
            transport=httpx.MockTransport(lambda req: httpx.Response(422, json=body_422)),
            base_url="http://engine",
        ),
    )
    headers = await _auth(client)
    res = await client.post(URL.format(cell="cell-data-load"), json=_body(), headers=headers)
    assert res.status_code == 422
    assert res.json() == body_422


async def test_markdown_cell_is_cell_not_found(client, seeded, engine_mock):
    headers = await _auth(client)
    res = await client.post(
        URL.format(cell="cell-intro"), json=_body("cell-intro"), headers=headers
    )
    assert res.status_code == 404
    assert res.json()["error"]["code"] == "CELL_NOT_FOUND"
    assert engine_mock == []  # engine 미호출


async def test_unknown_cell_404(client, seeded, engine_mock):
    headers = await _auth(client)
    res = await client.post(URL.format(cell="cell-nope"), json=_body("cell-nope"), headers=headers)
    assert res.status_code == 404
    assert res.json()["error"]["code"] == "CELL_NOT_FOUND"


async def test_variant_not_found(client, db_session, seeded, engine_mock):
    # (cell, framework, difficulty) 단일 행 조회 실패 경로 — hard 변형 하나를 제거
    lesson = await db_session.scalar(select(Lesson).where(Lesson.lesson_id == LESSON))
    notebook = await db_session.scalar(select(Notebook).where(Notebook.lesson_id == lesson.id))
    cell = await db_session.scalar(
        select(Cell).where(Cell.notebook_id == notebook.id, Cell.cell_key == "cell-onnx")
    )
    await db_session.execute(
        delete(CellVariant).where(
            CellVariant.cell_id == cell.id,
            CellVariant.framework == "tensorflow",
            CellVariant.difficulty == "hard",
        )
    )
    await db_session.commit()

    headers = await _auth(client)
    res = await client.post(
        URL.format(cell="cell-onnx"),
        json=_body("cell-onnx", framework="tensorflow", difficulty="hard"),
        headers=headers,
    )
    assert res.status_code == 404
    assert res.json()["error"]["code"] == "VARIANT_NOT_FOUND"


async def test_unpublished_lesson_404_for_learner(client, seeded, engine_mock):
    headers = await _auth(client)
    res = await client.post(
        "/notebooks/ml.python-numpy-foundations/cells/cell-x/validate",
        json={**_body("cell-x"), "notebook_id": "ml.python-numpy-foundations"},
        headers=headers,
    )
    assert res.status_code == 404
    assert res.json()["error"]["code"] == "LESSON_NOT_FOUND"


async def test_engine_down_502(client, seeded, monkeypatch):
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("connection refused", request=request)

    monkeypatch.setattr(
        proxy_service, "engine_client",
        lambda: httpx.AsyncClient(
            transport=httpx.MockTransport(handler), base_url="http://engine"
        ),
    )
    headers = await _auth(client)
    res = await client.post(URL.format(cell="cell-data-load"), json=_body(), headers=headers)
    assert res.status_code == 502
    assert res.json()["error"]["code"] == "ENGINE_UNAVAILABLE"


async def test_requires_auth(client, seeded):
    res = await client.post(URL.format(cell="cell-data-load"), json=_body())
    assert res.status_code == 401

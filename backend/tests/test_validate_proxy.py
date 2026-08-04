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

# 2026-08-05 데모 cv 레슨 폐기(draft) — 그래도 이 파일의 기준으로 남긴다.
# 검증 프록시 계약(변형 선택·hard→medium 폴백·archived 제외)을 시험하려면 셀 하나에
# easy/medium/hard와 archived_implementations가 모두 있어야 하는데, 발행된 레슨
# 중에는 그런 픽스처가 없다(math=개념 전용, ml=easy만). 발행 여부는 이 파일의
# 관심사가 아니므로 열람 권한이 있는 instructor로 읽는다 — 발행 가드는 아래
# test_unpublished_lesson_404_for_learner가 learner로 따로 지킨다.
LESSON = "cv.image-classifier-cnn"
URL = f"/notebooks/{LESSON}/cells/{{cell}}/validate"

ENGINE_RESPONSE = {
    "cell_id": "cell-data-load",
    "difficulty": "easy",
    "stack": "pytorch",
    "correct": True,
    "slot_results": [{"slot_id": "s1", "placed": "x", "correct": True}],
    "outputs": [{"type": "stream", "text": "ok"}],
    "reveal_on_complete": False,
    "meta": {"deterministic": True, "llm_cost_usd": 0},
}


def _body(cell_id="cell-data-load", stack="pytorch", difficulty="easy"):
    return {
        "notebook_id": LESSON, "cell_id": cell_id,
        "stack": stack, "difficulty": difficulty, "placements": ["x"],
    }


def _fixture_impl(seeded, cell_id, stack):
    """정규화된 픽스처에서 구현 1개를 꺼낸다(implementations[] + archived_implementations[])."""
    cell = next(c for c in seeded["notebook"]["cells"] if c["id"] == cell_id)
    impls = cell["implementations"] + cell.get("archived_implementations", [])
    return next(i for i in impls if i["stack"] == stack)


async def _auth(client):
    """계약 검증용 — 미발행 레슨도 열람 가능한 instructor."""
    tokens = await login_tokens(client, "instructor@ssenbai.dev", "ssenbai-dev")
    return {"Authorization": f"Bearer {tokens['access_token']}"}


async def _learner_auth(client):
    tokens = await login_tokens(client, "learner@ssenbai.dev", "ssenbai-dev")
    return {"Authorization": f"Bearer {tokens['access_token']}"}


def _engine_content_rule(payload: dict) -> httpx.Response | None:
    """engine `matcher.validate_content`의 난이도별 distractor 규칙을 그대로 옮긴 것.

    FAIL-1 회귀 방지 — canned 응답만 돌려주는 목은 "폴백 변형에 요청 난이도를 붙여
    보낸다"는 버그를 통과시킨다(엔진 규칙이 실행되지 않으므로). 실제 엔진과 같은
    조건으로 422를 내야 프록시가 **서빙된 난이도**를 보내는지 검증할 수 있다.

    정본: engine/app/matcher.py:validate_content
    """
    variant, difficulty = payload["variant"], payload["difficulty"]
    n_blocks = len(variant["block_split"]["blocks"])
    n_distractors = len(variant.get("distractors") or [])
    if difficulty == "medium":
        ok = n_distractors == n_blocks
    else:  # easy / hard — distractors 금지
        ok = n_distractors == 0
    if ok:
        return None
    return httpx.Response(
        422, json={"error": {"code": "CONTENT_INVALID", "message": f"{difficulty} distractor 규칙 위반"}}
    )


@pytest.fixture
def engine_mock(monkeypatch):
    """engine 호출을 MockTransport로 대체 — 수신 payload를 기록하고 응답 반환.

    난이도/스택은 수신값을 echo한다(실제 엔진과 동일) — 프록시의 응답 덮어쓰기를
    관찰할 수 있어야 하므로 고정 canned 값을 쓰지 않는다.
    """
    calls: list[dict] = []

    def handler(request: httpx.Request) -> httpx.Response:
        payload = json.loads(request.content)
        calls.append(payload)
        violation = _engine_content_rule(payload)
        if violation is not None:
            return violation
        return httpx.Response(
            200,
            json={**ENGINE_RESPONSE, "difficulty": payload["difficulty"], "stack": payload["stack"]},
        )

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
        "cell_id", "difficulty", "stack", "intentional_error", "variant", "placements",
    }
    assert payload["cell_id"] == "cell-data-load"
    assert payload["intentional_error"] is False
    assert payload["placements"] == ["x"]
    assert payload["stack"] == "pytorch"
    fixture_variant = _fixture_impl(seeded, "cell-data-load", "pytorch")["variants"]["easy"]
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


async def _cell_row(db_session, cell_key):
    lesson = await db_session.scalar(select(Lesson).where(Lesson.lesson_id == LESSON))
    notebook = await db_session.scalar(select(Notebook).where(Notebook.lesson_id == lesson.id))
    return await db_session.scalar(
        select(Cell).where(Cell.notebook_id == notebook.id, Cell.cell_key == cell_key)
    )


async def test_variant_not_found(client, db_session, seeded, engine_mock):
    # (cell, stack, difficulty) 조회 실패 경로 — 한 구현의 변형을 전부 제거
    cell = await _cell_row(db_session, "cell-onnx")
    await db_session.execute(
        delete(CellVariant).where(
            CellVariant.cell_id == cell.id, CellVariant.stack == "pytorch"
        )
    )
    await db_session.commit()

    headers = await _auth(client)
    res = await client.post(
        URL.format(cell="cell-onnx"),
        json=_body("cell-onnx", stack="pytorch", difficulty="easy"),
        headers=headers,
    )
    assert res.status_code == 404
    assert res.json()["error"]["code"] == "VARIANT_NOT_FOUND"


async def test_archived_implementation_is_not_validatable(client, seeded, engine_mock):
    """보존·미렌더 구현은 검증 대상이 아니다(계약 §3.2·§6.1(6)).

    'tensorflow'는 등록 enum에 있으므로(보존 전용) Pydantic은 통과하고,
    archived 필터가 404 VARIANT_NOT_FOUND로 거절한다.
    """
    headers = await _auth(client)
    res = await client.post(
        URL.format(cell="cell-onnx"),
        json=_body("cell-onnx", stack="tensorflow", difficulty="easy"),
        headers=headers,
    )
    assert res.status_code == 404
    assert res.json()["error"]["code"] == "VARIANT_NOT_FOUND"
    assert engine_mock == []  # engine 미호출


async def test_hard_falls_back_to_medium(client, db_session, seeded, engine_mock):
    """계약 §6.1(7)·D6 — hard 미저작 구현(scratch 2변형)은 hard 회차에 medium을 서빙한다.

    회귀(FAIL-1): 엔진에 보내는 difficulty가 요청값 "hard"면 medium 변형의 distractors가
    hard 금지 규칙에 걸려 **항상 422**가 난다(= 졸업 불가). 엔진에는 서빙된 난이도를,
    응답에는 요청 회차를 실어야 한다.
    """
    cell = await _cell_row(db_session, "cell-onnx")
    await db_session.execute(
        delete(CellVariant).where(
            CellVariant.cell_id == cell.id,
            CellVariant.stack == "numpy",
            CellVariant.difficulty == "hard",
        )
    )
    await db_session.commit()

    medium = _fixture_impl(seeded, "cell-onnx", "numpy")["variants"]["medium"]
    headers = await _auth(client)
    res = await client.post(
        URL.format(cell="cell-onnx"),
        json=_body("cell-onnx", stack="numpy", difficulty="hard"),
        headers=headers,
    )
    assert res.status_code == 200, res.text  # 422 CONTENT_INVALID면 폴백이 깨진 것

    # 엔진에는 실제 서빙된 난이도(medium)와 medium 변형이 간다 — 판정은 실제 변형 기준
    payload = engine_mock[0]
    assert payload["difficulty"] == "medium"
    assert payload["variant"] == medium

    # 응답의 difficulty만 요청 회차(hard) — 진도는 학습자가 있는 회차로 기록되어야 한다
    assert res.json()["difficulty"] == "hard"


async def test_hard_fallback_does_not_apply_when_hard_exists(
    client, db_session, seeded, engine_mock
):
    """hard 변형이 있으면 폴백하지 않는다 — 덮어쓰기가 정상 경로를 오염시키지 않는지 확인."""
    headers = await _auth(client)
    res = await client.post(
        URL.format(cell="cell-onnx"),
        json=_body("cell-onnx", stack="numpy", difficulty="hard"),
        headers=headers,
    )
    assert res.status_code == 200
    hard = _fixture_impl(seeded, "cell-onnx", "numpy")["variants"]["hard"]
    assert engine_mock[0]["difficulty"] == "hard"
    assert engine_mock[0]["variant"] == hard
    assert res.json()["difficulty"] == "hard"


async def test_unregistered_stack_422(client, seeded, engine_mock):
    headers = await _auth(client)
    res = await client.post(
        URL.format(cell="cell-data-load"), json=_body(stack="keras"), headers=headers
    )
    assert res.status_code == 422
    assert engine_mock == []


async def test_unpublished_lesson_404_for_learner(client, seeded, engine_mock):
    # 실재하는 미발행 레슨(MVP 범위 밖이라 in_review로 남음)으로 검증한다 —
    # 이전 상수 ml.python-numpy-foundations는 커리큘럼에 없는 이름이라
    # "존재하지 않음"과 "미발행"을 구분하지 못했다.
    unpublished = "programming.python-bridge"
    headers = await _learner_auth(client)
    res = await client.post(
        f"/notebooks/{unpublished}/cells/cell-x/validate",
        json={**_body("cell-x"), "notebook_id": unpublished},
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

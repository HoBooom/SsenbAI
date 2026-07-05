"""POST /validate · GET /healthz API 계약 테스트 (api-spec.md §3 Engine)."""
from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

VARIANT = {
    "full_solution": "x = np.zeros((3, 32, 32))\nprint(x.shape)",
    "slots": [
        {"id": "s1", "answer": "np.zeros((3, 32, 32))"},
        {"id": "s2", "answer": "x.shape"},
    ],
    "block_split": {"blocks": ["np.zeros((3, 32, 32))", "x.shape"]},
    "distractors": None,
    "static_output": "(3, 32, 32)",
    "reveal_on_complete": True,
    "hints": None,
}


def make_request(**overrides) -> dict:
    base = {
        "cell_id": "cell-x",
        "difficulty": "easy",
        "framework": "numpy",
        "intentional_error": False,
        "variant": dict(VARIANT),
        "placements": ["np.zeros((3, 32, 32))", "x.shape"],
    }
    base.update(overrides)
    return base


def test_healthz():
    r = client.get("/healthz")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_validate_correct():
    r = client.post("/validate", json=make_request())
    assert r.status_code == 200
    body = r.json()
    assert body["cell_id"] == "cell-x"
    assert body["difficulty"] == "easy"
    assert body["framework"] == "numpy"
    assert body["correct"] is True
    assert body["slot_results"] == [
        {"slot_id": "s1", "placed": "np.zeros((3, 32, 32))", "correct": True},
        {"slot_id": "s2", "placed": "x.shape", "correct": True},
    ]
    assert body["outputs"] == [{"type": "stream", "text": "(3, 32, 32)"}]
    assert body["reveal_on_complete"] is True
    assert body["meta"] == {"deterministic": True, "llm_cost_usd": 0}


def test_validate_incorrect_has_empty_outputs():
    r = client.post(
        "/validate",
        json=make_request(placements=["wrong", "x.shape"]),
    )
    assert r.status_code == 200
    body = r.json()
    assert body["correct"] is False
    assert [s["correct"] for s in body["slot_results"]] == [False, True]
    assert body["outputs"] == []


def test_validate_intentional_error_output_type():
    r = client.post("/validate", json=make_request(intentional_error=True))
    assert r.status_code == 200
    assert r.json()["outputs"][0]["type"] == "error"


def test_422_slot_mode_blocks_mismatch():
    variant = dict(VARIANT, block_split={"blocks": ["totally", "different"]})
    r = client.post("/validate", json=make_request(variant=variant))
    assert r.status_code == 422
    err = r.json()["error"]
    assert err["code"] == "CONTENT_INVALID"


def test_422_whole_cell_blocks_do_not_join_to_full_solution():
    full = VARIANT["full_solution"]
    variant = dict(
        VARIANT,
        slots=[{"id": "cell", "answer": full}],  # whole-cell 모드
        block_split={"blocks": ["totally", "different"]},
    )
    r = client.post(
        "/validate", json=make_request(difficulty="hard", variant=variant)
    )
    assert r.status_code == 422
    err = r.json()["error"]
    assert err["code"] == "CONTENT_INVALID"
    assert "full_solution" in err["message"]


def test_422_medium_distractor_count_mismatch():
    variant = dict(VARIANT, distractors=["only-one"])  # blocks == 2
    r = client.post(
        "/validate", json=make_request(difficulty="medium", variant=variant)
    )
    assert r.status_code == 422
    assert r.json()["error"]["code"] == "CONTENT_INVALID"


def test_422_easy_with_distractors():
    variant = dict(VARIANT, distractors=["nope"])
    r = client.post(
        "/validate", json=make_request(difficulty="easy", variant=variant)
    )
    assert r.status_code == 422
    assert r.json()["error"]["code"] == "CONTENT_INVALID"


def test_api_determinism_repeated_calls():
    req = make_request(placements=["np.zeros((3, 32, 32))", "wrong"])
    first = client.post("/validate", json=req).json()
    for _ in range(20):
        assert client.post("/validate", json=req).json() == first

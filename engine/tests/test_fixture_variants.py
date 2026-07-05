"""픽스처 전수 테스트 — cv/image-classifier-cnn notebook.json의
모든 code 셀 × framework × difficulty variant에 정답 placements를 넣으면 correct=true.
콘텐츠 정합(422 아님)도 함께 보장된다.
"""
from __future__ import annotations

import json
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app

FIXTURE = (
    Path(__file__).resolve().parents[2]
    / "_workspace/content/cv/image-classifier-cnn/notebook.json"
)

client = TestClient(app)


def iter_variants():
    doc = json.loads(FIXTURE.read_text(encoding="utf-8"))
    for cell in doc["cells"]:
        if cell.get("type") != "code":
            continue
        for framework, fw_doc in cell["frameworks"].items():
            for difficulty, variant in fw_doc["variants"].items():
                yield cell, framework, difficulty, variant


def correct_placements(variant: dict) -> list[str]:
    slots = variant["slots"]
    whole_cell = (
        len(slots) == 1
        and slots[0]["answer"].strip() == variant["full_solution"].strip()
    )
    if whole_cell:
        return list(variant["block_split"]["blocks"])
    return [s["answer"] for s in slots]


def test_all_fixture_variants_pass_with_correct_placements():
    count = 0
    for cell, framework, difficulty, variant in iter_variants():
        count += 1
        r = client.post(
            "/validate",
            json={
                "cell_id": cell["id"],
                "difficulty": difficulty,
                "framework": framework,
                "intentional_error": bool(cell.get("intentional_error")),
                "variant": variant,
                "placements": correct_placements(variant),
            },
        )
        ctx = f"{cell['id']}/{framework}/{difficulty}"
        assert r.status_code == 200, f"{ctx}: {r.status_code} {r.text}"
        body = r.json()
        assert body["correct"] is True, f"{ctx}: {body['slot_results']}"
        assert len(body["outputs"]) == 1, ctx
        assert body["outputs"][0]["text"] == variant["static_output"], ctx
        assert body["meta"] == {"deterministic": True, "llm_cost_usd": 0}, ctx

    # 8 code cells x 3 frameworks x 3 difficulties
    assert count == 72, f"expected 72 variants, got {count}"


def test_fixture_intentional_error_cell_outputs_error_type():
    seen = 0
    for cell, framework, difficulty, variant in iter_variants():
        if not cell.get("intentional_error"):
            continue
        seen += 1
        r = client.post(
            "/validate",
            json={
                "cell_id": cell["id"],
                "difficulty": difficulty,
                "framework": framework,
                "intentional_error": True,
                "variant": variant,
                "placements": correct_placements(variant),
            },
        )
        assert r.status_code == 200
        assert r.json()["outputs"][0]["type"] == "error"
    assert seen == 9  # cell-shape-bug x 3 frameworks x 3 difficulties

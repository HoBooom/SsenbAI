"""픽스처 전수 테스트 — cv/image-classifier-cnn notebook.json의
모든 code 셀 × 구현 × difficulty variant에 정답 placements를 넣으면 correct=true.
콘텐츠 정합(422 아님)도 함께 보장된다.

구현은 implementations[]와 archived_implementations[] 양쪽을 순회한다 — 합계는 이관 전
"8 code cells x 3 frameworks x 3 difficulties" = 72와 동일해야 하며, 값이 달라지면
픽스처 변환이 손실을 냈다는 뜻이다.

archived 구현은 렌더·검증 경로 밖(Core API는 404)이지만, **블록 정합만은 여기서 검증한다** —
보존 데이터가 조용히 깨지는 것을 막기 위함이다. 엔진은 stack을 판정에 쓰지 않고 echo만 하므로
보존 스택도 동일 판정 경로를 그대로 통과해야 한다.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import get_args

from fastapi.testclient import TestClient

from app.main import app
from app.schemas import Stack

REGISTERED = set(get_args(Stack))  # 경계면 일치 회귀 — 픽스처 스택이 전부 등록돼 있어야 한다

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
        impls = cell["implementations"] + cell.get("archived_implementations", [])
        for impl in impls:
            for difficulty, variant in impl["variants"].items():
                yield cell, impl["stack"], difficulty, variant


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
    for cell, stack, difficulty, variant in iter_variants():
        count += 1
        r = client.post(
            "/validate",
            json={
                "cell_id": cell["id"],
                "difficulty": difficulty,
                "stack": stack,
                "intentional_error": bool(cell.get("intentional_error")),
                "variant": variant,
                "placements": correct_placements(variant),
            },
        )
        ctx = f"{cell['id']}/{stack}/{difficulty}"
        assert stack in REGISTERED, f"{ctx}: 미등록 스택 — 경계면 enum 불일치"
        assert r.status_code == 200, f"{ctx}: {r.status_code} {r.text}"
        body = r.json()
        assert body["correct"] is True, f"{ctx}: {body['slot_results']}"
        if variant.get("outputs"):
            # typed 변형: outputs가 렌더 정본이며 static_output은 평문 폴백이다
            # (contracts/notebook-cell-outputs.md §2.1) — text 동일성이 성립하지 않는다.
            # 계약 §2.2가 다중 출력을 허용하므로 길이 1을 단언하지 않는다.
            assert len(body["outputs"]) >= 1, ctx
            assert body["outputs"] == variant["outputs"], ctx
        else:
            # 레거시 폴백은 항상 1원소다(공백뿐인 static_output은 이 픽스처에 없다).
            assert len(body["outputs"]) == 1, ctx
            assert body["outputs"][0]["text"] == variant["static_output"], ctx
        assert body["meta"] == {"deterministic": True, "llm_cost_usd": 0}, ctx

    # 8 code cells x 3 구현(numpy·pytorch + archived tensorflow) x 3 difficulties
    assert count == 72, f"expected 72 variants, got {count}"


def test_fixture_intentional_error_cell_outputs_error_type():
    seen = 0
    for cell, stack, difficulty, variant in iter_variants():
        if not cell.get("intentional_error"):
            continue
        seen += 1
        r = client.post(
            "/validate",
            json={
                "cell_id": cell["id"],
                "difficulty": difficulty,
                "stack": stack,
                "intentional_error": True,
                "variant": variant,
                "placements": correct_placements(variant),
            },
        )
        assert r.status_code == 200
        assert r.json()["outputs"][0]["type"] == "error"
    assert seen == 9  # cell-shape-bug x 3 구현(numpy·pytorch·archived tensorflow) x 3 difficulties

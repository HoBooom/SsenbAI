"""콘텐츠 전량 교차 검증 — 레거시 문자열 출력 분류(contracts/notebook-cell-outputs.md §6.3).

`_workspace/content/*/*/notebook.json`의 모든 code 셀 변형에 대해 `classify_output`을
돌려, 계약이 정한 규칙과 **독립 재구현**이 전 변형에서 일치하는지 확인한다.

계약 §6.3 규칙:
    error ⟸ intentional_error == true
          ∨ "Traceback (most recent call last)" 포함
          ∨ 어떤 줄이 ^\\s*[A-Za-z_][A-Za-z0-9_]*(Error|Exception|Warning): 에 매칭

이 파일은 콘텐츠 저작과 함께 변하는 절대 개수를 단언하지 않는다(저작이 진행 중이므로
브리틀해진다). 단언하는 것은 **불변식**이다 — 폐기된 chart/table이 되살아나지 않을 것,
부분문자열 `"error"` 매칭이 되돌아오지 않을 것.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from app.matcher import classify_output

CONTENT_ROOT = Path(__file__).resolve().parents[2] / "_workspace/content"

# 계약 §6.3의 독립 재구현 — matcher.py의 상수를 import하지 않는다(그러면 순환 논증이 된다).
_SPEC_TRACEBACK = "Traceback (most recent call last)"
_SPEC_ERROR_LINE = re.compile(
    r"^\s*[A-Za-z_][A-Za-z0-9_]*(Error|Exception|Warning):", re.MULTILINE
)


def spec_is_error(text: str, intentional_error: bool) -> bool:
    if intentional_error:
        return True
    if _SPEC_TRACEBACK in text:
        return True
    return _SPEC_ERROR_LINE.search(text) is not None


def iter_corpus_variants():
    for path in sorted(CONTENT_ROOT.glob("*/*/notebook.json")):
        doc = json.loads(path.read_text(encoding="utf-8"))
        for cell in doc.get("cells", []):
            if cell.get("type") != "code":
                continue
            intentional = bool(cell.get("intentional_error"))
            impls = cell.get("implementations", []) + cell.get(
                "archived_implementations", []
            )
            for impl in impls:
                for difficulty, variant in impl["variants"].items():
                    yield (
                        f"{path.parent.parent.name}/{path.parent.name}"
                        f"#{cell['id']}/{impl['stack']}/{difficulty}",
                        intentional,
                        variant.get("static_output", ""),
                    )


def test_corpus_is_non_empty():
    assert sum(1 for _ in iter_corpus_variants()) > 500


def test_classification_matches_contract_rule_for_every_variant():
    total = 0
    for ctx, intentional, text in iter_corpus_variants():
        total += 1
        got = classify_output(text, intentional)
        assert got in ("stream", "error"), f"{ctx}: 폐기된 타입 {got!r} 반환"
        want = "error" if spec_is_error(text, intentional) else "stream"
        assert got == want, f"{ctx}: {got!r} != 계약 규칙 {want!r}"
    assert total > 0


def test_substring_error_false_positives_are_stream():
    """`"error"` 부분문자열만 가진 정상 출력이 error로 새지 않는다.

    이 부류가 코퍼스에 실제로 존재함(>0)을 함께 단언해 테스트가 공회전하지 않게 한다.
    """
    fixed = []
    for ctx, intentional, text in iter_corpus_variants():
        if intentional or spec_is_error(text, intentional):
            continue
        if "error" not in text.lower() and "traceback" not in text.lower():
            continue
        fixed.append(ctx)
        assert classify_output(text, intentional) == "stream", ctx
    assert fixed, "오탐 교정 대상이 코퍼스에서 사라졌다 — 테스트 의미 상실"


def test_matplotlib_placeholder_no_longer_classified_as_chart():
    seen = 0
    for ctx, intentional, text in iter_corpus_variants():
        if "[matplotlib figure]" not in text.lower() or intentional:
            continue
        seen += 1
        assert classify_output(text, intentional) == "stream", ctx
    assert seen > 0, "chart 휴리스틱 대상이 코퍼스에서 사라졌다 — 테스트 의미 상실"

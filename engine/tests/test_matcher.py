"""matcher 단위 테스트 — verify.ts/cell.ts 판정 시맨틱과 1:1."""
from __future__ import annotations

import time

from app.matcher import (
    classify_output,
    get_positions,
    is_whole_cell,
    normalize,
    validate_content,
    verify_placement,
)
from app.schemas import BlockSplit, CellVariant, Slot


def make_variant(**overrides) -> CellVariant:
    base = dict(
        full_solution="x = np.zeros((3, 32, 32))\nprint(x.shape)",
        slots=[
            Slot(id="s1", answer="np.zeros((3, 32, 32))"),
            Slot(id="s2", answer="x.shape"),
        ],
        # slot 모드 팔레트 = 슬롯 채움 블록(콘텐츠 정합: blocks == slots.answer)
        block_split=BlockSplit(blocks=["np.zeros((3, 32, 32))", "x.shape"]),
        distractors=None,
        static_output="(3, 32, 32)",
        reveal_on_complete=True,
        hints=None,
    )
    base.update(overrides)
    return CellVariant(**base)


def make_whole_cell_variant(**overrides) -> CellVariant:
    full = "x = np.zeros((3, 32, 32))\nprint(x.shape)"
    base = dict(
        full_solution=full,
        slots=[Slot(id="cell", answer=full)],
        block_split=BlockSplit(
            blocks=["x = np.zeros((3, 32, 32))", "print(x.shape)"]
        ),
        distractors=None,
        static_output="(3, 32, 32)",
        reveal_on_complete=True,
        hints=None,
    )
    base.update(overrides)
    return CellVariant(**base)


# --- normalize -------------------------------------------------------------

def test_normalize_collapses_whitespace_and_trims():
    assert normalize("  a\n\t b   c  ") == "a b c"
    assert normalize("a b c") == "a b c"
    assert normalize("   ") == ""


# --- is_whole_cell / get_positions ------------------------------------------

def test_is_whole_cell():
    assert is_whole_cell(make_whole_cell_variant()) is True
    assert is_whole_cell(make_variant()) is False


def test_get_positions_slot_mode_uses_slot_ids():
    positions = get_positions(make_variant())
    assert [p.key for p in positions] == ["s1", "s2"]
    assert [p.expected for p in positions] == [
        "np.zeros((3, 32, 32))",
        "x.shape",
    ]


def test_get_positions_whole_cell_uses_block_split_order():
    positions = get_positions(make_whole_cell_variant())
    assert [p.key for p in positions] == ["cell#0", "cell#1"]
    assert [p.expected for p in positions] == [
        "x = np.zeros((3, 32, 32))",
        "print(x.shape)",
    ]


# --- classify_output ---------------------------------------------------------

def test_classify_output_intentional_error_takes_priority():
    # 내용상 chart여도 intentional_error가 우선
    assert classify_output("[matplotlib figure]", True) == "error"


def test_classify_output_error():
    assert classify_output("Traceback (most recent call last): ...", False) == "error"
    assert classify_output("RuntimeError: shape mismatch", False) == "error"


def test_classify_output_chart():
    assert classify_output("[matplotlib figure]", False) == "chart"
    assert classify_output("학습 곡선 출력", False) == "chart"


def test_classify_output_table():
    assert classify_output("a | b\n1 | 2", False) == "table"
    # 파이프가 없는 줄이 하나라도 있으면 table 아님
    assert classify_output("a | b\nplain line", False) == "stream"
    # 한 줄이면 table 아님
    assert classify_output("a | b", False) == "stream"


def test_classify_output_stream_default():
    assert classify_output("epoch 0 loss=2.31", False) == "stream"


# --- verify_placement --------------------------------------------------------

def test_correct_placement_returns_outputs():
    v = make_variant()
    resp = verify_placement(
        "cell-x", "easy", "numpy", v, False, ["np.zeros((3, 32, 32))", "x.shape"]
    )
    assert resp.correct is True
    assert [r.correct for r in resp.slot_results] == [True, True]
    assert len(resp.outputs) == 1
    assert resp.outputs[0].text == v.static_output
    assert resp.outputs[0].type == "stream"
    assert resp.reveal_on_complete is True
    assert resp.meta.deterministic is True
    assert resp.meta.llm_cost_usd == 0


def test_incorrect_placement_flags_per_slot_and_empty_outputs():
    v = make_variant()
    resp = verify_placement(
        "cell-x", "easy", "numpy", v, False, ["np.zeros((3, 32, 32))", "wrong"]
    )
    assert resp.correct is False
    assert [r.correct for r in resp.slot_results] == [True, False]
    assert resp.slot_results[1].placed == "wrong"
    assert resp.outputs == []


def test_missing_placement_is_none_and_incorrect():
    v = make_variant()
    resp = verify_placement(
        "cell-x", "easy", "numpy", v, False, ["np.zeros((3, 32, 32))"]
    )
    assert resp.correct is False
    assert resp.slot_results[1].placed is None
    assert resp.slot_results[1].correct is False


def test_placement_matching_is_whitespace_normalized():
    v = make_variant()
    resp = verify_placement(
        "cell-x", "easy", "numpy", v, False,
        ["  np.zeros((3,   32, 32))  ".replace(",   ", ", "), "x.shape\n"],
    )
    assert resp.correct is True


def test_whole_cell_slot_ids_are_cell_hash_i():
    v = make_whole_cell_variant()
    resp = verify_placement(
        "cell-x", "hard", "pytorch", v, False, list(v.block_split.blocks)
    )
    assert resp.correct is True
    assert [r.slot_id for r in resp.slot_results] == ["cell#0", "cell#1"]


# --- 결정론 -----------------------------------------------------------------

def test_determinism_100_runs_identical_dict():
    v = make_variant()
    args = ("cell-x", "medium", "tensorflow", v, False,
            ["np.zeros((3, 32, 32))", "wrong"])
    first = verify_placement(*args).model_dump()
    for _ in range(99):
        assert verify_placement(*args).model_dump() == first


# --- 콘텐츠 정합 --------------------------------------------------------------

def test_validate_content_ok():
    assert validate_content(make_variant(), "easy") == []
    assert validate_content(
        make_variant(distractors=["a", "b"]), "medium"
    ) == []


def test_validate_content_whole_cell_join_mismatch():
    # whole-cell: 결합(공백 정규화) != full_solution → 위반
    v = make_whole_cell_variant(
        block_split=BlockSplit(blocks=["totally", "different"])
    )
    violations = validate_content(v, "hard")
    assert any("full_solution" in x for x in violations)


def test_validate_content_whole_cell_join_is_whitespace_normalized():
    # 결합이 공백 차이만 있으면 정합
    v = make_whole_cell_variant()
    v2 = make_whole_cell_variant(
        block_split=BlockSplit(blocks=[b + "  " for b in v.block_split.blocks])
    )
    assert validate_content(v2, "hard") == []


def test_validate_content_slot_mode_blocks_must_match_slot_answers():
    v = make_variant(block_split=BlockSplit(blocks=["totally", "different"]))
    violations = validate_content(v, "easy")
    assert any("slots" in x for x in violations)


def test_validate_content_slot_mode_block_must_be_in_full_solution():
    v = make_variant(
        slots=[Slot(id="s1", answer="not_in_solution()")],
        block_split=BlockSplit(blocks=["not_in_solution()"]),
    )
    violations = validate_content(v, "easy")
    assert any("full_solution" in x for x in violations)


def test_validate_content_medium_distractor_count():
    v = make_variant(distractors=["only-one"])  # blocks == 2
    violations = validate_content(v, "medium")
    assert any("distractors" in x for x in violations)


def test_validate_content_easy_hard_no_distractors():
    v = make_variant(distractors=["x"])
    assert validate_content(v, "easy")
    assert validate_content(v, "hard")
    # None/빈 배열은 허용
    assert validate_content(make_variant(distractors=[]), "easy") == []
    assert validate_content(make_variant(distractors=None), "hard") == []


# --- 성능 (NFR 증거) ----------------------------------------------------------

def test_verify_placement_p95_under_100ms():
    v = make_variant()
    args = ("cell-x", "easy", "numpy", v, False,
            ["np.zeros((3, 32, 32))", "x.shape"])
    durations = []
    for _ in range(500):
        t0 = time.perf_counter()
        verify_placement(*args)
        durations.append(time.perf_counter() - t0)
    durations.sort()
    p95 = durations[int(len(durations) * 0.95) - 1]
    assert p95 < 0.100, f"p95={p95 * 1000:.3f}ms"

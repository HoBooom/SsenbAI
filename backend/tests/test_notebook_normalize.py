"""시드 레거시 어댑터 + 저작 게이트 단위 테스트 (계약 §3.4, content-schema §4.0).

DB를 쓰지 않는 순수 함수 테스트 — normalize_notebook_doc의 입력 2형태 처리와
보존 전용 스택(tensorflow) 저작 금지 강제를 검증한다.
"""

import pytest

from scripts.seed import normalize_notebook_doc


def _variants(*difficulties):
    v = {
        "full_solution": "x = 1",
        "slots": [{"id": "s1", "answer": "1"}],
        "block_split": {"blocks": ["1"]},
        "static_output": "",
        "reveal_on_complete": False,
    }
    return {d: dict(v) for d in difficulties}


def _doc(cell):
    return {"schema_version": "notebook.v1", "cells": [cell]}


def _code_cell(**kw):
    return {"id": "cell-x", "type": "code", "intentional_error": False,
            "learning_objective": "", **kw}


def test_legacy_frameworks_become_implementations_in_registered_order():
    doc = _doc(_code_cell(frameworks={
        "pytorch": {"variants": _variants("easy")},
        "numpy": {"variants": _variants("easy")},
    }))
    cell = normalize_notebook_doc(doc)["cells"][0]
    assert "frameworks" not in cell
    # 순서 = _LEGACY_FRAMEWORK_ORDER(numpy, pytorch), role은 numpy만 scratch
    assert [(i["stack"], i["role"]) for i in cell["implementations"]] == [
        ("numpy", "scratch"), ("pytorch", "practice"),
    ]
    # archived 판단은 하지 않는다(계약 D4 — 저작 결정이며 코드가 추측하지 않는다)
    assert "archived_implementations" not in cell


def test_unregistered_legacy_keys_sort_after_registered_ones():
    doc = _doc(_code_cell(frameworks={
        "sql": {"variants": _variants("easy")},
        "pandas": {"variants": _variants("easy")},
        "numpy": {"variants": _variants("easy")},
    }))
    cell = normalize_notebook_doc(doc)["cells"][0]
    assert [i["stack"] for i in cell["implementations"]] == ["numpy", "pandas", "sql"]


def test_already_normalized_doc_is_untouched():
    impls = [{"stack": "pandas", "role": "practice", "variants": _variants("easy", "medium")}]
    doc = _doc(_code_cell(implementations=impls))
    assert normalize_notebook_doc(doc)["cells"][0]["implementations"] == impls


def test_markdown_cell_is_noop():
    doc = _doc({"id": "cell-md", "type": "markdown", "source": "# hi"})
    assert normalize_notebook_doc(doc) == doc


def test_both_forms_present_is_rejected():
    doc = _doc(_code_cell(
        implementations=[{"stack": "numpy", "role": "scratch", "variants": _variants("easy")}],
        frameworks={"numpy": {"variants": _variants("easy")}},
    ))
    with pytest.raises(RuntimeError, match="이중 형태 금지"):
        normalize_notebook_doc(doc)


def test_unregistered_stack_is_rejected():
    doc = _doc(_code_cell(
        implementations=[{"stack": "keras", "role": "practice", "variants": _variants("easy")}]
    ))
    with pytest.raises(RuntimeError, match="미등록 stack"):
        normalize_notebook_doc(doc)


def test_unregistered_role_is_rejected():
    doc = _doc(_code_cell(
        implementations=[{"stack": "numpy", "role": "reference", "variants": _variants("easy")}]
    ))
    with pytest.raises(RuntimeError, match="미등록 role"):
        normalize_notebook_doc(doc)


def test_preserved_only_stack_rejected_in_implementations():
    """tensorflow 신규 저작 금지 — implementations[]에 오면 게이트 반려(content-schema §4.0)."""
    doc = _doc(_code_cell(
        implementations=[{"stack": "tensorflow", "role": "practice", "variants": _variants("easy")}]
    ))
    with pytest.raises(RuntimeError, match="보존 전용 스택"):
        normalize_notebook_doc(doc)


def test_preserved_only_stack_allowed_in_archived_implementations():
    """기존 저작분은 archived_implementations[]로만 유지할 수 있다."""
    doc = _doc(_code_cell(
        implementations=[{"stack": "numpy", "role": "scratch", "variants": _variants("easy")}],
        archived_implementations=[
            {"stack": "tensorflow", "role": "practice", "variants": _variants("easy")}
        ],
    ))
    cell = normalize_notebook_doc(doc)["cells"][0]
    assert cell["archived_implementations"][0]["stack"] == "tensorflow"


def test_legacy_doc_with_tensorflow_is_rejected():
    """레거시 어댑터는 archived를 추측하지 않으므로(D4), tensorflow를 담은 구 형태는
    implementations[]로 변환되어 저작 게이트에 걸린다 — 저작자가 수동으로 archived로 옮겨야 한다."""
    doc = _doc(_code_cell(frameworks={
        "numpy": {"variants": _variants("easy")},
        "tensorflow": {"variants": _variants("easy")},
    }))
    with pytest.raises(RuntimeError, match="보존 전용 스택"):
        normalize_notebook_doc(doc)

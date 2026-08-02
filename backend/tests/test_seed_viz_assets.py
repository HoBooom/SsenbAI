"""시각자료 seed 게이트와 content-schema §6.3 계약의 회귀 테스트."""

import pytest

from scripts.seed import load_viz_assets


def _lesson_dir(tmp_path):
    lesson = tmp_path / "sample-lesson"
    visualizations = lesson / "visualizations"
    visualizations.mkdir(parents=True)
    (visualizations / "sample.html").write_text(
        "<!doctype html><html><body>sample</body></html>", encoding="utf-8"
    )
    return lesson


def _viz(sandbox):
    item = {
        "id": "sample-viz",
        "type": "interactive",
        "asset": "sample.html",
    }
    if sandbox is not None:
        item["sandbox"] = sandbox
    return {"schema_version": "viz.v1", "items": [item]}


def test_max_height_only_sandbox_is_accepted(tmp_path):
    """신규 저작은 max_height_px만 적는다(content-schema §6.3)."""
    lesson = _lesson_dir(tmp_path)

    assets = load_viz_assets(lesson, _viz({"max_height_px": 820}))

    assert assets == {
        "sample-viz": "<!doctype html><html><body>sample</body></html>"
    }


def test_missing_sandbox_is_rejected(tmp_path):
    lesson = _lesson_dir(tmp_path)

    with pytest.raises(RuntimeError, match="sandbox 선언 누락"):
        load_viz_assets(lesson, _viz(None))


def test_legacy_allow_same_origin_is_rejected(tmp_path):
    lesson = _lesson_dir(tmp_path)

    with pytest.raises(RuntimeError, match="allow-same-origin 금지"):
        load_viz_assets(
            lesson,
            _viz({"iframe_attrs": "allow-scripts allow-same-origin"}),
        )


def test_non_string_legacy_iframe_attrs_is_rejected(tmp_path):
    lesson = _lesson_dir(tmp_path)

    with pytest.raises(RuntimeError, match="iframe_attrs 형식 위반"):
        load_viz_assets(lesson, _viz({"iframe_attrs": ["allow-scripts"]}))

#!/usr/bin/env python3
"""Regenerate the 30 clustering visual cores and refresh their embedded frames.

All paths are derived from this file. Korean is the default; the source strings
remain available through ``VIZ_LANG=en`` in ``clusterviz.py``.
"""
from __future__ import annotations

import base64
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image


SRC = Path(__file__).resolve().parent
VIZ = SRC.parent
INDEX = VIZ / "index.json"
STATE_RE = re.compile(r"  var STATES=(\[.*?\]);\n  var controls=", re.DOTALL)


def load_items() -> list[dict]:
    data = json.loads(INDEX.read_text(encoding="utf-8"))
    items = data["items"]
    assert len(items) == 30, f"expected 30 visualizations, got {len(items)}"
    return items


def read_states(html_path: Path) -> list[dict]:
    match = STATE_RE.search(html_path.read_text(encoding="utf-8"))
    assert match, f"missing embedded STATES: {html_path.name}"
    return json.loads(match.group(1))


def replace_one(pattern: str, replacement: str, html: str, viz_id: str) -> str:
    updated, count = re.subn(pattern, replacement, html, count=1)
    assert count == 1, f"wrapper element missing for {viz_id}: {pattern}"
    return updated


def render_sources(items: list[dict]) -> None:
    with tempfile.TemporaryDirectory(prefix="ssenbai-ml12-mpl-") as mpl_cache:
        env = os.environ.copy()
        env.update({"VIZ_LANG": "ko", "MPLCONFIGDIR": mpl_cache, "LOKY_MAX_CPU_COUNT": "8"})
        for item in items:
            source = SRC / f"{item['id']}.py"
            assert source.is_file(), f"missing source: {source.relative_to(VIZ)}"
            subprocess.run([sys.executable, str(source)], cwd=VIZ, env=env, check=True)


def refresh_html(item: dict) -> tuple[int, int]:
    viz_id = item["id"]
    html_path = VIZ / item["asset"]
    states = read_states(html_path)
    frame_dir = VIZ / "frames" / viz_id
    actual = sorted(path.stem for path in frame_dir.glob("*.webp"))
    expected = sorted(state["id"] for state in states)
    assert actual == expected, f"state mismatch for {viz_id}: {actual} != {expected}"

    for state in states:
        frame = frame_dir / f"{state['id']}.webp"
        with Image.open(frame) as image:
            assert image.size == (1280, 720), f"unexpected size: {frame} {image.size}"
        payload = frame.read_bytes()
        state["webp"] = base64.b64encode(payload).decode("ascii")
        state["sha256_hint"] = len(payload)

    html = html_path.read_text(encoding="utf-8")
    html = STATE_RE.sub(
        "  var STATES=" + json.dumps(states, ensure_ascii=False) + ";\n  var controls=",
        html,
        count=1,
    )
    html = replace_one(
        r'<div class="kicker"[^>]*>.*?</div>',
        '<div class="kicker" data-en="DETERMINISTIC FIXTURE · KOREAN CORE DIAGRAM">결정론 fixture · 한국어 핵심 도식</div>',
        html,
        viz_id,
    )
    html = replace_one(
        r'<p class="source">.*?</p>',
        '<p class="source">저장소 상대경로의 결정론 소스로 한국어 핵심 도식을 재생성했습니다. 영어 원문은 생성 소스에 보존합니다.</p>',
        html,
        viz_id,
    )
    html = replace_one(
        r'<span class="sr"[^>]*>.*?</span>',
        '<span class="sr" data-en="The English source strings remain available through VIZ_LANG=en.">영어 원문 문자열은 VIZ_LANG=en 재생성 경로에 보존되어 있습니다.</span>',
        html,
        viz_id,
    )
    html_path.write_text(html, encoding="utf-8")
    return len(states), sum(state["sha256_hint"] for state in states)


def main() -> None:
    items = load_items()
    before = {item["id"]: [state["id"] for state in read_states(VIZ / item["asset"])] for item in items}
    render_sources(items)
    total_states = 0
    total_bytes = 0
    for item in items:
        state_count, byte_count = refresh_html(item)
        total_states += state_count
        total_bytes += byte_count
        after = [state["id"] for state in read_states(VIZ / item["asset"])]
        assert after == before[item["id"]], f"state order changed: {item['id']}"
    assert total_states == 91, f"expected 91 states, got {total_states}"
    print(f"rendered {len(items)} assets / {total_states} states / {total_bytes} embedded bytes")


if __name__ == "__main__":
    main()

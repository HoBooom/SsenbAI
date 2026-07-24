#!/usr/bin/env python3
"""concat-vs-merge — 아래로 잇기와 옆으로 붙이기 (섹션 merge-and-concat).

난점: 두 연산의 차이를 "방향"으로만 외우면 언제 무엇을 쓸지 못 고른다. concat은 같은 종류의
      다른 조각(스키마 계약), merge는 같은 대상의 다른 정보(키 관계)라는 기준이 핵심.
표현: 왼쪽 concat(4+4=8), 오른쪽 merge(8->8)를 같은 프레임에서 표 격자로 대비
      (programming-data-track §6 "DataFrame·JOIN" 매핑).

상태: concat / merge.

측정 근거: 7.5 실측 — concat 4+4=8행 line_id 유일, merge 8->8행, both 6 / left_only 2.
실행: tools/viz/.venv/bin/python concat-vs-merge.py
"""
from pathlib import Path

from tableframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL,
                        PRIMARY, PRIMARY_FILL, SANS, Rectangle, arrow, box,
                        canvas, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "concat-vs-merge"

RH = 5.0
HEAD = {
    "concat": "concat:  same kind, different chunks   ->   stack down",
    "merge": "merge:  same subject, different facts   ->   attach across",
}
FOOT = {
    "concat": "check the column contract first:  names, order, dtypes",
    "merge": "check the key relation first:  which side must be unique",
}


def rowcell(ax, x, y, w, text, edge, face, tcol, lw=2.0, fs=12.5, weight="normal"):
    ax.add_patch(Rectangle((x, y), w, RH, facecolor=face, edgecolor=edge,
                           linewidth=lw, zorder=3, joinstyle="miter"))
    ax.text(x + w / 2, y + RH / 2, text, ha="center", va="center", fontsize=fs,
            color=tcol, fontfamily=MONO, fontweight=weight, zorder=5)


def draw(state):
    fig, ax = canvas()
    title(ax, HEAD[state])

    if state == "concat":
        # batch_a (4행)  +  batch_b (4행)  ->  all_lines (8행)
        note(ax, 14.0, 74.0, "batch_a", color=PRIMARY, size=15, family=MONO)
        for i in range(4):
            rowcell(ax, 6.0, 68.0 - i * RH, 22.0, f"line_id {i + 1}",
                    PRIMARY, PRIMARY_FILL, PRIMARY)
        note(ax, 14.0, 42.0, "batch_b", color=ORANGE, size=15, family=MONO)
        for i in range(4):
            rowcell(ax, 6.0, 36.0 - i * RH, 22.0, f"line_id {i + 5}",
                    ORANGE, ORANGE_FILL, ORANGE)

        arrow(ax, (31.0, 45.0), (43.0, 45.0), color=INK, lw=2.8)
        note(ax, 37.0, 49.0, "concat", color=INK, size=14, ha="center", family=MONO)
        note(ax, 37.0, 41.0, "axis=0", color=MUTED, size=12.5, ha="center", family=MONO)

        note(ax, 55.0, 74.0, "all_lines", color=INK, size=15, family=MONO)
        for i in range(8):
            edge, face = (PRIMARY, PRIMARY_FILL) if i < 4 else (ORANGE, ORANGE_FILL)
            rowcell(ax, 47.0, 68.0 - i * RH, 22.0, f"line_id {i + 1}",
                    edge, face, edge)
        note(ax, 73.0, 45.0, "rows\n4 + 4 = 8", color=INK, size=15, family=MONO)
        note(ax, 73.0, 36.0, "line_id\nunique: True", color=MUTED, size=12.5, family=MONO)

    else:
        # all_lines (8행) + customers (2행) -> enriched (8행 + Country)
        note(ax, 6.0, 74.0, "all_lines", color=INK, size=15, family=MONO)
        keys = ["13085", "13085", "13085", "13085", "16321", "16321", "<NA>", "<NA>"]
        for i, k in enumerate(keys):
            hit = k != "<NA>"
            rowcell(ax, 6.0, 68.0 - i * RH, 20.0, k,
                    PRIMARY if hit else MUTED,
                    PRIMARY_FILL if hit else CANVAS,
                    PRIMARY if hit else MUTED)
        note(ax, 6.0, 24.0, "Customer ID", color=MUTED, size=12.5, family=MONO)

        note(ax, 34.0, 74.0, "customers", color=ORANGE, size=15, family=MONO)
        for i, (k, c) in enumerate([("13085", "UK"), ("16321", "AU")]):
            rowcell(ax, 34.0, 68.0 - i * RH, 12.0, k, ORANGE, ORANGE_FILL, ORANGE)
            rowcell(ax, 46.0, 68.0 - i * RH, 12.0, c, ORANGE, CANVAS, INK)
        note(ax, 34.0, 55.0, "key unique: True", color=MUTED, size=12.5, family=MONO)
        note(ax, 34.0, 50.0, 'validate="m:1"', color=ORANGE, size=13, family=MONO)

        arrow(ax, (60.0, 45.0), (68.0, 45.0), color=INK, lw=2.8)
        note(ax, 64.0, 49.0, "merge", color=INK, size=14, ha="center", family=MONO)
        note(ax, 64.0, 41.0, 'how="left"', color=MUTED, size=12.5, ha="center", family=MONO)

        note(ax, 71.0, 74.0, "enriched", color=INK, size=15, family=MONO)
        for i, k in enumerate(keys):
            hit = k != "<NA>"
            country = ("UK" if k == "13085" else "AU") if hit else "NaN"
            rowcell(ax, 71.0, 68.0 - i * RH, 11.0, k,
                    PRIMARY if hit else MUTED,
                    PRIMARY_FILL if hit else CANVAS,
                    PRIMARY if hit else MUTED)
            rowcell(ax, 82.0, 68.0 - i * RH, 11.0, country,
                    ORANGE if hit else MUTED, CANVAS,
                    INK if hit else MUTED)
        note(ax, 71.0, 24.0, "rows  8  ->  8", color=INK, size=14.5, family=MONO)
        note(ax, 71.0, 19.0, "both 6  |  left_only 2", color=MUTED, size=12.5, family=MONO)

    note(ax, 50.0, 8.0, FOOT[state], color=INK, size=14.5, ha="center", family=MONO)
    save(fig, OUT, state)


for s in ("concat", "merge"):
    draw(s)

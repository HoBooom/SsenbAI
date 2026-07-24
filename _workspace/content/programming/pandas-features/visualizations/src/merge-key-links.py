#!/usr/bin/env python3
"""merge-key-links — 키 하나에 몇 줄이 걸리느냐가 결과 행 수를 정한다 (섹션 merge-and-concat).

난점: merge가 실행됐다는 사실과 정확히 붙었다는 사실이 다르다는 것. 오른쪽 키가 한 번만
      나오면 8행이 8행으로 유지되지만, 한 번 더 있으면 왼쪽 행이 조용히 복제된다.
표현: 아래 층 거래 8행 / 위 층 고객 2행을 키 선으로 잇는 층 다이어그램
      (programming-data-track §6 "JOIN — 두 표에서 결과 표로의 상태 전환").

상태: links / result / duplicate.

측정 근거: 7.5 실측 — 13085에 선 4개, 16321에 선 2개, 결측 2행은 선 0개.
      both 6 / left_only 2, 중복 키에서는 validate="m:1"이 MergeError로 차단.
실행: tools/viz/.venv/bin/python merge-key-links.py
"""
from pathlib import Path

from tableframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL,
                        PRIMARY, PRIMARY_FILL, SANS, Rectangle, arrow, box,
                        canvas, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "merge-key-links"

KEYS = ["13085", "13085", "13085", "13085", "16321", "16321", "<NA>", "<NA>"]
LX, LW = 8.0, 10.0        # 거래 칸
TOPY = 66.0               # 고객 층 y
BOTY = 26.0               # 거래 층 y
CH = 8.0

HEAD = {
    "links": "one customer key, many transaction lines  (m:1)",
    "result": "left join keeps every transaction line",
    "duplicate": "one duplicated key on the right would clone rows on the left",
}
FOOT = {
    "links": "13085 -> 4 lines    16321 -> 2 lines    <NA> -> 0 lines",
    "result": "rows 8 -> 8   |   both 6   |   left_only 2   (Country stays empty)",
    "duplicate": 'validate="m:1"  turns a silent 12-row result into  MergeError',
}


def draw(state):
    fig, ax = canvas()
    title(ax, HEAD[state])
    dup = state == "duplicate"

    # 고객 층
    cust = [("13085", "UK"), ("16321", "AU")] + ([("13085", "UK")] if dup else [])
    cxs = [26.0, 52.0] + ([78.0] if dup else [])
    for (k, c), cx in zip(cust, cxs):
        isdup = dup and cx == 78.0
        box(ax, cx, TOPY, 20.0, CH, f"{k}  {c}",
            face=ORANGE_FILL if not isdup else "#fdd9c2",
            edge=ORANGE, tcol=ORANGE if not isdup else INK,
            fs=14, lw=2.6 if not isdup else 3.2, family=MONO)
    note(ax, 8.0, TOPY + CH / 2, "customers", color=ORANGE, size=14, family=MONO)
    if dup:
        note(ax, 78.0, TOPY + CH + 3.0, "duplicate!", color=ORANGE, size=13,
             family=MONO)

    # 거래 층
    for i, k in enumerate(KEYS):
        x = LX + i * (LW + 1.2)
        hit = k != "<NA>"
        box(ax, x, BOTY, LW, CH, k,
            face=PRIMARY_FILL if hit else CANVAS,
            edge=PRIMARY if hit else MUTED,
            tcol=PRIMARY if hit else MUTED, fs=12.5, lw=2.4, family=MONO)
        if state == "result":
            country = ("UK" if k == "13085" else "AU") if hit else "NaN"
            box(ax, x, BOTY - 8.4, LW, CH, country,
                face=CANVAS, edge=ORANGE if hit else MUTED,
                tcol=INK if hit else MUTED, fs=12.5, lw=2.2, family=MONO)

    # 키 선
    for i, k in enumerate(KEYS):
        if k == "<NA>":
            continue
        x = LX + i * (LW + 1.2) + LW / 2
        targets = [26.0 + 10.0] if k == "13085" else [52.0 + 10.0]
        if dup and k == "13085":
            targets = [36.0, 88.0]
        for tx in targets:
            doubled = dup and k == "13085"
            ax.plot([x, tx], [BOTY + CH, TOPY], color=ORANGE if doubled else PRIMARY,
                    linewidth=2.6 if doubled else 2.0,
                    linestyle="-" if not doubled else "--", zorder=2)

    if state == "result":
        note(ax, 50.0, 14.0,
             "top row = Customer ID (all_lines)     bottom row = Country (enriched)",
             color=MUTED, size=13, ha="center", family=MONO)
    else:
        note(ax, 50.0, 20.0, "all_lines  (Customer ID)", color=PRIMARY, size=14,
             ha="center", family=MONO)
    if dup:
        note(ax, 50.0, 14.0, "4 left rows  x  2 matching right rows  =  8 cloned rows",
             color=ORANGE, size=14, ha="center", family=MONO)

    note(ax, 50.0, 8.0, FOOT[state], color=INK, size=14.5, ha="center", family=MONO)
    save(fig, OUT, state)


for s in ("links", "result", "duplicate"):
    draw(s)

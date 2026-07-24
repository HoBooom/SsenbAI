#!/usr/bin/env python3
"""file-format-layout-states — 같은 표를 행으로 쌓느냐 열로 쌓느냐 3상태
(섹션 data-file-formats).

난점: csv와 parquet의 차이가 "글자냐 이진이냐"로만 이해되고, 왜 열 하나만 읽을 때
속도 차이가 나는지가 연결되지 않는다.
표현: 숫자/문자 격자 + 디스크 배치 스트립(트랙 표준 §6 "DataFrame·결과 격자").

상태: row(행 단위 저장 = csv) / column(열 단위 저장 = parquet) /
      scan(score 한 열만 필요할 때 실제로 읽는 양).

본문 결속: 격자 값은 data-file-formats 절 code 블록의 samples.csv 3행과 동일.

실행: tools/viz/.venv/bin/python file-format-layout-states.py
"""
from pathlib import Path

from matplotlib.patches import Rectangle

from diagram import (FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                     PRIMARY_FILL, canvas, frame_border, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "file-format-layout-states"

HEAD = ["id", "label", "score"]
DATA = [["1", "spam", "0.92"], ["2", "ham", "0.13"], ["3", "spam", "0.77"]]

GX, GY, CW, CH = 8.0, 50.0, 14.0, 6.5   # grid origin(top-left), cell size
SX, SY, SW = 8.0, 30.0, 8.4             # strip origin, cell width


def cell(ax, x, y, w, h, text, face="#ffffff", edge=FAINT, color=INK, weight="normal",
         size=14):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge, linewidth=1.8,
                           zorder=2, joinstyle="miter"))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=size,
            color=color, fontfamily=MONO, fontweight=weight, zorder=3)


def grid(ax, highlight_rows=(), highlight_cols=(), color=PRIMARY, fill=PRIMARY_FILL):
    for c, h in enumerate(HEAD):
        cell(ax, GX + c * CW, GY + 3 * CH, CW, CH, h, face="#f3f4f6", color=MUTED,
             weight="bold")
    for r, row in enumerate(DATA):
        for c, v in enumerate(row):
            on = r in highlight_rows or c in highlight_cols
            cell(ax, GX + c * CW, GY + (2 - r) * CH, CW, CH, v,
                 face=fill if on else "#ffffff",
                 edge=color if on else FAINT,
                 color=color if on else INK,
                 weight="bold" if on else "normal")


def strip(ax, tokens, groups, active=None, color=PRIMARY, fill=PRIMARY_FILL):
    """디스크 배치 한 줄. groups: [(start, end, label)] 묶음 표시."""
    for i, t in enumerate(tokens):
        on = active is None or i in active
        cell(ax, SX + i * SW, SY, SW, CH, t,
             face=fill if on else "#ffffff",
             edge=color if on else FAINT,
             color=color if on else MUTED,
             weight="bold" if on else "normal", size=13)
    for start, end, label in groups:
        x0 = SX + start * SW
        w = (end - start + 1) * SW
        ax.add_patch(Rectangle((x0, SY - 1.4), w, CH + 2.8, facecolor="none",
                               edgecolor=color, linewidth=2.4, zorder=4,
                               joinstyle="miter"))
        ax.text(x0 + w / 2, SY - 4.6, label, ha="center", va="center", fontsize=13,
                color=color, fontfamily=MONO)


ROW_TOKENS = ["1", "spam", "0.92", "2", "ham", "0.13", "3", "spam", "0.77"]
COL_TOKENS = ["1", "2", "3", "spam", "ham", "spam", "0.92", "0.13", "0.77"]


def draw(state):
    fig, ax = canvas()
    frame_border(ax)

    if state == "row":
        title(ax, "Row layout: one line per record (csv)")
        grid(ax, highlight_rows=(0,))
        strip(ax, ROW_TOKENS, [(0, 2, "row 1"), (3, 5, "row 2"), (6, 8, "row 3")])
        note(ax, 56, 66, "on disk, the first row's three values", color=INK, size=15)
        note(ax, 56, 60, "sit next to each other", color=INK, size=15)
        note(ax, 8, 13, "great for appending a record, and readable in any text editor",
             color=MUTED, size=14, weight="normal")

    elif state == "column":
        title(ax, "Column layout: one block per column (parquet)")
        grid(ax, highlight_cols=(2,))
        strip(ax, COL_TOKENS, [(0, 2, "id"), (3, 5, "label"), (6, 8, "score")])
        note(ax, 56, 66, "now the score column is one block,", color=INK, size=15)
        note(ax, 56, 60, "so its values share one type", color=INK, size=15)
        note(ax, 8, 13, "the table is identical: only the order on disk changed",
             color=MUTED, size=14, weight="normal")

    else:
        title(ax, 'Reading only "score"')
        grid(ax, highlight_cols=(2,), color=ORANGE, fill=ORANGE_FILL)
        strip(ax, ROW_TOKENS, [(0, 8, "csv: every byte is read to reach one column")],
              color=ORANGE, fill=ORANGE_FILL)
        for i, t in enumerate(COL_TOKENS):
            on = i >= 6
            cell(ax, SX + i * SW, SY - 15.5, SW, CH, t,
                 face=PRIMARY_FILL if on else "#ffffff",
                 edge=PRIMARY if on else FAINT,
                 color=PRIMARY if on else FAINT,
                 weight="bold" if on else "normal", size=13)
        ax.add_patch(Rectangle((SX + 6 * SW, SY - 16.9), 3 * SW, CH + 2.8,
                               facecolor="none", edgecolor=PRIMARY, linewidth=2.4,
                               zorder=4, joinstyle="miter"))
        note(ax, SX + 7.5 * SW, SY - 20.1, "parquet: one block is read",
             color=PRIMARY, size=13, ha="center", weight="normal")
        note(ax, 56, 66, "same question, two very different", color=INK, size=15)
        note(ax, 56, 60, "amounts of disk work", color=INK, size=15)

    save(fig, OUT, state)


for s in ("row", "column", "scan"):
    draw(s)

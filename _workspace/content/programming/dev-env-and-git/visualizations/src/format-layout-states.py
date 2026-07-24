#!/usr/bin/env python3
"""format-layout-states — 같은 다섯 건이 CSV·JSON·Parquet에 놓이는 배치 비교
(섹션 data-file-formats, 3.4 시각자료 메모).

난점: 형식 차이를 확장자 취향으로 여긴다. 값은 그대로인데 "배치"와 "꺼내는 방법"이
달라진다는 것과, tags 리스트가 CSV에서 한 칸으로 눌린다는 점을 나란히 보여야 한다.
표현: 숫자 격자 + 블록 스트립(트랙 표준 §6 "DataFrame·결과 표").

상태: csv(행 묶음) / json(레코드 객체) / parquet(열 블록 + latency_ms만 읽기).
v4 md 3.4 표(request_id, user_id, model, latency_ms, ok, tags 6열, model 재추가)에 맞춰 재렌더.

실행: tools/viz/.venv/bin/python format-layout-states.py
"""
from pathlib import Path

from matplotlib.patches import Rectangle

from diagram import (FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                     PRIMARY_FILL, arrow, box, canvas, frame_border, note,
                     rows_in_box, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "format-layout-states"

COLS = ["request_id", "user_id", "model", "latency_ms", "ok", "tags"]
ROWS = [
    ["req-101", "7", "ranker-v2", "42", "true", "cache_miss"],
    ["req-102", "9", "ranker-v2", "128", "true", "cache_miss|retry"],
    ["req-103", "7", "ranker-v1", "31", "true", ""],
    ["req-104", "12", "ranker-v2", "0", "false", "validation_error"],
    ["req-105", "15", "ranker-v2", "87", "true", "cold_start"],
]
LAT_COL = 3  # latency_ms 열 인덱스

CELL_W = [15.0, 9.0, 15.0, 15.0, 7.0, 22.0]
X0, Y_TOP, ROW_H = 3.5, 66.0, 7.4


def cell(ax, x, y, w, h, text, face="#ffffff", edge=INK, color=INK, lw=2.0, size=11.5):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge, linewidth=lw,
                           zorder=2, joinstyle="miter"))
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=size,
                color=color, zorder=3, fontfamily=MONO)


def header(ax, highlight=None):
    x = X0
    for j, name in enumerate(COLS):
        hot = highlight == j
        cell(ax, x, Y_TOP, CELL_W[j], ROW_H, name,
             face=PRIMARY_FILL if hot else "#f3f4f6",
             edge=PRIMARY if hot else INK,
             color=PRIMARY if hot else MUTED, size=11)
        x += CELL_W[j]


def grid(ax, highlight_col=None):
    header(ax, highlight_col)
    for i, row in enumerate(ROWS):
        x = X0
        y = Y_TOP - (i + 1) * ROW_H
        for j, val in enumerate(row):
            hot = highlight_col == j
            cell(ax, x, y, CELL_W[j], ROW_H, val or "-",
                 face=PRIMARY_FILL if hot else "#ffffff",
                 edge=PRIMARY if hot else INK,
                 color=INK if val else MUTED)
            x += CELL_W[j]


def draw(state):
    fig, ax = canvas()
    frame_border(ax)

    if state == "csv":
        title(ax, "CSV  -  one row after another, all text")
        grid(ax)
        note(ax, 5, 22, "on disk:", color=MUTED, size=14, weight="normal")
        strip = 'req-102,9,ranker-v2,128,true,cache_miss|retry'
        ax.text(5, 16.5, strip, ha="left", va="center", fontsize=15, color=INK,
                fontfamily=MONO, fontweight="bold", zorder=4)
        note(ax, 5, 11, "the list became one cell: the reader must know the separator",
             color=ORANGE, size=14)

    elif state == "json":
        title(ax, "JSON  -  one record at a time, types kept")
        grid(ax)
        lines = [
            '{"request_id": "req-102",',
            ' "user": {"id": 9, "tier": "free"},',
            ' "model": "ranker-v2",',
            ' "latency_ms": 128, "ok": true,',
            ' "tags": ["cache_miss", "retry"]}',
        ]
        box(ax, 5, 6.0, 62, 22.0, None, None, edge=PRIMARY)
        rows_in_box(ax, 8, 25.0, lines, color=INK, size=12.5, dy=4.3)
        note(ax, 70, 20, "nesting and list survive", color=PRIMARY, size=14)
        note(ax, 70, 14, "but each record may differ", color=MUTED, size=13.5,
             weight="normal")

    else:
        title(ax, "Parquet  -  values regrouped by column")
        grid(ax, highlight_col=LAT_COL)
        note(ax, 5, 24, "on disk:", color=MUTED, size=14, weight="normal")
        block_w, gap = 13.0, 1.0
        x = 5.0
        cx_hot = None
        for j, name in enumerate(COLS):
            hot = j == LAT_COL
            cell(ax, x, 13.5, block_w, 7.0, name,
                 face=PRIMARY_FILL if hot else "#ffffff",
                 edge=PRIMARY if hot else FAINT,
                 color=PRIMARY if hot else MUTED, size=9.5,
                 lw=2.6 if hot else 1.6)
            if hot:
                cx_hot = x + block_w / 2
            x += block_w + gap
        arrow(ax, cx_hot, 27.0, cx_hot, 21.5, color=PRIMARY)
        note(ax, 5, 9.5, "read one block, skip the other five", color=PRIMARY, size=14.5)

    save(fig, OUT, state)


for s in ("csv", "json", "parquet"):
    draw(s)

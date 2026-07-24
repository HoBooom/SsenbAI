#!/usr/bin/env python3
"""cwd-resolution-states — 같은 상대경로가 작업 폴더에 따라 다른 곳을 가리킨다 3상태
(섹션 paths-and-files).

난점: 상대경로가 "파일이 있는 곳"이 아니라 "작업 폴더 + 경로"로 계산된다는 사실이
글로는 잡히지 않는다. 그래서 같은 코드가 어제는 되고 오늘은 FileNotFoundError를 낸다.
표현: 폴더 트리 + 해석 결과를 상태로 분해(트랙 표준 §6 "구조·흐름").

상태: tree(폴더 구조) / from-project(cwd=project — 성공) / from-notebooks(cwd=notebooks — 실패).

실행: tools/viz/.venv/bin/python cwd-resolution-states.py
"""
from pathlib import Path

from diagram import (FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                     PRIMARY_FILL, arrow, box, canvas, cross, frame_border,
                     note, rows_in_box, save, title)
from textframe import band

OUT = Path(__file__).resolve().parent.parent / "frames" / "cwd-resolution-states"

TREE = [
    "workspace/",
    "  project/",
    "    data/",
    "      train.csv",
    "  notebooks/",
]
PROJECT_ROW = 1
NOTEBOOKS_ROW = 4
TARGET_ROW = 3

X, Y_TOP, DY = 9.0, 68.0, 5.4


def y_of(i):
    return Y_TOP - i * DY


def tree_rows(ax, highlight=None, color=PRIMARY):
    if highlight is not None:
        band(ax, 6.5, y_of(highlight) - 2.4, 34, 4.8, PRIMARY_FILL if color == PRIMARY
             else ORANGE_FILL, color, lw=2.0)
    rows = []
    for i, t in enumerate(TREE):
        c, w = INK, "normal"
        if highlight is not None and i == highlight:
            c, w = color, "bold"
        rows.append((t, c, w))
    for i, (t, c, w) in enumerate(rows):
        ax.text(X, y_of(i), t, ha="left", va="center", fontsize=15.5, color=c,
                fontfamily="DejaVu Sans Mono", fontweight=w, zorder=3)


def draw(state):
    fig, ax = canvas()
    frame_border(ax)

    if state == "tree":
        title(ax, "One file, two places to stand")
        tree_rows(ax)
        box(ax, 55, 52, 38, 20, 'open("data/train.csv")', "the same line of code",
            edge=MUTED, mono=True, size=15)
        note(ax, 74, 44, "where does this path start from?", color=INK, size=15,
             ha="center")
        note(ax, 50, 20, "a relative path is not a place: it is current folder + path",
             color=INK, size=15, ha="center")
        note(ax, 50, 14, "so the answer depends on where the process is standing",
             color=MUTED, size=14, ha="center", weight="normal")

    elif state == "from-project":
        title(ax, "Standing in project/")
        tree_rows(ax, highlight=PROJECT_ROW, color=PRIMARY)
        note(ax, 45, y_of(PROJECT_ROW), "<- cwd", color=PRIMARY, size=15)
        box(ax, 55, 58, 40, 14, 'cwd + "data/train.csv"', edge=PRIMARY, mono=True, size=15)
        arrow(ax, 75, 57, 75, 50, color=PRIMARY)
        box(ax, 52, 36, 46, 13, "project/data/train.csv", "exists = True",
            face=PRIMARY_FILL, edge=PRIMARY, mono=True, size=15)
        note(ax, 50, 20, "the file opens, and nothing looks fragile yet",
             color=INK, size=15, ha="center")

    else:
        title(ax, "Standing in notebooks/")
        tree_rows(ax, highlight=NOTEBOOKS_ROW, color=ORANGE)
        note(ax, 45, y_of(NOTEBOOKS_ROW), "<- cwd", color=ORANGE, size=15)
        box(ax, 55, 58, 40, 14, 'cwd + "data/train.csv"', edge=ORANGE, mono=True, size=15)
        arrow(ax, 75, 57, 75, 50, color=ORANGE)
        box(ax, 52, 36, 46, 13, "notebooks/data/train.csv", "exists = False",
            face=ORANGE_FILL, edge=ORANGE, mono=True, size=15)
        note(ax, 50, 20, "FileNotFoundError: [Errno 2] No such file or directory",
             color=ORANGE, size=15, ha="center")
        note(ax, 50, 14, "same code, same file, different folder to stand in",
             color=MUTED, size=14, ha="center", weight="normal")

    save(fig, OUT, state)


for s in ("tree", "from-project", "from-notebooks"):
    draw(s)

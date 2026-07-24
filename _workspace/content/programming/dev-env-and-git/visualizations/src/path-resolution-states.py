#!/usr/bin/env python3
"""path-resolution-states — 파일 트리와 세 개의 작업 폴더에서의 경로 해석도
(섹션 paths-and-files, 3.2 시각자료 메모).

난점: 상대경로 문자열이 같으면 같은 파일을 가리킨다고 믿는다. 기준점(cwd)이 바뀌면
같은 한 줄이 다른 절대경로로 계산된다는 것을 트리와 나란히 놓고 보여야 한다.
표현: 파일 트리 + 화살표(트랙 표준 §6 "환경 구조").

상태: from-project / from-notebooks / from-workspace (셋 다 같은 relative 한 줄).

실행: tools/viz/.venv/bin/python path-resolution-states.py
"""
from pathlib import Path

from diagram import (FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                     PRIMARY_FILL, arrow, box, canvas, cross, frame_border,
                     note, rows_in_box, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "path-resolution-states"

TREE = [
    "penguin-lab/",
    "  data/",
    "    raw/",
    "      penguins.csv",
    "  notebooks/",
    "    explore.ipynb",
    "  src/",
    "    train.py",
]

CASES = {
    "from-project": ("/workspace/penguin-lab",
                     "/workspace/penguin-lab/data/raw/penguins.csv", True,
                     "Standing at the project root"),
    "from-notebooks": ("/workspace/penguin-lab/notebooks",
                       "/workspace/penguin-lab/notebooks/data/raw/penguins.csv", False,
                       "Standing one level down, in notebooks/"),
    "from-workspace": ("/workspace",
                       "/workspace/data/raw/penguins.csv", False,
                       "Standing outside the project"),
}


def draw(state):
    cwd, resolved, ok, heading = CASES[state]
    fig, ax = canvas()
    frame_border(ax)
    title(ax, heading)

    color = PRIMARY if ok else ORANGE

    # 왼쪽: 고정된 파일 트리
    box(ax, 6, 20, 34, 54)
    note(ax, 23, 70, "the tree never changes", color=MUTED, size=14, ha="center",
         weight="normal")
    for i, row in enumerate(TREE):
        y = 63 - i * 5.2
        highlight = row.strip() == "penguins.csv"
        ax.text(9, y, row, ha="left", va="center", fontsize=14,
                color=PRIMARY if highlight else INK, zorder=4, fontfamily=MONO,
                fontweight="bold" if highlight else "normal")

    # 오른쪽: 같은 한 줄 + 기준점 + 계산 결과
    box(ax, 48, 62, 46, 12, 'Path("data/raw/penguins.csv")', None,
        edge=INK, mono=True, size=14)
    box(ax, 48, 44, 46, 12, cwd, "current working directory",
        edge=color, face=PRIMARY_FILL if ok else ORANGE_FILL, mono=True, size=14)
    arrow(ax, 71, 61.5, 71, 57, color=INK)
    arrow(ax, 71, 43.5, 71, 38, color=color)

    box(ax, 48, 25, 46, 12, None, None, edge=color,
        face=PRIMARY_FILL if ok else ORANGE_FILL)
    ax.text(71, 32.5, resolved, ha="center", va="center", fontsize=12.5,
            color=INK, zorder=4, fontfamily=MONO, fontweight="bold")
    ax.text(71, 28.5, "exists = True" if ok else "exists = False", ha="center",
            va="center", fontsize=13, color=color, zorder=4, fontfamily=MONO,
            fontweight="bold")

    if ok:
        arrow(ax, 47.5, 31, 41, 47.8, color=PRIMARY)
        note(ax, 50, 13, "one string, one base point, one real file",
             color=INK, size=15, ha="center")
    else:
        cross(ax, 44, 31, size=2.4)
        note(ax, 50, 13, "same string, different base point, no such file",
             color=ORANGE, size=15, ha="center")

    save(fig, OUT, state)


for s in CASES:
    draw(s)

#!/usr/bin/env python3
"""search-space-budget (V11-25) — search 공간과 예산 소비.

난점: 같은 후보 수라도 탐색 전략에 따라 공간 커버와 병렬 비용(fit 횟수)이 다르다.
표현: 2D parameter 공간(0..100)에 grid 격자/random 점/sequential 경로를 그리고,
      fit-count = candidates x folds x seeds 상자를 함께 보여준다.
출처: scikit-learn grid / randomized search guide. 후보 좌표 하드코딩.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en) 두 번째 인자로 보존.

실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python search-space-budget.py
"""
from pathlib import Path

from matplotlib.patches import Rectangle

from tableframe import (FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                        PRIMARY_FILL, SANS, L, box, canvas, note, save, table,
                        title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "search-space-budget"

# 플롯 영역(0..100 param -> 캔버스 좌표)
PX0, PY0, PW, PH = 10.0, 32.0, 52.0, 48.0

GRID_VALS = [10, 30, 50, 70, 90]  # 5x5 -> 25
RANDOM_PTS = [
    (7, 83), (15, 42), (22, 68), (31, 12), (38, 55), (44, 91), (52, 27),
    (59, 73), (66, 38), (73, 88), (81, 19), (88, 61), (94, 45), (11, 29),
    (19, 77), (27, 52), (35, 84), (43, 16), (51, 63), (58, 9), (64, 48),
    (71, 95), (78, 33), (85, 71), (92, 24),
]
SEQ_PTS = [
    (50, 50), (30, 40), (55, 65), (68, 58), (60, 72),
    (72, 63), (66, 54), (74, 68), (70, 60), (71, 62),
]

STATE_INFO = {
    "grid": ("grid", 25, 100,
             L("규칙 격자가 모든 조합을 덮습니다",
               "regular lattice covers every combination")),
    "random": ("random", 25, 100,
               L("흩뿌린 점이 축마다 더 다양한 값을 찍습니다",
                 "scatter hits more distinct per-axis values")),
    "sequential": ("sequential", 10, 40,
                   L("짧은 적응 경로가 fit을 더 적게 씁니다",
                     "short adaptive path spends fewer fits")),
}


def mx(v):
    return PX0 + v / 100.0 * PW


def my(v):
    return PY0 + v / 100.0 * PH


def marker(ax, v1, v2, face, edge, s=1.6, lw=2.0):
    x, y = mx(v1), my(v2)
    ax.add_patch(Rectangle((x - s, y - s), 2 * s, 2 * s, facecolor=face,
                           edgecolor=edge, linewidth=lw, zorder=5,
                           joinstyle="miter"))


def render(state):
    strat, cand, fits, sub = STATE_INFO[state]
    fig, ax = canvas()
    title(ax, L("같은 후보 예산, 다른 공간 커버와 비용",
                "same candidate budget, different coverage and cost"), y=93.0,
          size=17)
    note(ax, 36, 85.8, L("전략 = %s: %s", "strategy = %s: %s") % (strat, sub),
         color=MUTED, size=12.5, ha="center")

    # 2D 축 프레임
    ax.add_patch(Rectangle((PX0, PY0), PW, PH, facecolor="#ffffff",
                           edgecolor=INK, linewidth=2.2, zorder=2,
                           joinstyle="miter"))
    note(ax, PX0 + PW / 2, PY0 - 4.0,
         L("파라미터 x  (0..100)", "param x  (0..100)"), color=INK, size=12,
         ha="center")
    ax.text(PX0 - 3.5, PY0 + PH / 2, L("파라미터 y  (0..100)", "param y  (0..100)"),
            ha="center", va="center", fontsize=12, color=INK, rotation=90,
            fontfamily=SANS, fontweight="bold")

    if state == "grid":
        for gx in GRID_VALS:
            ax.plot([mx(gx), mx(gx)], [PY0, PY0 + PH], color=FAINT, lw=1.2,
                    zorder=2)
        for gy in GRID_VALS:
            ax.plot([PX0, PX0 + PW], [my(gy), my(gy)], color=FAINT, lw=1.2,
                    zorder=2)
        for gx in GRID_VALS:
            for gy in GRID_VALS:
                marker(ax, gx, gy, PRIMARY_FILL, PRIMARY)
    elif state == "random":
        for (v1, v2) in RANDOM_PTS:
            marker(ax, v1, v2, PRIMARY_FILL, PRIMARY)
    else:
        xs = [mx(p[0]) for p in SEQ_PTS]
        ys = [my(p[1]) for p in SEQ_PTS]
        ax.plot(xs, ys, color=MUTED, lw=1.8, linestyle=(0, (4, 3)), zorder=4)
        for i, (v1, v2) in enumerate(SEQ_PTS):
            last = i == len(SEQ_PTS) - 1
            marker(ax, v1, v2, ORANGE_FILL if last else PRIMARY_FILL,
                   ORANGE if last else PRIMARY, s=1.9 if last else 1.6,
                   lw=2.6 if last else 2.0)
        note(ax, mx(SEQ_PTS[-1][0]) + 4.5, my(SEQ_PTS[-1][1]) + 3.0,
             L("적응", "adapts"), color=ORANGE, size=11, ha="left")

    # fit-count 상자
    box(ax, 70.0, 60.0, 26.0, 18.0,
        L("fit 횟수\n%d x 4 x 1\n= %d", "fit count\n%d x 4 x 1\n= %d")
        % (cand, fits),
        face=ORANGE_FILL, edge=ORANGE, tcol=ORANGE, fs=15)
    note(ax, 83.0, 56.0, L("후보 x fold x seed", "candidates x folds x seeds"),
         color=MUTED, size=11, ha="center")

    # 표(하단 전체 폭)
    header = [L("전략", "strategy"), L("후보", "candidates"), "fold", "seed",
              L("총 fit", "total fits")]
    rows = [
        ["grid", "25", "4", "1", "100"],
        ["random", "25", "4", "1", "100"],
        ["sequential", "10", "4", "1", "40"],
    ]
    active = {"grid": 0, "random": 1, "sequential": 2}[state]
    style = {}
    for c in range(5):
        style[(active, c)] = (PRIMARY_FILL, PRIMARY, PRIMARY, "bold")
    style[(2, 4)] = (ORANGE_FILL, ORANGE, ORANGE, "bold")
    table(ax, 20.0, 25.0, header, rows, col_w=[22, 14, 10, 10, 12], row_h=4.3,
          fs=11, cell_style=style)

    note(ax, 50, 3.6,
         L("후보 예산이 같아도 공간 커버와 비용은 달라질 수 있습니다",
           "same candidate budget can differ in coverage and cost"),
         color=INK, size=13, ha="center")
    save(fig, OUT, state)


for name in ("grid", "random", "sequential"):
    render(name)

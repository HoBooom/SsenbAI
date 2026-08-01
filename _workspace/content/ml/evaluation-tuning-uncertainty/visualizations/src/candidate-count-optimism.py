#!/usr/bin/env python3
"""candidate-count-optimism (V11-22) — 후보 수와 최고점의 낙관성.

난점: 같은 true 성능을 가진 후보라도 많이 시도하면 우연히 validation에 잘 맞는
      후보가 나와 선택된 최고점이 올라간다(선택 편향).
표현: 점수 축(0.80..0.95)에 true score 0.850(MUTED) 선과 후보 점 구름을 두고,
      선택된 최고점만 ORANGE로 강조. 독립 평가 평균은 0.851로 고정.
출처: scikit-learn nested vs non-nested CV example. 값은 결정론적으로 하드코딩.

실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python candidate-count-optimism.py
"""
from pathlib import Path

from matplotlib.patches import Rectangle

from tableframe import (FAINT, INK, L, MONO, MUTED, ORANGE, ORANGE_FILL,
                        PRIMARY, PRIMARY_FILL, canvas, note, save, table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "candidate-count-optimism"

# 점수 축: score 0.80..0.95 -> x 12..92
S_LO, S_HI = 0.80, 0.95
X_LO, X_HI = 12.0, 92.0
AXIS_Y = 46.0
TRUE_SCORE = 0.850
INDEP_MEAN = 0.851

# 상태별 후보 점수(오름차순, 마지막이 선택된 최고점)
STATES = {
    "n-5": {
        "n": "5",
        "scores": [0.833, 0.847, 0.858, 0.869, 0.882],
        "sel": 0.882,
        "cloud": None,
    },
    "n-50": {
        "n": "50",
        "scores": [0.812, 0.828, 0.836, 0.845, 0.851, 0.858,
                   0.866, 0.874, 0.883, 0.895, 0.904, 0.915],
        "sel": 0.915,
        "cloud": L("후보 50개 (12개 표시)", "50 candidates (12 shown)"),
    },
    "n-500": {
        "n": "500",
        "scores": [0.803, 0.812, 0.820, 0.827, 0.834, 0.840, 0.846, 0.851,
                   0.856, 0.862, 0.868, 0.875, 0.882, 0.889, 0.897, 0.905,
                   0.913, 0.922, 0.930, 0.938],
        "sel": 0.938,
        "cloud": L("후보 500개 (20개만 추려 표시)",
                   "500 candidates (thinned to 20 shown)"),
    },
}

# 결정론적 세로 분산 패턴
Y_JITTER = [8, -6, 3, -9, 5, -3, 9, -7, 2, -5, 7, -8, 4, -2, 6, -4, 1, -10, 10, 0]


def sx(score):
    return X_LO + (score - S_LO) / (S_HI - S_LO) * (X_HI - X_LO)


def render(state):
    d = STATES[state]
    fig, ax = canvas()
    title(ax, L("후보 수가 늘면 선택된 최고점이 올라갑니다 — 참 평균은 고정입니다",
                "selected max rises with candidate count; true mean is fixed"),
          y=93.0, size=17)
    note(ax, 50, 85.8,
         L("고정: 참 score = 0.850, 노이즈 고정, seed 목록 고정",
           "fixed: true score = 0.850, noise fixed, seed list fixed"),
         color=MUTED, size=13, ha="center")

    # 축선
    ax.plot([X_LO, X_HI], [AXIS_Y, AXIS_Y], color=INK, lw=2.4, zorder=2)
    for tick in (0.80, 0.85, 0.90, 0.95):
        tx = sx(tick)
        ax.plot([tx, tx], [AXIS_Y, AXIS_Y - 1.6], color=INK, lw=1.8, zorder=2)
        note(ax, tx, AXIS_Y - 4.2, f"{tick:.2f}", color=INK, size=12,
             ha="center", family=MONO)
    note(ax, 50, AXIS_Y - 8.4, L("val score", "validation score"), color=MUTED,
         size=13, ha="center")

    # true score 세로선(MUTED)
    tx = sx(TRUE_SCORE)
    ax.plot([tx, tx], [AXIS_Y + 1.0, 74.0], color=MUTED, lw=2.2,
            linestyle=(0, (5, 4)), zorder=3)
    note(ax, tx, 76.4, L("참 score 0.850", "true score 0.850"), color=MUTED,
         size=12.5, ha="center")

    # 후보 점
    scores = d["scores"]
    sel = d["sel"]
    for i, s in enumerate(scores):
        px = sx(s)
        py = AXIS_Y + 6.0 + Y_JITTER[i % len(Y_JITTER)]
        if abs(s - sel) < 1e-9:
            continue
        ax.add_patch(Rectangle((px - 0.9, py - 0.9), 1.8, 1.8, facecolor=PRIMARY_FILL,
                               edgecolor=PRIMARY, linewidth=1.6, zorder=4,
                               joinstyle="miter"))

    # 선택된 최고점(ORANGE)
    selx = sx(sel)
    sely = AXIS_Y + 6.0 + Y_JITTER[(len(scores) - 1) % len(Y_JITTER)]
    ax.plot([selx, selx], [AXIS_Y + 1.0, sely], color=ORANGE, lw=2.0,
            linestyle=(0, (2, 2)), zorder=4)
    ax.add_patch(Rectangle((selx - 1.7, sely - 1.7), 3.4, 3.4, facecolor=ORANGE_FILL,
                           edgecolor=ORANGE, linewidth=2.6, zorder=6,
                           joinstyle="miter"))
    note(ax, selx, sely + 4.6,
         L("선택된 최고점 %.3f", "selected max %.3f") % sel, color=ORANGE,
         size=13, ha="center")

    if d["cloud"]:
        note(ax, 50, 67.0, d["cloud"], color=MUTED, size=12, ha="center",
             weight="normal")

    # 표
    header = [L("후보 수 n", "n candidates"),
              L("선택된 최고 val", "selected max val"),
              L("독립 평가 평균", "independent-eval mean")]
    rows = [
        ["5", "0.882", "0.851"],
        ["50", "0.915", "0.851"],
        ["500", "0.938", "0.851"],
    ]
    active = {"n-5": 0, "n-50": 1, "n-500": 2}[state]
    style = {}
    for c in range(3):
        style[(active, c)] = (ORANGE_FILL, ORANGE, ORANGE, "bold")
    style[(active, 2)] = (FAINT, INK, INK, "bold")
    table(ax, 20.0, 33.0, header, rows, col_w=[18, 20, 26], row_h=5.4, fs=12.5,
          cell_style=style)

    note(ax, 50, 4.0,
         L("후보가 많아질수록 선택된 최고점만 올라갑니다 — 참 평균은 그대로(낙관 편향)",
           "more candidates -> higher selected peak, same true mean (optimism)"),
         color=INK, size=13, ha="center")
    save(fig, OUT, state)


for name in ("n-5", "n-50", "n-500"):
    render(name)

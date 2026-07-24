#!/usr/bin/env python3
"""claim-evidence-states — EDA 초안의 문장 하나를 데이터와 대조하는 세 장면 (§6).

상태: supported(근거 있음) → thin(표본 부족) → overreach(인과 과장).
숫자는 본문 code 블록 출력 그대로.
"""
from pathlib import Path

from matplotlib.patches import Rectangle

from textframe import (INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL,
                       MUTED, MONO, SANS, canvas, save)

OUT = Path(__file__).resolve().parent.parent / "frames" / "claim-evidence-states"

STATES = {
    "supported": {
        "claim": '"Refund rate rises steeply with order amount."',
        "evidence": [
            "amount 0-30    refund 0.129   n = 101",
            "amount 30-60   refund 0.467   n = 75",
            "amount 60-200  refund 0.708   n = 24",
        ],
        "verdict": "SUPPORTED",
        "why": "large gap, every band has enough rows, direction is consistent",
        "color": PRIMARY,
        "fill": PRIMARY_FILL,
    },
    "thin": {
        "claim": '"Busan customers refund far more often than Seoul."',
        "evidence": [
            "region busan   refund 0.357   n = 70",
            "region seoul   refund 0.308   n = 91",
            "region other   refund 0.324   n = 34",
            "region missing                n = 5   (dropped by groupby)",
        ],
        "verdict": "NOT SUPPORTED",
        "why": "gap is 4.9 points on 70 vs 91 rows, and 5 rows have no region at all",
        "color": ORANGE,
        "fill": ORANGE_FILL,
    },
    "overreach": {
        "claim": '"Older customers refund more, so cut promotions for age 40+."',
        "evidence": [
            "age 20-29      refund 0.231   n = 39",
            "age 30+        refund 0.347   n = 147",
            "corr(age, amount) = 0.39",
            "amount 60-200  refund 0.708   n = 24",
        ],
        "verdict": "ASSOCIATION, NOT CAUSE",
        "why": "older customers order larger amounts, and amount is what moves refunds",
        "color": ORANGE,
        "fill": ORANGE_FILL,
    },
}


def draw(state):
    cfg = STATES[state]
    fig, ax = canvas()
    ax.text(50, 93, "One sentence of the draft, checked against the data",
            ha="center", va="center", fontsize=19, color=INK, fontfamily=SANS,
            fontweight="bold")

    ax.text(7, 84, "CLAIM", ha="left", va="center", fontsize=13.5, color=MUTED,
            fontfamily=SANS, fontweight="bold")
    ax.add_patch(Rectangle((7, 71.5), 86, 9.0, facecolor="#f5f6f8", edgecolor=MUTED,
                           linewidth=2.0, zorder=1, joinstyle="miter"))
    ax.text(10, 76.0, cfg["claim"], ha="left", va="center", fontsize=16, color=INK,
            fontfamily=SANS, zorder=4)

    ax.text(7, 64, "EVIDENCE IN THE DATA", ha="left", va="center", fontsize=13.5,
            color=MUTED, fontfamily=SANS, fontweight="bold")
    for i, line in enumerate(cfg["evidence"]):
        ax.text(10, 57.0 - i * 6.2, line, ha="left", va="center", fontsize=15,
                color=INK, fontfamily=MONO, zorder=4)

    ax.add_patch(Rectangle((7, 12.0), 86, 17.0, facecolor=cfg["fill"],
                           edgecolor=cfg["color"], linewidth=3.0, zorder=2,
                           joinstyle="miter"))
    ax.text(10, 24.0, cfg["verdict"], ha="left", va="center", fontsize=17,
            color=cfg["color"], fontfamily=SANS, fontweight="bold", zorder=5)
    ax.text(10, 17.5, cfg["why"], ha="left", va="center", fontsize=13.5, color=INK,
            fontfamily=SANS, zorder=5)
    save(fig, OUT, state)


for s in STATES:
    draw(s)

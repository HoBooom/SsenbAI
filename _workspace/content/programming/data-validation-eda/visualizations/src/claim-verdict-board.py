#!/usr/bin/env python3
"""claim-verdict-board — AI 초안 네 문장의 판정 보드 (9.6).

상태: association → confounded → unconfirmed → needs-impact-test.
가운데 근거 카드는 노트북 `nb-s6-evidence`·`nb-s6-year-mix` 출력 숫자 그대로다.
"""
from pathlib import Path

from matplotlib.patches import Rectangle, FancyArrowPatch

from textframe import (INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL,
                       MUTED, FAINT, MONO, SANS, canvas, save)

OUT = Path(__file__).resolve().parent.parent / "frames" / "claim-verdict-board"

CLAIMS = [
    "1  longer flippers -> heavier",
    "2  Biscoe environment adds mass",
    "3  2008 conditions improved",
    "4  dropping 3.2% is harmless",
]

STATES = {
    "association": {
        "row": 0,
        "evidence": ["overall r = 0.871", "within species", "0.468 / 0.642 / 0.703"],
        "verdict": "ASSOCIATION",
        "note": "the relation is real, the direction and the cause are not shown",
        "color": PRIMARY, "fill": PRIMARY_FILL,
    },
    "confounded": {
        "row": 1,
        "evidence": ["island mass mean", "Biscoe   4716.0", "Adelie only 3688.4 .. 3709.7"],
        "verdict": "CONFOUNDED",
        "note": "Gentoo lives only on Biscoe, so island and species move together",
        "color": ORANGE, "fill": ORANGE_FILL,
    },
    "unconfirmed": {
        "row": 2,
        "evidence": ["mass by year", "4124.5 / 4266.7 / 4210.3", "Gentoo rows 34 -> 46"],
        "verdict": "UNCONFIRMED",
        "note": "the mean rose, but the species mix changed in the same step",
        "color": ORANGE, "fill": ORANGE_FILL,
    },
    "needs-impact-test": {
        "row": 3,
        "evidence": ["sex missing by year", "2007: 7  2008: 1  2009: 3", "train year loses the most"],
        "verdict": "NEEDS IMPACT TEST",
        "note": "a low overall rate does not measure the effect of dropping rows",
        "color": ORANGE, "fill": ORANGE_FILL,
    },
}

CX, CW = 4.0, 34.0
EX, EW = 41.0, 26.0
VX, VW = 70.0, 26.0
Y0, RH, DY = 67.0, 11.0, 13.5


def draw(state):
    cfg = STATES[state]
    fig, ax = canvas()
    ax.text(50, 92, "Draft sentences against the evidence", ha="center", va="center",
            fontsize=20, color=INK, fontfamily=SANS, fontweight="bold")

    for x, head in ((CX, "AI DRAFT"), (EX, "EVIDENCE"), (VX, "VERDICT")):
        ax.text(x, 83.5, head, ha="left", va="center", fontsize=13, color=MUTED,
                fontfamily=SANS, fontweight="bold", zorder=4)

    for i, claim in enumerate(CLAIMS):
        y = Y0 - i * DY
        on = i == cfg["row"]
        ax.add_patch(Rectangle((CX, y), CW, RH,
                               facecolor=cfg["fill"] if on else "#ffffff",
                               edgecolor=cfg["color"] if on else FAINT,
                               linewidth=2.8 if on else 2.0, zorder=2, joinstyle="miter"))
        ax.text(CX + 1.6, y + RH / 2, claim, ha="left", va="center", fontsize=12.5,
                color=INK if on else FAINT, fontfamily=MONO,
                fontweight="bold" if on else "normal", zorder=3)

    ry = Y0 - cfg["row"] * DY + RH / 2

    # 근거 카드
    ax.add_patch(Rectangle((EX, ry - 13.0), EW, 26.0, facecolor="#ffffff",
                           edgecolor=INK, linewidth=2.8, zorder=3, joinstyle="miter"))
    for k, ln in enumerate(cfg["evidence"]):
        ax.text(EX + EW / 2, ry + 7.0 - k * 6.5, ln, ha="center", va="center",
                fontsize=12.5, color=INK if k else MUTED, fontfamily=MONO,
                fontweight="bold" if k else "normal", zorder=4)

    # 판정 카드
    ax.add_patch(Rectangle((VX, ry - 8.0), VW, 16.0, facecolor=cfg["fill"],
                           edgecolor=cfg["color"], linewidth=2.8, zorder=3,
                           joinstyle="miter"))
    ax.text(VX + VW / 2, ry, cfg["verdict"], ha="center", va="center", fontsize=14,
            color=cfg["color"], fontfamily=SANS, fontweight="bold", zorder=4)

    ax.add_patch(FancyArrowPatch((CX + CW + 0.5, ry), (EX - 1.0, ry), arrowstyle="-|>",
                                 mutation_scale=20, linewidth=2.6, color=cfg["color"],
                                 zorder=4))
    ax.add_patch(FancyArrowPatch((EX + EW + 0.5, ry), (VX - 1.0, ry), arrowstyle="-|>",
                                 mutation_scale=20, linewidth=2.6, color=cfg["color"],
                                 zorder=4))

    ax.add_patch(Rectangle((CX, 9.0), 92.0, 9.5, facecolor="#ffffff", edgecolor=INK,
                           linewidth=2.6, zorder=3, joinstyle="miter"))
    ax.text(CX + 2.5, 13.7, cfg["note"], ha="left", va="center", fontsize=13.5,
            color=INK, fontfamily=MONO, zorder=4)

    save(fig, OUT, state)


if __name__ == "__main__":
    for s in STATES:
        draw(s)

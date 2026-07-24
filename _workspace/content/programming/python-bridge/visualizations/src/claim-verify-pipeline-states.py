#!/usr/bin/env python3
"""claim-verify-pipeline-states — AI 설명을 판정 가능한 주장으로 쪼개 증거와 대조한다.

절: ai-link-explain-and-verify
상태: claims(다섯 주장) / verify(증거 대조) / verdict(판정)
"""
from pathlib import Path

from matplotlib.patches import FancyArrowPatch

from textframe import (FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                       PRIMARY_FILL, SANS, band, canvas, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "claim-verify-pipeline-states"

# (주장, 증거, 판정)  판정은 노트북 실측 결과와 일치한다.
CLAIMS = [
    ('"false" rows dropped', 'ids: [.., O-1002, .., O-1004]', False),
    ("test order dropped", "O-1005 not in ids", True),
    ("total = 28500", "total: 0", False),
    ("input never changed", 'original keys: [.., "amount"]', False),
    ("empty input -> total 0", "UnboundLocalError", False),
]
ROW_Y = [74.0 - i * 10.5 for i in range(5)]
CX, CW_, CH = 22.0, 30.0, 8.5
EX, EW = 57.0, 29.0


def cell(ax, x, y, w, h, text, edge, face, tcol, size=13.5, mono=True):
    band(ax, x, y, w, h, face, edge, 2.4)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=size,
            color=tcol, fontfamily=MONO if mono else SANS, fontweight="bold", zorder=4)


def arrow(ax, x0, y0, x1, y1, color, lw=2.6):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>",
                                 mutation_scale=15, linewidth=lw, color=color, zorder=5))


def frame(state):
    fig, ax = canvas()
    show_ev = state in ("verify", "verdict")
    show_vd = state == "verdict"

    if state == "claims":
        title(ax, "one vague explanation  ->  five checkable claims")
    elif state == "verify":
        title(ax, "each claim meets the evidence that can judge it")
    else:
        title(ax, "four of five claims did not survive the run")

    # 좌측: 코드 + 고정 입력
    cell(ax, 1.0, 30.0, 18.0, 38.0, "", INK, "#ffffff", INK)
    ax.text(10.0, 60.0, "summarize_paid()", ha="center", va="center", fontsize=13,
            color=INK, fontfamily=MONO, fontweight="bold", zorder=5)
    ax.text(10.0, 54.0, "+", ha="center", va="center", fontsize=18,
            color=MUTED, fontfamily=SANS, fontweight="bold", zorder=5)
    ax.text(10.0, 48.0, "5 fixed rows", ha="center", va="center", fontsize=13,
            color=INK, fontfamily=MONO, fontweight="bold", zorder=5)
    ax.text(10.0, 35.0, "the AI explanation", ha="center", va="center", fontsize=12,
            color=MUTED, fontfamily=SANS, fontweight="bold", zorder=5)

    if show_ev:
        ax.text(EX + EW / 2, 79.0, "evidence from the run", ha="center", va="center",
                fontsize=13, color=MUTED, fontfamily=SANS, fontweight="bold", zorder=5)
    ax.text(CX + CW_ / 2, 79.0, "claims", ha="center", va="center", fontsize=13,
            color=MUTED, fontfamily=SANS, fontweight="bold", zorder=5)

    for i, (claim, evid, ok) in enumerate(CLAIMS):
        y = ROW_Y[i] - CH
        if show_vd:
            col = PRIMARY if ok else ORANGE
            fill = PRIMARY_FILL if ok else ORANGE_FILL
        else:
            col, fill = INK, "#ffffff"
        cell(ax, CX, y, CW_, CH, claim, col, fill, col)
        arrow(ax, 19.4, 49.0, CX - 0.6, y + CH / 2, MUTED if not show_vd else col, lw=2.0)
        if show_ev:
            ecol = (PRIMARY if ok else ORANGE) if show_vd else INK
            efill = (PRIMARY_FILL if ok else ORANGE_FILL) if show_vd else "#ffffff"
            cell(ax, EX, y, EW, CH, evid, ecol, efill, ecol, size=12.5)
            arrow(ax, CX + CW_ + 0.6, y + CH / 2, EX - 0.6, y + CH / 2, ecol, lw=2.2)
        if show_vd:
            ax.text(EX + EW + 2.0, y + CH / 2, "PASS" if ok else "FAIL",
                    ha="left", va="center", fontsize=13, color=col,
                    fontfamily=SANS, fontweight="bold", zorder=5)

    if state == "claims":
        note(ax, 50, 13, 'each card names a number or a fact you can print',
             color=INK, size=16, ha="center")
    elif state == "verify":
        note(ax, 50, 13, "stdout, the original snapshot and assert do the judging",
             color=INK, size=16, ha="center")
    else:
        note(ax, 50, 13, "only the test-order claim matched the real run",
             color=INK, size=16, ha="center")
    save(fig, OUT, state)


for s in ("claims", "verify", "verdict"):
    frame(s)

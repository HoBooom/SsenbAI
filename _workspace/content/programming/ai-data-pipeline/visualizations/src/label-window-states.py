#!/usr/bin/env python3
"""label-window-states — as-of 시점을 가운데 둔 피처 창 / 라벨 창 3상태 (섹션 problem-to-data-task).

난점: "기준 시점을 정한다"는 문장이 학습자에게는 추상적이라, 어떤 데이터가 입력이고
      어떤 데이터가 정답인지 경계가 잡히지 않는다.
표현: 시간축 다이어그램(programming-data-track §6 — 흐름·구조 유형).

상태: cutoff(기준선만) / features(과거 = 입력) / label(미래 = 정답, 입력 금지).

실행: tools/viz/.venv/bin/python label-window-states.py
"""
from pathlib import Path

from matplotlib.patches import FancyArrowPatch, Rectangle

from textframe import (FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                       PRIMARY_FILL, canvas, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "label-window-states"

AXIS_Y = 44.0
X0, X1 = 8.0, 92.0
CUT = 58.0
FEAT_X0 = 22.0
LABEL_X1 = 86.0
BAND_Y, BAND_H = 50.0, 14.0


def band(ax, x0, x1, face, edge, label, sub, tcol):
    ax.add_patch(Rectangle((x0, BAND_Y), x1 - x0, BAND_H, facecolor=face,
                           edgecolor=edge, linewidth=2.8, zorder=2,
                           joinstyle="miter"))
    ax.text((x0 + x1) / 2, BAND_Y + BAND_H * 0.62, label, ha="center", va="center",
            fontsize=17, color=tcol, fontfamily="DejaVu Sans", fontweight="bold",
            zorder=3)
    ax.text((x0 + x1) / 2, BAND_Y + BAND_H * 0.24, sub, ha="center", va="center",
            fontsize=13, color=tcol, fontfamily="DejaVu Sans", zorder=3)


def draw(state):
    fig, ax = canvas()

    if state == "cutoff":
        title(ax, "One row = one user, frozen at one as-of date")
    elif state == "features":
        title(ax, "Before the line: what the model may look at")
    else:
        title(ax, "After the line: the answer  —  never an input")

    # time axis
    ax.add_patch(FancyArrowPatch((X0, AXIS_Y), (X1, AXIS_Y), arrowstyle="-|>",
                                 mutation_scale=18, linewidth=2.6, color=INK,
                                 zorder=2, shrinkA=0, shrinkB=0))
    for x, lab in ((FEAT_X0, "2025-12-01"), (CUT, "2026-03-01"),
                   (LABEL_X1, "2026-03-31")):
        ax.plot([x, x], [AXIS_Y - 1.6, AXIS_Y + 1.6], color=INK, linewidth=2.2,
                zorder=3)
        ax.text(x, AXIS_Y - 5.0, lab, ha="center", va="center", fontsize=13,
                color=MUTED, fontfamily="DejaVu Sans Mono", zorder=3)
    note(ax, X1, AXIS_Y + 4.0, "time", color=MUTED, size=14, ha="right")

    # as-of cut line
    cut_col = INK if state == "cutoff" else MUTED
    ax.plot([CUT, CUT], [AXIS_Y - 9.0, 74.0], color=cut_col, linewidth=3.0,
            linestyle=(0, (5, 3)), zorder=4)
    note(ax, CUT, 78.0, "AS-OF  2026-03-01", color=INK, size=17, ha="center")

    if state == "cutoff":
        note(ax, CUT, AXIS_Y - 12.5, "everything is decided relative to this line",
             color=MUTED, size=15, ha="center", weight="normal")
        note(ax, 50, 20.0, "user_id = 42     as_of = 2026-03-01", color=INK,
             size=16, ha="center")
        note(ax, 50, 14.0, "that pair is the identity of one training row",
             color=MUTED, size=14, ha="center", weight="normal")

    if state == "features":
        band(ax, FEAT_X0, CUT, PRIMARY_FILL, PRIMARY, "FEATURE WINDOW",
             "last 90 days of orders, logins, tickets", PRIMARY)
        note(ax, (FEAT_X0 + CUT) / 2, 20.0, "allowed as model input", color=PRIMARY,
             size=16, ha="center")
        note(ax, (FEAT_X0 + CUT) / 2, 14.0,
             "known on the as-of date, in production too", color=MUTED, size=14,
             ha="center", weight="normal")

    if state == "label":
        band(ax, FEAT_X0, CUT, "#ffffff", FAINT, "FEATURE WINDOW", "(input)", MUTED)
        band(ax, CUT, LABEL_X1, ORANGE_FILL, ORANGE, "LABEL WINDOW",
             "churn within the next 30 days ?", ORANGE)
        note(ax, (CUT + LABEL_X1) / 2, 20.0, "this is the answer", color=ORANGE,
             size=16, ha="center")
        note(ax, 50, 14.0,
             "any column built from this side is leakage, not a feature",
             color=INK, size=14, ha="center", weight="normal")

    ax.add_patch(Rectangle((2.0, 4.0), 96.0, 82.0, facecolor="none",
                           edgecolor=FAINT, linewidth=2.0, zorder=0))
    save(fig, OUT, state)


for s in ("cutoff", "features", "label"):
    draw(s)

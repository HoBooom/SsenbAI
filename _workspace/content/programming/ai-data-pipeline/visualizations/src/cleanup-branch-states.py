#!/usr/bin/env python3
"""cleanup-branch-states — 공통 정제와 두 갈래 분기 3상태 (섹션 staging-the-cleanup).

난점: "정제해서 6행이 남았다"는 결과만 보면 어느 판단에서 무엇이 빠졌는지 알 수 없고,
피처 4행·라벨 2행이 '삭제 결과'로 오해된다.
표현: 박스-화살표 파이프라인 다이어그램(programming-data-track §6 — 파이프라인·흐름).

상태: typed(8->8, 타입은 행을 안 바꾼다) / known(8->6, 보류 키 노출) / branch(6->4+2 역할 분기).

실행: tools/viz/.venv/bin/python cleanup-branch-states.py
"""
from pathlib import Path

from matplotlib.patches import FancyArrowPatch, Rectangle

from textframe import (FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                       PRIMARY_FILL, canvas, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "cleanup-branch-states"

BW, BH = 19.0, 13.0
MAIN_Y = 55.0
RAW_X, TYPED_X, KNOWN_X = 6.0, 30.0, 54.0
HIST_X, HIST_Y = 79.0, 66.0
LAB_X, LAB_Y = 79.0, 38.0
HOLD_X, HOLD_Y = 47.0, 26.0


def box(ax, x, y, top, bottom, edge, face, tcol, w=BW, h=BH, fs=15):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=2.8, zorder=3, joinstyle="miter"))
    ax.text(x + w / 2, y + h * 0.63, top, ha="center", va="center", fontsize=fs,
            color=tcol, fontweight="bold", zorder=4)
    ax.text(x + w / 2, y + h * 0.27, bottom, ha="center", va="center",
            fontsize=fs - 1.5, color=tcol, fontfamily=MONO, fontweight="bold",
            zorder=4)


def arrow(ax, p0, p1, color=INK, lw=2.6, label=None, lpos=None, lcol=None):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=18,
                                 linewidth=lw, color=color, zorder=3,
                                 shrinkA=0, shrinkB=0))
    if label:
        mx, my = lpos if lpos else ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
        ax.text(mx, my, label, ha="center", va="center", fontsize=13,
                color=lcol or color, fontfamily=MONO, fontweight="bold",
                zorder=5)


def draw(state):
    fig, ax = canvas()
    on_known = state in ("known", "branch")
    on_branch = state == "branch"

    if state == "typed":
        title(ax, "Typing changes representation, not the number of rows")
    elif state == "known":
        title(ax, "Only the customer step drops rows - and it names them")
    else:
        title(ax, "The remaining six rows split by purpose, not by deletion")

    box(ax, RAW_X, MAIN_Y, "raw", "8 lines", MUTED, "#ffffff", MUTED)
    box(ax, TYPED_X, MAIN_Y, "typed", "8 lines", INK, "#ffffff", INK)
    arrow(ax, (RAW_X + BW, MAIN_Y + BH / 2), (TYPED_X, MAIN_Y + BH / 2),
          label="8 -> 8", lpos=((RAW_X + BW + TYPED_X) / 2, MAIN_Y + BH + 4.0))

    k_edge = INK if on_known else FAINT
    box(ax, KNOWN_X, MAIN_Y, "known customer", "6 lines", k_edge, "#ffffff",
        k_edge, fs=13.5)
    arrow(ax, (TYPED_X + BW, MAIN_Y + BH / 2), (KNOWN_X, MAIN_Y + BH / 2),
          color=k_edge,
          label="8 -> 6",
          lpos=((TYPED_X + BW + KNOWN_X) / 2, MAIN_Y + BH + 4.0))

    h_edge = MUTED if on_known else FAINT
    box(ax, HOLD_X, HOLD_Y, "held out", "line_id 7, 8", h_edge, "#ffffff",
        h_edge, w=22.0, h=11.0, fs=13.5)
    arrow(ax, (TYPED_X + BW + 5.0, MAIN_Y - 1.0), (HOLD_X + 11.0, HOLD_Y + 11.0),
          color=h_edge, lw=2.2)

    b_hist = PRIMARY if on_branch else FAINT
    b_lab = ORANGE if on_branch else FAINT
    box(ax, HIST_X, HIST_Y, "history", "4 lines", b_hist,
        PRIMARY_FILL if on_branch else "#ffffff", b_hist, w=17.0, h=12.0)
    box(ax, LAB_X, LAB_Y, "label events", "2 lines", b_lab,
        ORANGE_FILL if on_branch else "#ffffff", b_lab, w=17.0, h=12.0,
        fs=13.5)
    arrow(ax, (KNOWN_X + BW, MAIN_Y + BH / 2 + 2.0), (HIST_X, HIST_Y + 6.0),
          color=b_hist)
    arrow(ax, (KNOWN_X + BW, MAIN_Y + BH / 2 - 2.0), (LAB_X, LAB_Y + 6.0),
          color=b_lab)

    if on_branch:
        gx, gy = 76.0, 79.5
        ax.add_patch(Rectangle((gx, gy), 21.0, 7.5, facecolor="#ffffff",
                               edgecolor=PRIMARY, linewidth=2.6, zorder=4,
                               joinstyle="miter"))
        ax.text(gx + 10.5, gy + 3.75, "Price > 0  gate", ha="center",
                va="center", fontsize=13, color=PRIMARY, fontfamily=MONO,
                fontweight="bold", zorder=5)
        arrow(ax, (gx + 10.5, gy), (gx + 10.5, HIST_Y + 12.0), color=PRIMARY,
              lw=2.2)
        note(ax, 50, 15.0, "6 -> 4 + 2   is a split of purpose, not a deletion",
             color=INK, size=15.5, ha="center")
        note(ax, 50, 9.0,
             "the price gate sits on the feature branch only - the label keeps its C rule",
             color=MUTED, size=13, ha="center", weight="normal")
    elif state == "known":
        note(ax, 50, 15.0, "8 - 6 = 2 rows left, and the ledger says which keys",
             color=INK, size=15.5, ha="center")
        note(ax, 50, 9.0,
             "held out is not deleted - it waits for a customer-linking rule",
             color=MUTED, size=13, ha="center", weight="normal")
    else:
        note(ax, 50, 15.0, "dates, ids and is_cancel change - the row count does not",
             color=INK, size=15.5, ha="center")
        note(ax, 50, 9.0,
             "if this step loses a row, the bug is in typing, not in filtering",
             color=MUTED, size=13, ha="center", weight="normal")

    ax.add_patch(Rectangle((2.0, 3.0), 96.0, 89.0, facecolor="none",
                           edgecolor=FAINT, linewidth=2.0, zorder=0))
    save(fig, OUT, state)


for s in ("typed", "known", "branch"):
    draw(s)

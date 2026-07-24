#!/usr/bin/env python3
"""pipeline-stages-states — 한 덩어리 정제 vs 단계로 쪼갠 파이프라인 3상태 (섹션 staging-the-cleanup).

난점: "정제를 단계로 나눈다"가 글로만 읽히면 무엇이 좋아지는지 감이 오지 않는다.
표현: 박스-화살표 다이어그램(programming-data-track §6 — 파이프라인·구조 유형).

상태: monolith(한 함수) / staged(4단계 + 단계 산출물) / checkpoints(단계별 행 수 기록).

실행: tools/viz/.venv/bin/python pipeline-stages-states.py
"""
from pathlib import Path

from matplotlib.patches import FancyArrowPatch, Rectangle

from textframe import (FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                       PRIMARY_FILL, canvas, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "pipeline-stages-states"

ROW_Y, BOX_H = 48.0, 14.0
BOX_W = 18.0
XS = [7.0, 30.0, 53.0, 76.0]
STAGES = ["COLLECT", "CLEAN", "VALIDATE", "FEATURES"]
ARTIFACTS = ["raw.parquet", "clean.parquet", "report.json", "features.parquet"]
ROWS = ["10 rows", "7 rows", "7 rows  PASS", "5 rows"]


def box(ax, x, y, w, h, label, edge=INK, face="#ffffff", tcol=INK, fs=16, lw=2.8):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=lw, zorder=2, joinstyle="miter"))
    ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", fontsize=fs,
            color=tcol, fontfamily="DejaVu Sans", fontweight="bold", zorder=3)


def arrow(ax, p0, p1, color=INK, lw=2.6):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=18,
                                 linewidth=lw, color=color, zorder=2,
                                 shrinkA=0, shrinkB=0))


def draw(state):
    fig, ax = canvas()

    if state == "monolith":
        title(ax, "One big step  —  nothing to inspect in between")
        box(ax, 4.0, ROW_Y, 12.0, BOX_H, "SOURCE", edge=MUTED, tcol=MUTED)
        box(ax, 28.0, ROW_Y - 4.0, 44.0, BOX_H + 8.0, "clean_data(df)",
            edge=ORANGE, face=ORANGE_FILL, tcol=ORANGE, fs=20)
        box(ax, 84.0, ROW_Y, 12.0, BOX_H, "MODEL", edge=MUTED, tcol=MUTED)
        arrow(ax, (16.0, ROW_Y + BOX_H / 2), (28.0, ROW_Y + BOX_H / 2))
        arrow(ax, (72.0, ROW_Y + BOX_H / 2), (84.0, ROW_Y + BOX_H / 2))
        note(ax, 50, 34.0, "120 lines, one call, one output", color=MUTED,
             size=15, ha="center", weight="normal")
        note(ax, 50, 24.0, "rows dropped from 10 to 5  -  where ?", color=ORANGE,
             size=18, ha="center")
        note(ax, 50, 17.0, "the only way to find out is to read all 120 lines",
             color=MUTED, size=14, ha="center", weight="normal")
    else:
        if state == "staged":
            title(ax, "Four steps, each with an output you can open")
        else:
            title(ax, "Every step writes down what it did")
        for i, (x, label) in enumerate(zip(XS, STAGES)):
            box(ax, x, ROW_Y, BOX_W, BOX_H, label, edge=PRIMARY,
                face=PRIMARY_FILL, tcol=PRIMARY)
            ax.text(x + BOX_W / 2, ROW_Y - 6.0, ARTIFACTS[i], ha="center",
                    va="center", fontsize=13, color=MUTED,
                    fontfamily="DejaVu Sans Mono", zorder=3)
            if state == "checkpoints":
                col = ORANGE if i == 1 else INK
                ax.add_patch(Rectangle((x + 1.5, 22.0), BOX_W - 3.0, 8.0,
                                       facecolor="#ffffff", edgecolor=col,
                                       linewidth=2.4, zorder=2,
                                       joinstyle="miter"))
                ax.text(x + BOX_W / 2, 26.0, ROWS[i], ha="center", va="center",
                        fontsize=13.5, color=col, fontfamily="DejaVu Sans Mono",
                        fontweight="bold", zorder=3)
        for i in range(3):
            arrow(ax, (XS[i] + BOX_W, ROW_Y + BOX_H / 2),
                  (XS[i + 1], ROW_Y + BOX_H / 2))
        if state == "staged":
            note(ax, 50, 30.0, "each arrow crosses a file you can read",
                 color=INK, size=16, ha="center")
            note(ax, 50, 23.0,
                 "rerun one step without rerunning the whole thing",
                 color=MUTED, size=14, ha="center", weight="normal")
        else:
            note(ax, 50, 15.0, "10 - 7 = 3 rows disappeared inside CLEAN",
                 color=ORANGE, size=17, ha="center")
            note(ax, 50, 9.5, "the ledger points at one step, not at 120 lines",
                 color=MUTED, size=14, ha="center", weight="normal")

    ax.add_patch(Rectangle((2.0, 4.0), 96.0, 78.0, facecolor="none",
                           edgecolor=FAINT, linewidth=2.0, zorder=0))
    save(fig, OUT, state)


for s in ("monolith", "staged", "checkpoints"):
    draw(s)

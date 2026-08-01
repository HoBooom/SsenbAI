#!/usr/bin/env python3
"""numeric-train-median-boundary — train median fit 경계(누수 vs 안전).

난점: 결측 대치 통계(median)를 전체 데이터로 계산하면 holdout 정보가 train 처리로
      역류(누수)한다. train-only fit이라야 안전하다는 경계를 시각화.
표현: train/holdout를 세로선으로 나누고, holdout 값이 median 상자로 넘어오는
      화살표를 full-fit에선 ORANGE(LEAK)로, train-only에선 X로 차단(FAINT).
출처: numeric-transforms-missing 고정 fixture — train [20,30,NaN,40], holdout [200].
자산 텍스트는 한국어 기본(tools/viz/DESIGN.md §3-1) — 영어 원문은 L(ko, en)에 보존.
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
from tableframe import (CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                        PRIMARY_FILL, arrow, box, canvas, note, save, title)

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L  # noqa: E402

VIZ_ID = "numeric-train-median-boundary"
OUT = Path(__file__).resolve().parent.parent / "frames" / VIZ_ID

TRAIN_VALS = ["20", "30", "NaN", "40"]


def base(ax, train_edge, hold_edge, train_face, hold_face):
    # split line
    ax.plot([50, 50], [14, 84], color=INK, lw=2.4, linestyle=(0, (5, 4)), zorder=1)
    note(ax, 24, 82, "train", color=MUTED, size=15, ha="center")
    note(ax, 76, 82, "holdout", color=MUTED, size=15, ha="center")

    # train box + values
    box(ax, 10, 50, 32, 26, "", face=train_face, edge=train_edge, lw=2.6)
    for i, v in enumerate(TRAIN_VALS):
        col = MUTED if v == "NaN" else INK
        note(ax, 26, 71 - i * 5.0, v, color=col, size=15, ha="center", weight="bold")

    # holdout box + value
    box(ax, 58, 50, 32, 26, "200", face=hold_face, edge=hold_edge, tcol=INK, fs=20, lw=2.6)


def draw_full_fit():
    fig, ax = canvas()
    title(ax, L("전체 데이터로 median fit  =  누수", "median fit on ALL data  =  leak"))
    base(ax, INK, ORANGE, CANVAS, ORANGE_FILL)

    # median box
    box(ax, 30, 14, 40, 16, "", face=CANVAS, edge=INK, lw=2.6)
    note(ax, 50, 25, L("median(전체) = 35", "median(all) = 35"), color=INK, size=15, ha="center")
    note(ax, 50, 19, "NaN  ->  35", color=INK, size=14, ha="center")

    # leak arrow: holdout 200 crosses split into median box
    arrow(ax, (70, 50), (58, 31), color=ORANGE, lw=3.4)
    # 화살표가 y=42에서 x≈65를 지나므로 라벨은 오른쪽으로 비켜 놓는다(글자 관통 방지).
    note(ax, 70.5, 42, L("누수", "LEAK"), color=ORANGE, size=15, ha="center")
    # train also feeds (neutral)
    arrow(ax, (26, 50), (42, 31), color=MUTED, lw=2.0)

    save(fig, OUT, "full-fit")


def draw_train_only():
    fig, ax = canvas()
    title(ax, L("train만으로 median fit  =  안전", "median fit on train ONLY  =  safe"))
    base(ax, PRIMARY, FAINT, PRIMARY_FILL, CANVAS)

    # median box
    box(ax, 30, 14, 40, 16, "", face=CANVAS, edge=PRIMARY, lw=2.8)
    note(ax, 50, 25, "median(train) = 30", color=INK, size=15, ha="center")
    note(ax, 50, 19, "NaN  ->  30", color=PRIMARY, size=14, ha="center")

    # train feeds median (PRIMARY)
    arrow(ax, (26, 50), (42, 31), color=PRIMARY, lw=3.4)
    note(ax, 30, 40, L("안전", "safe"), color=PRIMARY, size=15, ha="center")

    # blocked holdout arrow (FAINT) with an X on it
    arrow(ax, (70, 50), (60, 33), color=FAINT, lw=2.0)
    cx, cy = 64.5, 42.0
    ax.plot([cx - 2.4, cx + 2.4], [cy - 2.4, cy + 2.4], color=FAINT, lw=3.0, zorder=6)
    ax.plot([cx - 2.4, cx + 2.4], [cy + 2.4, cy - 2.4], color=FAINT, lw=3.0, zorder=6)

    save(fig, OUT, "train-only")


draw_full_fit()
draw_train_only()

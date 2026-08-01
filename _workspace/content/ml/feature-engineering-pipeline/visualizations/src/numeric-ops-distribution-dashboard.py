#!/usr/bin/env python3
"""numeric-ops-distribution-dashboard — 운영 중 분포 모니터링 대시보드.

난점: 파이프라인 배포 후 입력 분포가 서서히 이동(drift)해도 단일 시점 검사로는
      놓친다. 임계선 대비 시계열로 above_rate 상승을 조기 포착해야 한다.
표현: 30일 시계열에 missing/below/above rate 3선과 8% 임계선(FAINT)을 그리고,
      post-deploy 상태에서 day15 배포 후 above_rate(ORANGE)가 임계선을 넘는다.
출처: 운영 모니터링 고정 fixture(결정론 하드코딩 배열).
자산 텍스트는 한국어 기본(tools/viz/DESIGN.md §3-1) — 영어 원문은 L(ko, en)에 보존.
"""
import math
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
from tableframe import (FAINT, INK, MUTED, ORANGE, PRIMARY, canvas, note, save,
                        title)

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L  # noqa: E402

VIZ_ID = "numeric-ops-distribution-dashboard"
OUT = Path(__file__).resolve().parent.parent / "frames" / VIZ_ID

DAYS = list(range(1, 31))
THRESH = 8.0


def px(day):
    return 12.0 + (day - 1) / 29.0 * 80.0


def py(rate):
    return 20.0 + rate / 18.0 * 62.0


# deterministic stable series (small fixed wiggle)
MISSING_STABLE = [round(3 + 0.25 * math.sin(0.9 * d), 3) for d in DAYS]
BELOW_STABLE = [round(2 + 0.20 * math.cos(0.7 * d), 3) for d in DAYS]
ABOVE_STABLE = [round(2 + 0.20 * math.sin(0.6 * d + 1), 3) for d in DAYS]

# post-deploy: above rises after day 15 from 2 to ~15 by day 30
ABOVE_PD = []
for d in DAYS:
    if d <= 15:
        ABOVE_PD.append(round(2 + 0.15 * math.sin(0.6 * d + 1), 3))
    else:
        ABOVE_PD.append(round(2 + (15 - 2) * (d - 15) / 15.0 + 0.12 * math.sin(0.9 * d), 3))
MISSING_PD = [round(3 + 0.22 * math.sin(0.9 * d), 3) for d in DAYS]
BELOW_PD = [round(2 + 0.18 * math.cos(0.7 * d), 3) for d in DAYS]


def frame_base(ax):
    # axes box
    ax.plot([12, 92], [20, 20], color=INK, lw=2.2, zorder=2)
    ax.plot([12, 12], [20, 84], color=INK, lw=2.2, zorder=2)
    # y ticks 0, 8, 18
    for r in (0, 8, 18):
        y = py(r)
        ax.plot([11, 12], [y, y], color=INK, lw=2.0, zorder=2)
        note(ax, 9.5, y, f"{r}", color=MUTED, size=11, ha="right", weight="normal")
    note(ax, 4.5, py(9), L("비율 %", "rate %"), color=MUTED, size=12, ha="center", weight="normal")
    # x ticks 1,15,30
    for d in (1, 15, 30):
        x = px(d)
        ax.plot([x, x], [19, 20], color=INK, lw=2.0, zorder=2)
        note(ax, x, 16.5, f"{d}", color=MUTED, size=11, ha="center", weight="normal")
    note(ax, 52, 12.5, L("일", "day"), color=MUTED, size=12, ha="center", weight="normal")
    # threshold line (FAINT)
    yt = py(THRESH)
    ax.plot([12, 92], [yt, yt], color=FAINT, lw=2.2, linestyle=(0, (6, 4)), zorder=1)
    note(ax, 90, yt + 2.4, L("8% 기준값", "8% threshold"), color=MUTED, size=11.5, ha="right",
         weight="normal")


def line(ax, series, color, lw=2.6, ls="-"):
    xs = [px(d) for d in DAYS]
    ys = [py(v) for v in series]
    ax.plot(xs, ys, color=color, lw=lw, linestyle=ls, zorder=4)


def draw_stable():
    fig, ax = canvas()
    title(ax, L("분포 모니터: 30일 안정 구간", "Distribution monitor: 30 days stable"))
    frame_base(ax)
    line(ax, MISSING_STABLE, PRIMARY, lw=2.8)
    line(ax, BELOW_STABLE, MUTED, lw=2.2)
    line(ax, ABOVE_STABLE, MUTED, lw=2.2, ls=(0, (4, 3)))
    note(ax, px(30) + 1, py(MISSING_STABLE[-1]), "missing", color=PRIMARY, size=12, ha="left")
    note(ax, px(30) + 1, py(BELOW_STABLE[-1]) - 2.4, "below", color=MUTED, size=12, ha="left", weight="normal")
    note(ax, px(30) + 1, py(ABOVE_STABLE[-1]) + 2.4, "above", color=MUTED, size=12, ha="left", weight="normal")
    save(fig, OUT, "stable")


def draw_post_deploy():
    fig, ax = canvas()
    title(ax, L("분포 모니터: 배포 후 above_rate 이동",
                "Distribution monitor: above_rate drifts after deploy"))
    frame_base(ax)
    # deploy marker at day 15
    xd = px(15)
    ax.plot([xd, xd], [20, 84], color=INK, lw=2.0, linestyle=(0, (3, 3)), zorder=3)
    note(ax, xd, 86, L("배포", "deploy"), color=INK, size=12.5, ha="center")

    line(ax, MISSING_PD, MUTED, lw=2.2)
    line(ax, BELOW_PD, MUTED, lw=2.2, ls=(0, (4, 3)))
    line(ax, ABOVE_PD, ORANGE, lw=3.2)  # single contrasted element
    note(ax, px(30) + 1, py(ABOVE_PD[-1]), "above", color=ORANGE, size=12.5, ha="left")
    note(ax, px(30) + 1, py(MISSING_PD[-1]) + 2.2, "missing", color=MUTED, size=12, ha="left", weight="normal")
    note(ax, px(30) + 1, py(BELOW_PD[-1]) - 2.2, "below", color=MUTED, size=12, ha="left", weight="normal")
    save(fig, OUT, "post-deploy")


draw_stable()
draw_post_deploy()

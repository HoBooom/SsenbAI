#!/usr/bin/env python3
"""numeric-standardize-ruler — 표준화(z-score)가 서로 다른 원 단위를 같은 자로 바꾼다.

난점: z=1.0이 age에선 +10년, hours에선 +10시간처럼 원 단위 의미가 다르다는 점을
      학습자가 "같은 1"로 오해하기 쉽다.
표현: age/hours 두 수평 축에 mean/std 눈금을 찍고, 선택 행의 z 위치를 두 축에
      PRIMARY 점으로 표시. 아래 표에서 해당 행을 강조.
출처: 고정 train stats age mean=40 std=10, hours mean=45 std=10 및 행 A/B/C fixture.
자산 텍스트는 한국어 기본(tools/viz/DESIGN.md §3-1) — 영어 원문은 L(ko, en)에 보존.
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
from tableframe import (FAINT, INK, MUTED, PRIMARY, PRIMARY_FILL, canvas, note,
                        save, table, title)

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L  # noqa: E402

VIZ_ID = "numeric-standardize-ruler"
OUT = Path(__file__).resolve().parent.parent / "frames" / VIZ_ID

AGE_Y = 66.0
HRS_Y = 48.0
AGE_TICKS = [(-2, "20"), (-1, "30"), (0, "40"), (1, "50"), (2, "60")]
HRS_TICKS = [(-2, "25"), (-1, "35"), (0, "45"), (1, "55"), (2, "65")]

# row_id -> (age_raw, age_z, hours_raw, hours_z)
ROWS = {
    "row-a": ("50", 1.0, "55", 1.0),
    "row-b": ("30", -1.0, "35", -1.0),
    "row-c": ("60", 2.0, "65", 2.0),
}
ROW_ORDER = ["row-a", "row-b", "row-c"]
ROW_LABEL = {"row-a": "A", "row-b": "B", "row-c": "C"}


def xz(z):
    return 52.0 + z * 13.0


def axis(ax, y, name, stats, ticks):
    ax.plot([xz(-2), xz(2)], [y, y], color=INK, lw=2.4, zorder=2)
    note(ax, 8, y, name, color=INK, size=15, ha="left")
    note(ax, 8, y - 3.2, stats, color=MUTED, size=11.5, ha="left", weight="normal")
    for z, lab in ticks:
        x = xz(z)
        ax.plot([x, x], [y - 1.4, y + 1.4], color=INK, lw=2.0, zorder=2)
        note(ax, x, y - 3.6, lab, color=MUTED, size=11, ha="center", weight="normal")
        note(ax, x, y + 3.4, f"z={z:+.0f}", color=FAINT, size=9.5, ha="center", weight="normal")


def draw(active):
    fig, ax = canvas()
    title(ax, L("표준화: 원 단위  ->  z-score", "Standardization: raw units  ->  z-score"))

    axis(ax, AGE_Y, "age", "mean=40  std=10", AGE_TICKS)
    axis(ax, HRS_Y, "hours", "mean=45  std=10", HRS_TICKS)

    age_raw, age_z, hrs_raw, hrs_z = ROWS[active]
    xa, xh = xz(age_z), xz(hrs_z)
    ax.plot([xa], [AGE_Y], "o", color=PRIMARY, markersize=17, zorder=6)
    ax.plot([xh], [HRS_Y], "o", color=PRIMARY, markersize=17, zorder=6)
    ax.plot([xa, xh], [AGE_Y, HRS_Y], color=PRIMARY, lw=1.8, linestyle=(0, (4, 3)), zorder=4)
    note(ax, xa, AGE_Y + 6.2, f"z={age_z:+.1f}", color=PRIMARY, size=13, ha="center")
    note(ax, xh, HRS_Y + 6.2, f"z={hrs_z:+.1f}", color=PRIMARY, size=13, ha="center")

    # table
    header = ["row", "age_raw", "age_z", "hours_raw", "hours_z"]
    col_w = [10, 16, 12, 18, 14]
    rows = []
    style = {}
    for ri, rid in enumerate(ROW_ORDER):
        ar, az, hr, hz = ROWS[rid]
        rows.append([ROW_LABEL[rid], ar, f"{az:+.1f}", hr, f"{hz:+.1f}"])
        if rid == active:
            for c in range(len(header)):
                style[(ri, c)] = (PRIMARY_FILL, PRIMARY, INK, "bold")
    tx = 50 - sum(col_w) / 2
    table(ax, tx, 34, header, rows, col_w, cell_style=style)

    note(ax, 50, 4.5,
         L("z=1.0은 age에서 +10년, hours에서 +10시간 — 원 단위가 다릅니다",
           "z=1.0 means +10 years on age but +10 hours on hours (different units)"),
         color=MUTED, size=12.5, ha="center", weight="normal")

    save(fig, OUT, active)


for r in ROW_ORDER:
    draw(r)

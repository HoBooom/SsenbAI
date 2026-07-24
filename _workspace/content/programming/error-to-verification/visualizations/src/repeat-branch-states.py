#!/usr/bin/env python3
"""4.6 — 같은 에러가 반복될 때 닫힌 루프와 진단 분기.

상태: spin(정보가 늘지 않는 순환) / diagnose(관찰을 넣어 두 갈래로 나눔).
본문 결속: 경로·build_id·변환 코드 비교(노트북 nb-s6-mismatch).
"""
from pathlib import Path

from textframe import (FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                       PRIMARY_FILL, band, canvas, note, save, title)

OUT = Path(__file__).resolve().parents[1] / "frames" / "repeat-branch-states"

BW, BH = 21.0, 11.0


def box(ax, cx, cy, label, sub="", face="#ffffff", edge=INK, tc=INK, lw=2.6, w=BW):
    band(ax, cx - w / 2, cy - BH / 2, w, BH, face, edge, lw=lw)
    note(ax, cx, cy + (1.6 if sub else 0.0), label, tc, size=14.0, ha="center")
    if sub:
        note(ax, cx, cy - 3.2, sub, MUTED, size=11.5, ha="center", weight="normal")


def arrow(ax, p0, p1, color=INK, lw=2.2):
    ax.annotate("", xy=p1, xytext=p0,
                arrowprops=dict(arrowstyle="-|>", color=color, linewidth=lw,
                                mutation_scale=18, shrinkA=2, shrinkB=2))


def draw_spin():
    fig, ax = canvas()
    title(ax, "Closed loop — try 3 carries no fact that try 1 lacked")
    ys = 60.0
    xs = [16.0, 38.5, 61.0, 84.0]
    labels = [("ASK AGAIN", "fix the conversion"), ("AI PATCH", "int(float(raw))"),
              ("RUN", "same command"), ("SAME ERROR", "same path, same line")]
    for x, (lab, sub) in zip(xs, labels):
        box(ax, x, ys, lab, sub, edge=ORANGE if lab == "SAME ERROR" else INK,
            tc=ORANGE if lab == "SAME ERROR" else INK)
    for a, b in zip(xs, xs[1:]):
        arrow(ax, (a + BW / 2, ys), (b - BW / 2, ys))
    # 되돌아가는 화살표
    ax.plot([xs[3], xs[3]], [ys - BH / 2, 34.0], color=ORANGE, linewidth=2.4, zorder=3)
    ax.plot([xs[3], xs[0]], [34.0, 34.0], color=ORANGE, linewidth=2.4, zorder=3)
    arrow(ax, (xs[0], 34.0), (xs[0], ys - BH / 2), color=ORANGE, lw=2.4)
    note(ax, 50.0, 28.0, "no new evidence enters the loop", ORANGE, size=16, ha="center")
    note(ax, 50.0, 17.0,
         "if two edits really ran, the path, the line or the message would have moved",
         INK, size=14.5, ha="center", weight="normal")
    save(fig, OUT, "spin")


def draw_diagnose():
    fig, ax = canvas()
    title(ax, "Break the loop — observe first, then split the question")
    ys = 66.0
    box(ax, 16.0, ys, "SAME ERROR", "twice in a row", edge=ORANGE, tc=ORANGE)
    box(ax, 50.0, ys, "COMPARE", "", face=PRIMARY_FILL, edge=PRIMARY, tc=PRIMARY, w=30.0)
    note(ax, 50.0, ys - 2.4, "source path / build_id / code line", PRIMARY, size=11.5,
         ha="center", weight="normal")
    arrow(ax, (16.0 + BW / 2, ys), (50.0 - 15.0, ys), color=ORANGE, lw=2.4)

    box(ax, 82.0, ys + 14.0, "CODE DEFECT", "path + build match", w=26.0)
    box(ax, 82.0, ys - 14.0, "STALE DEPLOY", "path + build differ",
        face=ORANGE_FILL, edge=ORANGE, tc=ORANGE, w=26.0)
    arrow(ax, (65.0, ys + 2.0), (82.0 - 13.0, ys + 12.0), color=PRIMARY, lw=2.4)
    arrow(ax, (65.0, ys - 2.0), (82.0 - 13.0, ys - 12.0), color=PRIMARY, lw=2.4)

    note(ax, 50.0, 34.0, "observed: /workspace/src/scoring.py   vs   /opt/app/releases/2026-07-18/scoring.py",
         INK, size=13.5, ha="center", weight="normal")
    note(ax, 50.0, 27.0, "observed: build 2026.07.20.2   vs   2026.07.18.4",
         INK, size=13.5, ha="center", weight="normal")
    note(ax, 50.0, 16.0, "ask for read-only checks, not a third patch", ORANGE, size=16,
         ha="center")
    save(fig, OUT, "diagnose")


draw_spin()
draw_diagnose()

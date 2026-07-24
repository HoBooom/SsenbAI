#!/usr/bin/env python3
"""numeric-outlier-review-gate — 이상치 처리 결정 게이트.

난점: 이상치를 무조건 제거/클리핑하면 안 되고, 원인(오류/희귀실측/불확실)에 따라
      다른 판정으로 라우팅해야 한다는 의사결정 흐름을 학습자가 헷갈린다.
표현: error? -> realistic? -> cost 세 게이트를 가로로 두고, 예시 하나를 한 판정으로
      라우팅하는 경로만 PRIMARY로 켜고 나머지는 FAINT.
출처: numeric-transforms-missing 이상치 검수 게이트 고정 예시 3종.
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
from tableframe import (CANVAS, FAINT, INK, MUTED, PRIMARY, PRIMARY_FILL, arrow,
                        box, canvas, note, save, title)

VIZ_ID = "numeric-outlier-review-gate"
OUT = Path(__file__).resolve().parent.parent / "frames" / VIZ_ID

# gate geometry: (x, label)  gate width 20, height 12, y=58
GATES = [(8, "error?"), (40, "realistic?"), (72, "cost")]
GW, GH, GY = 20, 12, 58
# verdicts: (x, label)  width 28, height 12, y=14
VERD = [(3, "block + recover source"), (36, "keep baseline + clip"), (69, "review queue")]
VW, VH, VY = 28, 12, 14

# state -> (example, active_gates, active_verdict_idx, active_edges)
# active_edges: set of edge keys among {"g0v0","g0g1","g1v1","g1g2","g2v2"}
STATES = {
    "sensor-error": ("sensor: -9999", {0}, 0, {"g0v0"}),
    "rare-real": ("income: 2.5M", {0, 1}, 1, {"g0g1", "g1v1"}),
    "unconfirmed": ("spike: 5x value", {0, 1, 2}, 2, {"g0g1", "g1g2", "g2v2"}),
}


def gcx(i):
    return GATES[i][0] + GW / 2


def vcx(i):
    return VERD[i][0] + VW / 2


def draw(sid):
    example, agates, averd, aedges = STATES[sid]
    fig, ax = canvas()
    title(ax, "Outlier review gates: one example -> one verdict")

    # example input box (subject, always PRIMARY)
    box(ax, 6, 78, 30, 11, example, face=PRIMARY_FILL, edge=PRIMARY, tcol=INK, fs=14, lw=2.8)
    arrow(ax, (gcx(0), 78), (gcx(0), GY + GH), color=PRIMARY, lw=3.0)

    # gates
    for i, (gx, glab) in enumerate(GATES):
        on = i in agates
        box(ax, gx, GY, GW, GH, glab,
            face=PRIMARY_FILL if on else CANVAS,
            edge=PRIMARY if on else FAINT,
            tcol=INK if on else MUTED, fs=15, lw=2.8 if on else 1.8)

    # verdicts
    for i, (vx, vlab) in enumerate(VERD):
        on = i == averd
        fs = 12.5 if len(vlab) > 16 else 13.5
        box(ax, vx, VY, VW, VH, vlab,
            face=PRIMARY_FILL if on else CANVAS,
            edge=PRIMARY if on else FAINT,
            tcol=INK if on else MUTED, fs=fs, lw=2.8 if on else 1.8)

    def edge(key, p0, p1, lab, lx, ly):
        on = key in aedges
        col = PRIMARY if on else FAINT
        arrow(ax, p0, p1, color=col, lw=3.2 if on else 1.6)
        note(ax, lx, ly, lab, color=PRIMARY if on else FAINT,
             size=12, ha="center", weight="bold" if on else "normal")

    # gate -> gate (horizontal, "no")
    edge("g0g1", (GATES[0][0] + GW, GY + GH / 2), (GATES[1][0], GY + GH / 2), "no", 34, GY + GH / 2 + 3)
    edge("g1g2", (GATES[1][0] + GW, GY + GH / 2), (GATES[2][0], GY + GH / 2), "no", 66, GY + GH / 2 + 3)
    # gate -> verdict (down, "yes"/route)
    edge("g0v0", (gcx(0), GY), (vcx(0), VY + VH), "yes", gcx(0) - 6, 40)
    edge("g1v1", (gcx(1), GY), (vcx(1), VY + VH), "yes", gcx(1) - 6, 40)
    edge("g2v2", (gcx(2), GY), (vcx(2), VY + VH), "route", gcx(2) + 6, 40)

    save(fig, OUT, sid)


for s in ["sensor-error", "rare-real", "unconfirmed"]:
    draw(s)

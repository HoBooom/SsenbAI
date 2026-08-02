#!/usr/bin/env python3
"""parameter-to-partition-map — 군집 파라미터 하나만 바꿔 분할 원인을 격리하는 지도.

난점: 학습자는 군집 결과가 흔들릴 때 무엇이 원인인지 못 짚는다. k·eps·초기
      시드·표본 창을 동시에 바꿔놓고 "결과가 달라졌다"만 관찰하면, 어떤 손잡이가
      분할(partition)을 바꿨는지 인과를 분리할 수 없다.
표현: 가운데 고정된 data snapshot(hash/transform/metric 고정) 상자에서 네 손잡이가
      각 분할 카드로 뻗어나간다. 각 상태는 손잡이 하나만 PRIMARY로 강조하고
      "change 1 / hold: 나머지 셋 + 데이터"를 ASCII로 명시한다. 점수 없음(스키마).
출처: https://scikit-learn.org/stable/modules/clustering.html
"""
import sys
from pathlib import Path

SRC = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/src"
if SRC not in sys.path:
    sys.path.insert(0, SRC)
import clusterviz as cv

OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/frames/parameter-to-partition-map")

# 중심 상자
CX, CY, CW, CH = 38.0, 43.0, 24.0, 15.0

# 손잡이 카드: state -> (x, y, w, h, label lines, arrow start, arrow end, hold-list)
KNOBS = {
    "k":      dict(box=(6.0, 70.0, 25.0, 14.0),  lines="knob: k\n(n clusters)\n-> P(k)",
                   a0=(41.0, 57.0), a1=(23.0, 71.5), hold="eps, seed, window, data"),
    "eps":    dict(box=(69.0, 70.0, 25.0, 14.0),  lines="knob: eps\n(DBSCAN radius)\n-> P(eps)",
                   a0=(59.0, 57.0), a1=(77.0, 71.5), hold="k, seed, window, data"),
    "seed":   dict(box=(6.0, 15.0, 25.0, 14.0),   lines="knob: seed\n(init / random_state)\n-> P(seed)",
                   a0=(41.0, 43.5), a1=(23.0, 27.5), hold="k, eps, window, data"),
    "window": dict(box=(69.0, 15.0, 25.0, 14.0),  lines="knob: window\n(sample window)\n-> P(window)",
                   a0=(59.0, 43.5), a1=(77.0, 27.5), hold="k, eps, seed, data"),
}
ORDER = ["k", "eps", "seed", "window"]


def render(state):
    fig, ax = cv.canvas()
    cv.title(ax, "One knob at a time: parameter -> partition map")

    # 가운데 고정 데이터 스냅샷 상자
    cv.box(ax, CX, CY, CW, CH, "data snapshot\n(hash, transform,\nmetric fixed)",
           face=cv.CANVAS, edge=cv.INK, tcol=cv.INK, fs=13, lw=2.8)

    for key in ORDER:
        d = KNOBS[key]
        sel = (key == state)
        edge = cv.PRIMARY if sel else cv.FAINT
        face = cv.PRIMARY_FILL if sel else cv.CANVAS
        tcol = cv.INK if sel else cv.MUTED
        acol = cv.PRIMARY if sel else cv.FAINT
        lw = 3.2 if sel else 2.0
        cv.arrow(ax, d["a0"], d["a1"], color=acol, lw=(3.0 if sel else 2.0), ms=15)
        bx, by, bw, bh = d["box"]
        cv.box(ax, bx, by, bw, bh, d["lines"], face=face, edge=edge, tcol=tcol,
               fs=12.5, lw=lw, family=cv.MONO)

    d = KNOBS[state]
    cv.note(ax, 50.0, 8.5, "change 1: %s     hold: %s" % (state, d["hold"]),
            color=cv.PRIMARY, size=14.5, ha="center")
    cv.note(ax, 50.0, 3.5,
            "changing multiple knobs at once => cannot isolate the cause",
            color=cv.INK, size=13.5, ha="center")
    cv.save(fig, OUT, state)


for st in ORDER:
    render(st)

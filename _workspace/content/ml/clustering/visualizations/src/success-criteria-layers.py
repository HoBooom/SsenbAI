#!/usr/bin/env python3
"""success-criteria-layers — 12.1 성공 기준 (성공 기준은 계층적 게이트).

난점: "실루엣 점수가 높으면 좋은 군집" 같은 단일 지표 신뢰. 성공 기준은
      내부 기하 → 재표집 안정성 → 홀드아웃 지속성 → 행동 결과의 계층 게이트다.
표현: 4개 동심 사각 링(inner→outer)으로 계층을 쌓고, 각 상태에서 한 링만
      PRIMARY로 강조하며 그 층이 필요로 하는 증거·실패양상을 ASCII로 보인다.
      REJECT gate 마커로 어느 층이든 탈락 가능함을 표시한다. 수치 점수 없음(schema only).
출처: https://scikit-learn.org/stable/modules/clustering.html#clustering-performance-evaluation
"""
import sys
from pathlib import Path

SRC = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/src"
sys.path.insert(0, SRC)
import clusterviz as cv  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = Path(SRC).parent / "frames" / "success-criteria-layers"

CX, CY = 37.0, 45.0
SIDES = [66.0, 50.0, 34.0, 18.0]  # outer -> inner
# index 0 outer, 3 inner
RING_LABEL = ["action outcome", "holdout behavior",
              "resampling stability", "intrinsic geometry"]
# map state name -> ring index
STATE_RING = {"action": 0, "holdout": 1, "stability": 2, "intrinsic": 3}

INFO = {
    "intrinsic": ("intrinsic geometry",
                  ["evidence: silhouette / compactness",
                   "fails on: non-convex shapes, noise"]),
    "stability": ("resampling stability",
                  ["evidence: seed & subsample ARI",
                   "fails on: labels shift across runs"]),
    "holdout": ("holdout behavior",
                ["evidence: profile persists over time",
                 "fails on: drift, one-off artifact"]),
    "action": ("action outcome",
               ["evidence: randomized experiment",
                "fails on: no lift, guardrail breach"]),
}


def render(state):
    fig, ax = cv.canvas()
    cv.title(ax, "Success criteria are layered gates", y=93)
    cv.note(ax, 50, 85.5, "pass inner -> outer; any layer can REJECT",
            color=cv.MUTED, size=13.5, ha="center")

    hi = STATE_RING[state]
    for k, side in enumerate(SIDES):
        half = side / 2
        face = cv.PRIMARY_FILL if k == hi else cv.CANVAS
        edge = cv.PRIMARY if k == hi else cv.INK
        lw = 4.2 if k == hi else 2.4
        ax.add_patch(Rectangle((CX - half, CY - half), side, side,
                               facecolor=face, edgecolor=edge, linewidth=lw,
                               zorder=2 + k, joinstyle="miter"))
        # ring label just inside its top edge (inner ring at center)
        top = CY + half
        ly = CY if k == 3 else top - 3.4
        lcol = cv.PRIMARY if k == hi else cv.INK
        cv.note(ax, CX, ly, RING_LABEL[k], color=lcol, size=11.5 if k < 3 else 12.5,
                ha="center", family=cv.SANS, weight="bold")

    # REJECT gate marker (angular badge below the rings)
    gx, gy, gw, gh = CX - 13, 4.0, 26, 6.5
    cv.box(ax, gx, gy, gw, gh, "REJECT gate", face=cv.ORANGE_FILL,
           edge=cv.ORANGE, tcol=cv.ORANGE, fs=12, lw=2.6)
    cv.arrow(ax, (CX, CY - SIDES[0] / 2), (CX, gy + gh), color=cv.ORANGE,
             lw=2.4, ms=13)

    # right evidence panel for the highlighted layer
    px0, py0, pw, ph = 68, 30, 30, 34
    cv.box(ax, px0, py0, pw, ph, face=cv.CANVAS, edge=cv.PRIMARY, lw=3.0)
    layer_name, rows = INFO[state]
    cv.note(ax, px0 + pw / 2, py0 + ph - 5, "active layer", color=cv.MUTED,
            size=11, ha="center")
    cv.note(ax, px0 + pw / 2, py0 + ph - 11, layer_name, color=cv.PRIMARY,
            size=12.5, ha="center")
    cv.note(ax, px0 + 2.5, py0 + ph - 19, rows[0], color=cv.INK, size=9.8,
            ha="left", family=cv.MONO)
    cv.note(ax, px0 + 2.5, py0 + ph - 25, rows[1], color=cv.ORANGE, size=9.8,
            ha="left", family=cv.MONO)

    cv.note(ax, 50, 1.6, "schema only - no numeric scores", color=cv.MUTED,
            size=11, ha="center")
    cv.save(fig, OUT, state)


for st in ("intrinsic", "stability", "holdout", "action"):
    render(st)

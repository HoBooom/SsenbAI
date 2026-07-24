#!/usr/bin/env python3
"""labeled-vs-unlabeled-contract — 12.1 성공 기준 (군집은 발견이 아니라 선택).

난점: 군집화가 "라벨 없는 데이터에서 구조를 자동 발견"한다는 오해. 실제로는
      목적(purpose)이 허용 피처·거리·성공기준·해석을 모두 계약처럼 고정한다.
표현: purpose→unit→features→metric/model→partition→validation→action 7노드
      방향 그래프. 같은 데이터라도 purpose(campaign vs inventory)가 바뀌면
      허용 피처·거리·해석 하위 라벨이 통째로 달라짐을 대비로 보인다.
출처: https://scikit-learn.org/stable/modules/clustering.html
"""
import sys
from pathlib import Path

SRC = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/src"
sys.path.insert(0, SRC)
import clusterviz as cv  # noqa: E402

OUT = Path(SRC).parent / "frames" / "labeled-vs-unlabeled-contract"

NODES = ["purpose", "unit", "features", "metric/\nmodel", "partition",
         "validation", "action"]

SUBS = {
    "campaign": ["campaign", "customer", "recency,freq", "RFM dist",
                 "k groups", "silhouette", "target offer"],
    "inventory": ["inventory", "sku", "sku,return,ch", "mixed dist",
                  "k groups", "stability", "restock rule"],
}

FLAVOR = {
    "campaign": ["allow: recency/frequency/monetary features",
                 "forbid: reading a group as an inventory SKU rule"],
    "inventory": ["allow: sku / return-rate / channel features",
                  "forbid: reading a group as a marketing RFM segment"],
}

W, H, GAP = 11.0, 16.0, 1.8
Y = 50.0
START = (100 - (7 * W + 6 * GAP)) / 2  # centered row


def left(i):
    return START + i * (W + GAP)


def render(state):
    fig, ax = cv.canvas()
    cv.title(ax, "Clustering is a choice, not an automatic discovery", y=93)
    cv.note(ax, 50, 85,
            "purpose fixes the allowed features, distance, success criteria",
            color=cv.MUTED, size=13.5, ha="center")

    subs = SUBS[state]
    for i, label in enumerate(NODES):
        x = left(i)
        highlight = (i == 0)  # purpose node
        face = cv.PRIMARY_FILL if highlight else cv.CANVAS
        edge = cv.PRIMARY if highlight else cv.INK
        tcol = cv.PRIMARY if highlight else cv.INK
        cv.box(ax, x, Y, W, H, label, face=face, edge=edge, tcol=tcol,
               fs=11, lw=3.2 if highlight else 2.4)
        # flavored sub-label under each node
        scol = cv.PRIMARY if highlight else cv.MUTED
        cv.note(ax, x + W / 2, Y - 4.2, subs[i], color=scol, size=9.5,
                ha="center", family=cv.MONO)
        if i < 6:
            cv.arrow(ax, (x + W, Y + H / 2), (left(i + 1), Y + H / 2),
                     color=cv.INK, lw=2.4, ms=13)

    # purpose banner
    cv.box(ax, START, Y + H + 3.0, W, 5.0, "PURPOSE", face=cv.PRIMARY,
           edge=cv.PRIMARY, tcol=cv.CANVAS, fs=10, lw=2.0)

    # flavor / forbidden-interpretation panel
    fx0, fy0, fw, fh = 8, 12, 84, 20
    cv.box(ax, fx0, fy0, fw, fh, face=cv.CANVAS, edge=cv.INK, lw=2.2)
    lines = FLAVOR[state]
    cv.note(ax, fx0 + 4, fy0 + fh - 5.5, "downstream contract for purpose = "
            + state, color=cv.INK, size=13, ha="left")
    cv.note(ax, fx0 + 4, fy0 + fh - 11.5, lines[0], color=cv.PRIMARY, size=12,
            ha="left", family=cv.MONO)
    cv.note(ax, fx0 + 4, fy0 + fh - 16.0, lines[1], color=cv.ORANGE, size=12,
            ha="left", family=cv.MONO)

    cv.save(fig, OUT, state)


for st in ("campaign", "inventory"):
    render(st)

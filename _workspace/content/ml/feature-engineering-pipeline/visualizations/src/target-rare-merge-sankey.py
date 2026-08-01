#!/usr/bin/env python3
"""target-rare-merge-sankey — rare-category merge into __RARE__ bucket.

난점: 빈도가 낮은 카테고리(고유 ID)는 통계가 불안정해 인코딩을 신뢰할 수 없다.
      threshold 미만 카테고리를 __RARE__ 하나로 합치면 차원이 줄지만 개별 차이는
      사라진다 — 이 trade-off 를 before/after 흐름으로 봐야 한다.
표현: 좌측 u1..u5(빈도 표기), 우측 인코딩 결과 노드. before 는 항등 흐름이고
      count=1 인 u1/u3/u5 를 FAINT 로 둔다. after 는 u1/u3/u5 를 __RARE__ 로
      합류시키고(PRIMARY 흐름) u2/u4 는 그대로 둔다.
출처: feature-engineering-pipeline 레슨 — rare category handling.
자산 텍스트는 한국어 기본(tools/viz/DESIGN.md §3-1) — 영어 원문은 L(ko, en)에 보존.
"""
from pathlib import Path

import sys

import tableframe as tf

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "frames" / "target-rare-merge-sankey"

# name, count, is_rare(count < threshold=2)
CATS = [
    ("u1", 1, True),
    ("u2", 2, False),
    ("u3", 1, True),
    ("u4", 2, False),
    ("u5", 1, True),
]
LY = [80, 64, 48, 32, 16]   # left node centers
LX = 12
NW = 22
NH = 10


def lnode(ax, i, faint):
    name, cnt, _ = CATS[i]
    cy = LY[i]
    if faint:
        edge, tcol, face = tf.FAINT, tf.MUTED, tf.CANVAS
    else:
        edge, tcol, face = tf.INK, tf.INK, tf.CANVAS
    tf.box(ax, LX, cy - NH / 2, NW, NH, f"{name}  (n={cnt})",
           face=face, edge=edge, tcol=tcol, fs=14)
    return (LX + NW, cy)


def rnode(ax, x, cy, text, face, edge, tcol, w=26, h=10, fs=14):
    tf.box(ax, x, cy - h / 2, w, h, text, face=face, edge=edge, tcol=tcol, fs=fs)
    return (x, cy)


def draw(state):
    fig, ax = tf.canvas()
    RX = 66

    if state == "before":
        tf.title(ax, L("rare 범주 ID — 병합 전 (기준값 = 2)",
                       "Rare-category IDs — before merge (threshold = 2)"))
        for i in range(5):
            faint = CATS[i][2]
            p_l = lnode(ax, i, faint)
            name, cnt, _ = CATS[i]
            col = tf.FAINT if faint else tf.INK
            p_r = rnode(ax, RX, LY[i], L("%s -> 코드", "%s -> code") % name,
                        tf.CANVAS, col, tf.MUTED if faint else tf.INK)
            tf.arrow(ax, p_l, (p_r[0], p_r[1]), color=col,
                     lw=3.0 if not faint else 2.0)
        tf.note(ax, 50, 6, L("코드 5개; count=1 코드(옅은 것)는 불안정합니다",
                             "5 distinct codes; count=1 codes (faint) are unstable"),
                color=tf.MUTED, size=14, ha="center")
    else:
        tf.title(ax, L("rare 범주 ID — 병합 후 (기준값 = 2)",
                       "Rare-category IDs — after merge (threshold = 2)"))
        # right nodes: __RARE__ (receives u1,u3,u5), u2, u4 unchanged
        rare_c = (RX, 48)
        rrare = rnode(ax, RX, 48, "__RARE__", tf.PRIMARY_FILL, tf.PRIMARY, tf.PRIMARY,
                      w=28, h=14, fs=14)
        for i in range(5):
            name, cnt, rare = CATS[i]
            faint = rare
            p_l = lnode(ax, i, False)
            if rare:
                entry_y = 48 + (LY[i] - 48) * 0.28   # spread converge points on __RARE__ face
                tf.arrow(ax, p_l, (rrare[0], entry_y), color=tf.PRIMARY, lw=3.2)
            else:
                p_r = rnode(ax, RX, LY[i], L("%s -> 코드", "%s -> code") % name,
                            tf.CANVAS, tf.INK, tf.INK)
                tf.arrow(ax, p_l, (p_r[0], p_r[1]), color=tf.INK, lw=3.0)
        tf.note(ax, 50, 6, L("dim 5 -> 3;  개별 차이는 사라집니다",
                             "dim 5 -> 3;  individual differences lost"),
                color=tf.PRIMARY, size=15, ha="center")

    tf.save(fig, OUT, state)


for s in ["before", "after"]:
    draw(s)

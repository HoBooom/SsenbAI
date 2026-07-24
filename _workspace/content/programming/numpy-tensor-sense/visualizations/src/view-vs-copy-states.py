#!/usr/bin/env python3
"""view-vs-copy-states — 꺼낸 조각이 원본과 메모리를 공유하는지 2상태 (섹션 indexing-and-slicing).

난점: 슬라이스와 fancy indexing은 코드 겉모습이 거의 같은데 하나는 원본을 바꾸고
하나는 바꾸지 않는다. 출력만 보면 "왜 이번엔 안 바뀌지?"에서 막힌다.
표현: 원본 격자와 꺼낸 조각을 나란히 두고, 같은 대입(=0)의 파급을 상태로 대비한다.

상태: view(슬라이스 — 조각을 고치면 원본도 바뀜) / copy(fancy indexing — 원본 그대로)

데이터 출처: 본문 s3b/s3c code 블록 실측 출력.
실행: tools/viz/.venv/bin/python view-vs-copy-states.py
"""
from pathlib import Path

from arrayframe import (CX, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                        PRIMARY_FILL, arrow, canvas, grid, label, outline,
                        save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "view-vs-copy-states"

BASE = [[10, 11, 12, 13],
        [20, 21, 22, 23],
        [30, 31, 32, 33]]

S = 8.6
LX, RX = 14.0, 108.0
Y_TOP = 68.0


def draw(state):
    fig, ax = canvas()

    if state == "view":
        title(ax, "part = x[0:2, 1:3]   —   a slice is a VIEW")
        base_styles = {(0, 1): dict(face=PRIMARY_FILL, edge=PRIMARY, tcol=PRIMARY, lw=3.2)}
        base_vals = [row[:] for row in BASE]
        base_vals[0][1] = 0
        piece = [[0, 12], [21, 22]]
        piece_styles = {(0, 0): dict(face=PRIMARY_FILL, edge=PRIMARY, tcol=PRIMARY, lw=3.2)}
        piece_title = "part   shape (2, 2)"
        accent = PRIMARY
        verdict = "part[0, 0] = 0   ->   x[0, 1] became 0 too"
        foot = "part.base is x  ->  True     the slice never copied the data"
    else:
        title(ax, "picked = x[[0, 2]]   —   fancy indexing makes a COPY")
        base_styles = {(0, 0): dict(face="#ffffff", edge=MUTED, tcol=MUTED, lw=2.4)}
        base_vals = [row[:] for row in BASE]
        piece = [[0, 11, 12, 13], [30, 31, 32, 33]]
        piece_styles = {(0, 0): dict(face=ORANGE_FILL, edge=ORANGE, tcol=ORANGE, lw=3.2)}
        piece_title = "picked   shape (2, 4)"
        accent = ORANGE
        verdict = "picked[0, 0] = 0   ->   x[0, 0] is still 10"
        foot = "picked.base is None  ->  True     a fresh array was allocated"

    gx, gy, gw, gh = grid(ax, base_vals, LX, Y_TOP, s=S, styles=base_styles)
    label(ax, gx + gw / 2, gy + gh + 5.0, "x   shape (3, 4)", color=INK, size=16)

    if state == "view":
        outline(ax, gx + S, gy + gh - 2 * S, 2 * S, 2 * S, color=PRIMARY, lw=3.4)

    px, py, pw, ph = grid(ax, piece, RX, Y_TOP, s=S, styles=piece_styles)
    label(ax, px + pw / 2, py + ph + 5.0, piece_title, color=accent, size=16)

    # 두 배열 사이 관계 표시
    midx0, midx1 = gx + gw + 4.0, px - 4.0
    ycen = gy + gh - S
    if state == "view":
        arrow(ax, midx1, ycen, midx0, ycen, color=PRIMARY, lw=3.0)
        arrow(ax, midx0, ycen, midx1, ycen, color=PRIMARY, lw=3.0)
        label(ax, (midx0 + midx1) / 2, ycen + 5.5, "same memory", color=PRIMARY, size=15)
    else:
        arrow(ax, midx0, ycen, midx1, ycen, color=MUTED, lw=3.0)
        label(ax, (midx0 + midx1) / 2, ycen + 5.5, "copied out", color=MUTED, size=15)
        label(ax, (midx0 + midx1) / 2, ycen - 5.5, "no way back", color=MUTED, size=14,
              weight="normal")

    label(ax, CX, 20.0, verdict, color=accent, size=17)
    label(ax, CX, 12.0, foot, color=INK, size=14, mono=True, weight="normal")

    save(fig, OUT, state)


for s in ("view", "copy"):
    draw(s)

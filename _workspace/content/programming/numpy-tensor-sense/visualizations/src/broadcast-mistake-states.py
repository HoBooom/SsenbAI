#!/usr/bin/env python3
"""broadcast-mistake-states — 축 하나 차이가 만드는 조용한 사고 2상태 (섹션 broadcasting-in-practice).

난점: (3,)과 (3,1)은 화면에 찍히는 숫자가 같아 보이는데, 뺄셈 결과가 (3,)이 되기도
하고 (3,3)이 되기도 한다. 에러가 나지 않으므로 출력 수치만 보고는 사고를 눈치채기 어렵다.
표현: 같은 뺄셈을 두 모양으로 나란히 계산해 결과 격자의 크기 차이를 대비한다.

상태: aligned(두 배열 모두 (3,) — 원소별 차이 3개) /
      exploded(한쪽이 (3,1) — 모든 조합이 만들어져 9개, 에러 없음)

데이터 출처: 본문 s4b/s4c code 블록 실측 출력.
실행: tools/viz/.venv/bin/python broadcast-mistake-states.py
"""
from pathlib import Path

from arrayframe import (CX, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                        PRIMARY_FILL, canvas, grid, label, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "broadcast-mistake-states"

PRED = [1.0, 2.0, 3.0]
TRUE = [1.5, 2.5, 3.5]
ALIGNED = [[-0.5, -0.5, -0.5]]
EXPLODED = [[-0.5, 0.5, 1.5],
            [-1.5, -0.5, 0.5],
            [-2.5, -1.5, -0.5]]

S = 9.0
Y_MID = 52.0


def fmt(v):
    return f"{v:g}"


def draw(state):
    fig, ax = canvas()

    if state == "aligned":
        title(ax, "pred - true   with both shapes (3,)   ->   (3,)")
        accent, fill = PRIMARY, PRIMARY_FILL
    else:
        title(ax, "pred - true   with true shaped (3, 1)   ->   (3, 3)")
        accent, fill = ORANGE, ORANGE_FILL

    # 전체 폭을 상태별로 계산해 좌우 대칭 배치
    mid_w = 3 * S if state == "aligned" else S
    res_w = 3 * S
    total = 3 * S + 15.0 + mid_w + 15.0 + res_w
    x = CX - total / 2
    gx, gy, gw, gh = grid(ax, [[fmt(v) for v in PRED]], x, Y_MID + S / 2, s=S)
    label(ax, gx + gw / 2, gy + gh + 5.0, "pred  (3,)", color=INK, size=15)
    x = gx + gw + 7.0
    label(ax, x + 1.0, Y_MID, "-", color=INK, size=26)
    x += 8.0

    # 가운데: true — 상태에 따라 (3,) 가로 또는 (3,1) 세로
    if state == "aligned":
        tx, ty, tw, th = grid(ax, [[fmt(v) for v in TRUE]], x, Y_MID + S / 2, s=S)
        tlabel = "true  (3,)"
    else:
        tx, ty, tw, th = grid(ax, [[fmt(v)] for v in TRUE], x, Y_MID + 1.5 * S, s=S,
                              styles={(r, 0): dict(face=ORANGE_FILL, edge=ORANGE,
                                                   tcol=INK, lw=2.8) for r in range(3)})
        tlabel = "true  (3, 1)"
    label(ax, tx + tw / 2, ty + th + 5.0, tlabel, color=INK, size=15)

    x = tx + tw + 7.0
    label(ax, x + 1.0, Y_MID, "=", color=INK, size=26)
    x += 8.0

    # 오른쪽: 결과
    if state == "aligned":
        vals = [[fmt(v) for v in ALIGNED[0]]]
        rx, ry, rw, rh = grid(ax, vals, x, Y_MID + S / 2, s=S,
                              styles={(0, c): dict(face=fill, edge=accent, tcol=INK, lw=3.0)
                                      for c in range(3)})
        rlabel = "err  (3,)  —  3 numbers"
        foot = "(err ** 2).mean()  ->  0.25      one error per sample"
    else:
        vals = [[fmt(v) for v in row] for row in EXPLODED]
        rx, ry, rw, rh = grid(ax, vals, x, Y_MID + 1.5 * S, s=S,
                              styles={(r, c): dict(face=fill, edge=accent, tcol=INK, lw=3.0)
                                      for r in range(3) for c in range(3)})
        rlabel = "err  (3, 3)  —  9 numbers"
        foot = "(err ** 2).mean()  ->  1.5833333333333333      every pair got compared"
    label(ax, rx + rw / 2, ry + rh + 5.0, rlabel, color=accent, size=15)

    if state == "exploded":
        label(ax, CX, 22.0, "no error was raised  —  only the shape tells you", color=ORANGE, size=17)
    else:
        label(ax, CX, 22.0, "one difference per sample, as intended", color=PRIMARY, size=17)
    label(ax, CX, 13.0, foot, color=INK, size=14, mono=True, weight="normal")

    save(fig, OUT, state)


for s in ("aligned", "exploded"):
    draw(s)

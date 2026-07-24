#!/usr/bin/env python3
"""axis-collapse-states — axis 인자가 어느 방향을 접는지 3상태 (섹션 shape-and-axis).

난점: 학습자는 `axis=0`을 "행 방향"으로 읽어 결과가 (3,)일 거라 기대하지만 실제로는
0번 축이 사라져 (4,)가 나온다. 숫자로만 보면 왜 그런지 눈에 들어오지 않는다.
표현: 본문 code 블록과 동일한 (3,4) 배열을 숫자 격자로 그리고, 접히는 축을 상태로 분해.

상태: grid(원본과 두 축 방향) / axis0(0번 축이 접혀 (4,)) / axis1(1번 축이 접혀 (3,))

데이터 출처: 본문 s2a/s2b code 블록 실측 출력
  rng = np.random.default_rng(0); rng.integers(0, 10, size=(3, 4))
실행: tools/viz/.venv/bin/python axis-collapse-states.py
"""
from pathlib import Path

from arrayframe import (CX, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                        PRIMARY_FILL, arrow, canvas, grid, label, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "axis-collapse-states"

VALUES = [[8, 6, 5, 2],
          [3, 0, 0, 0],
          [1, 8, 6, 9]]
COL_SUM = [12, 14, 11, 11]   # axis=0
ROW_SUM = [21, 3, 24]        # axis=1

S = 9.0
X0, Y_TOP = CX - 2.0 * 9.0, 70.0


def draw(state):
    fig, ax = canvas()

    if state == "grid":
        title(ax, "batch.shape = (3, 4)   —   axis 0 runs down, axis 1 runs across")
        styles = {}
    elif state == "axis0":
        title(ax, "batch.sum(axis=0)  —  axis 0 collapses, result shape (4,)")
        styles = {(r, c): dict(face=PRIMARY_FILL, edge=PRIMARY, tcol=INK, lw=2.8)
                  for r in range(3) for c in range(4)}
    else:
        title(ax, "batch.sum(axis=1)  —  axis 1 collapses, result shape (3,)")
        styles = {(r, c): dict(face=ORANGE_FILL, edge=ORANGE, tcol=INK, lw=2.8)
                  for r in range(3) for c in range(4)}

    gx, gy, gw, gh = grid(ax, VALUES, X0, Y_TOP, s=S, styles=styles)

    # 축 방향 안내(항상 표시 — 강조는 상태별로)
    a0_col = PRIMARY if state == "axis0" else (FAINT if state == "axis1" else MUTED)
    a1_col = ORANGE if state == "axis1" else (FAINT if state == "axis0" else MUTED)
    arrow(ax, gx - 6.5, gy + gh, gx - 6.5, gy, color=a0_col, lw=3.0)
    label(ax, gx - 13.5, gy + gh / 2, "axis 0", color=a0_col, size=15)
    arrow(ax, gx, gy + gh + 5.0, gx + gw, gy + gh + 5.0, color=a1_col, lw=3.0)
    label(ax, gx + gw / 2, gy + gh + 8.5, "axis 1", color=a1_col, size=15)

    if state == "grid":
        label(ax, CX, 16.0, "axis = the index position that disappears after the reduction",
              color=MUTED, size=15, weight="normal")

    if state == "axis0":
        # 열별 합 -> 격자 아래 한 줄
        for c, v in enumerate(COL_SUM):
            arrow(ax, gx + c * S + S / 2, gy - 1.0, gx + c * S + S / 2, gy - 6.0,
                  color=PRIMARY, lw=2.4)
        grid(ax, [COL_SUM], gx, gy - 7.0, s=S,
             styles={(0, c): dict(face="#ffffff", edge=PRIMARY, tcol=PRIMARY, lw=3.2)
                     for c in range(4)})
        label(ax, gx + gw + 6.0, gy - 7.0 - S / 2, "shape (4,)", color=PRIMARY, size=16, ha="left")
        label(ax, CX, 16.0, "one number per column  —  4 columns survive",
              color=INK, size=15, weight="normal")

    if state == "axis1":
        # 행별 합 -> 격자 오른쪽 한 열
        rx = gx + gw + 7.0
        for r in range(3):
            ycen = gy + gh - (r + 0.5) * S
            arrow(ax, gx + gw + 1.0, ycen, rx - 1.0, ycen, color=ORANGE, lw=2.4)
        grid(ax, [[v] for v in ROW_SUM], rx, gy + gh, s=S,
             styles={(r, 0): dict(face="#ffffff", edge=ORANGE, tcol=ORANGE, lw=3.2)
                     for r in range(3)})
        label(ax, rx + S / 2, gy - 5.0, "shape (3,)", color=ORANGE, size=16)
        label(ax, CX, 16.0, "one number per row  —  3 rows survive",
              color=INK, size=15, weight="normal")

    save(fig, OUT, state)


for s in ("grid", "axis0", "axis1"):
    draw(s)

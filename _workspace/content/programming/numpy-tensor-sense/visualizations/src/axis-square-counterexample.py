#!/usr/bin/env python3
"""axis-square-counterexample — 같은 (4,) shape이 서로 다른 질문을 가린다 (섹션 shape-and-axis).

난점: X.shape == (4, 4)에서 mean(axis=0)과 mean(axis=1)의 결과가 둘 다 (4,)라, shape 검사만으로는
      올바른 축을 골랐는지 알 수 없다. 정사각 배열에서는 값의 불변조건이 필요하다.
표현: 4x4 특성 표에서 axis 0(특성 평균)과 axis 1(샘플 평균)이 각각 접혀 같은 (4,)를 만드는 두 상태,
      그리고 첫 열을 0으로 만든 3x3 비대칭 프로브에서 올바른 축만 [0, 20, 200]을 내는 상태.

상태: feature(axis=0 -> 특성 평균 (4,)) / sample(axis=1 -> 샘플 평균 (4,)) / probe(비대칭 반례)

데이터 출처: 노트북 셀 nb-s2-means / nb-s2-probe 실측 출력
  feature_mean = [38.9, 18.35, 188.75, 3562.5];  sample_mean = [997.2, 1010.72, 875.82, 924.75]
  feature_probe = [0, 20, 200];  wrong_probe = [36.6667, 73.3333, 110]
실행: tools/viz/.venv/bin/python axis-square-counterexample.py
"""
from pathlib import Path

from arrayframe import (CX, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                        PRIMARY_FILL, arrow, canvas, grid, label, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "axis-square-counterexample"

X = [["39.1", "18.7", "181", "3750"],
     ["39.5", "17.4", "186", "3800"],
     ["40.3", "18.0", "195", "3250"],
     ["36.7", "19.3", "193", "3450"]]
FEATURE_MEAN = ["38.9", "18.35", "188.75", "3562.5"]
SAMPLE_MEAN = ["997.2", "1010.72", "875.82", "924.75"]

PROBE = [["0", "10", "100"],
         ["0", "20", "200"],
         ["0", "30", "300"]]
PROBE_OK = ["0", "20", "200"]
PROBE_WRONG = ["36.67", "73.33", "110"]

S = 8.5


def draw(state):
    fig, ax = canvas()

    if state in ("feature", "sample"):
        x0 = CX - 2 * S - 12.0
        ytop = 74.0
        if state == "feature":
            title(ax, "X.mean(axis=0)  —  axis 0 collapses, feature mean  shape (4,)")
            face, edge = PRIMARY_FILL, PRIMARY
        else:
            title(ax, "X.mean(axis=1)  —  axis 1 collapses, sample mean  shape (4,)")
            face, edge = ORANGE_FILL, ORANGE
        styles = {(r, c): dict(face=face, edge=edge, tcol=INK, lw=2.6)
                  for r in range(4) for c in range(4)}
        gx, gy, gw, gh = grid(ax, X, x0, ytop, s=S, styles=styles, fs=12)
        label(ax, gx + gw / 2, gy + gh + 5.0, "X   shape (4, 4)", color=INK, size=15)

        if state == "feature":
            for c in range(4):
                arrow(ax, gx + c * S + S / 2, gy - 1.0, gx + c * S + S / 2, gy - 5.5, color=PRIMARY, lw=2.2)
            grid(ax, [FEATURE_MEAN], gx, gy - 6.5, s=S, fs=11,
                 styles={(0, c): dict(face="#ffffff", edge=PRIMARY, tcol=PRIMARY, lw=3.0) for c in range(4)})
            label(ax, gx + gw + 5.0, gy - 6.5 - S / 2, "shape (4,)", color=PRIMARY, size=14, ha="left")
            label(ax, CX, 14.0, "one number per feature  —  4 features survive",
                  color=INK, size=15, weight="normal")
        else:
            rx = gx + gw + 9.0
            for r in range(4):
                ycen = gy + gh - (r + 0.5) * S
                arrow(ax, gx + gw + 1.0, ycen, rx - 1.0, ycen, color=ORANGE, lw=2.2)
            grid(ax, [[v] for v in SAMPLE_MEAN], rx, gy + gh, s=S, fs=10,
                 styles={(r, 0): dict(face="#ffffff", edge=ORANGE, tcol=ORANGE, lw=3.0) for r in range(4)})
            label(ax, rx + S / 2, gy - 4.5, "shape (4,)", color=ORANGE, size=14)
            label(ax, CX, 14.0, "mm and g averaged together  —  same (4,), meaningless value",
                  color=INK, size=15, weight="normal")
    else:
        title(ax, "square probe: first column is all 0, so the right axis must start with 0")
        x0 = CX - 1.5 * S - 20.0
        ytop = 70.0
        styles = {(r, 0): dict(face=FAINT, edge=INK, tcol=MUTED, lw=2.0) for r in range(3)}
        gx, gy, gw, gh = grid(ax, PROBE, x0, ytop, s=S, styles=styles, fs=13)
        label(ax, gx + gw / 2, gy + gh + 5.0, "probe   shape (3, 3)", color=INK, size=15)

        # axis 0 -> correct
        for c in range(3):
            arrow(ax, gx + c * S + S / 2, gy - 1.0, gx + c * S + S / 2, gy - 5.5, color=PRIMARY, lw=2.2)
        grid(ax, [PROBE_OK], gx, gy - 6.5, s=S, fs=12,
             styles={(0, c): dict(face=PRIMARY_FILL, edge=PRIMARY, tcol=INK, lw=3.0) for c in range(3)})
        label(ax, gx + gw + 5.0, gy - 6.5 - S / 2, "axis 0  ->  [0, 20, 200]  right",
              color=PRIMARY, size=14, ha="left")

        # axis 1 -> wrong
        rx = gx + gw + 46.0
        grid(ax, [[v] for v in PROBE_WRONG], rx, gy + gh, s=S, fs=11,
             styles={(r, 0): dict(face=ORANGE_FILL, edge=ORANGE, tcol=INK, lw=3.0) for r in range(3)})
        label(ax, rx + S / 2, gy - 4.5, "axis 1", color=ORANGE, size=14)
        label(ax, rx + S / 2, gy - 8.0, "wrong", color=ORANGE, size=13)
        label(ax, CX, 12.0, "both are (3,)  —  only the value contract separates them",
              color=INK, size=15, weight="normal")

    save(fig, OUT, state)


for s in ("feature", "sample", "probe"):
    draw(s)

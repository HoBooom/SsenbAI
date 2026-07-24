#!/usr/bin/env python3
"""split-conformal-steps (V11-32) — split conformal 네 단계.

난점: model fit과 residual quantile 학습이 서로 다른 데이터에서 일어난다는 점,
      finite-sample 보정 rank가 무엇인지 흐름에서 안 보인다.
표현: proper-train fit -> calibration residual -> corrected quantile -> test
      interval의 4단계 파이프라인. 활성 단계 PRIMARY, 나머지 FAINT. 단계별 핵심 수치.
출처: split conformal prediction 표준 finite-sample quantile. 실습 셀 측정값.
결정론: n=90, alpha=0.10, k=ceil((90+1)*0.9)=82(index 81), q=58.887,
        coverage=0.867, mean width=117.775. 모두 하드코딩.

실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python split-conformal-steps.py
"""
from pathlib import Path

from tableframe import (CANVAS, FAINT, INK, MUTED, PRIMARY, PRIMARY_FILL,
                        arrow, box, canvas, note, save, table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "split-conformal-steps"

STEPS = [
    ("step-1-fit", "1. fit\nmodel", "proper train", "fitted model"),
    ("step-2-residual", "2. abs\nresidual", "calibration n=90", "|y - yhat|"),
    ("step-3-quantile", "3. corrected\nquantile", "sorted residuals", "rank 82/90  q=58.887"),
    ("step-4-interval", "4. test\ninterval", "test prediction", "cov=0.867 w=117.775"),
]

# 활성 단계별 강조할 핵심 수치 문자열
KEYNUM = {
    "step-1-fit": ["proper train only", "RF regressor", "no calib leak"],
    "step-2-residual": ["n = 90 rows", "res = |y - yhat|", "conformity score"],
    "step-3-quantile": ["alpha = 0.10", "k = ceil(91*0.9)=82", "idx 81 q=58.887"],
    "step-4-interval": ["pred +/- 58.887", "coverage = 0.867", "width = 117.775"],
}

BX_W, BX_H = 18.0, 17.0
BX_Y = 52.0
XS = [4.0, 26.0, 48.0, 70.0]


def render(active):
    fig, ax = canvas()
    idx = [s[0] for s in STEPS].index(active)
    title(ax, "split conformal: " + active + " highlighted", y=93.0, size=17)
    note(ax, 50, 85.5,
         "model fit and residual quantile are learned on different data",
         color=MUTED, size=12.5, ha="center")

    for i, (sid, label, data, out) in enumerate(STEPS):
        on = (i == idx)
        face = PRIMARY_FILL if on else CANVAS
        edge = PRIMARY if on else FAINT
        tcol = PRIMARY if on else MUTED
        box(ax, XS[i], BX_Y, BX_W, BX_H, label, face=face, edge=edge, tcol=tcol,
            fs=13.5)
        note(ax, XS[i] + BX_W / 2, BX_Y - 3.2, data,
             color=INK if on else MUTED, size=10.5, ha="center")
        if i < 3:
            arrow(ax, (XS[i] + BX_W, BX_Y + BX_H / 2),
                  (XS[i + 1], BX_Y + BX_H / 2),
                  color=PRIMARY if i < idx else FAINT, lw=2.4)

    # 파이프라인 표 (좌하단, 활성 단계 강조)
    header = ["step", "data used", "output"]
    rows = [
        ["1 fit", "proper train", "fitted model"],
        ["2 residual", "calibration n=90", "abs residuals"],
        ["3 quantile", "sorted residuals", "rank 82/90 q=58.887"],
        ["4 interval", "test prediction", "cov 0.867 w 117.775"],
    ]
    style = {}
    for cc in range(3):
        style[(idx, cc)] = (PRIMARY_FILL, PRIMARY, PRIMARY, "bold")
    table(ax, 5.0, 38.0, header, rows, col_w=[13, 20, 22], row_h=4.6, fs=11,
          cell_style=style, label="pipeline (active step highlighted)")

    # 활성 단계 핵심 수치 패널 (우하단)
    box(ax, 64.0, 13.0, 32.0, 24.0, "", face="#f2f4f7", edge=PRIMARY, lw=2.2)
    note(ax, 66.5, 33.0, "active: " + active, color=PRIMARY, size=12.5, ha="left")
    for j, ln in enumerate(KEYNUM[active]):
        note(ax, 66.5, 28.0 - j * 5.0, "- " + ln, color=INK, size=11.5,
             ha="left", family="DejaVu Sans Mono")

    note(ax, 50, 5.0,
         "fit on proper train; quantile on calibration; apply once on test",
         color=INK, size=13.5, ha="center")
    save(fig, OUT, active)


for sid, *_ in STEPS:
    render(sid)

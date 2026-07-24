#!/usr/bin/env python3
"""missing-meaning-branches — 같은 <NA>도 생긴 까닭이 다르면 처리도 다르다 (섹션 missing-values).

난점: 화면에 똑같이 찍히는 <NA> 한 칸이 네 가지 서로 다른 사정을 감추고 있다는 것.
      "무엇으로 채울까"가 아니라 "이 행을 어떤 질문에 쓸 수 있나"로 질문이 바뀌는 지점.
표현: 중앙의 <NA> 한 칸 -> 원인 4갈래 -> 처리 4갈래의 박스-화살표 분기 도식
      (programming-data-track §6 "파이프라인·구조" 매핑). 상태마다 한 갈래만 진하게.

상태: not-collected / not-applicable / not-identifiable / not-yet (원인 4종 전환).

측정 근거: 7.1 본문 결측 원인 표 + Online Retail II 8행 중 Customer ID 결측 2행.
실행: tools/viz/.venv/bin/python missing-meaning-branches.py
"""
from pathlib import Path

from tableframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL,
                        PRIMARY, PRIMARY_FILL, SANS, arrow, box, canvas, note,
                        save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "missing-meaning-branches"

# (state, 원인, 예시, 처리)
BRANCH = [
    ("not-collected", "not collected", "payment lost in transit", "keep row + flag"),
    ("not-applicable", "not applicable", "no coupon was used", "own category"),
    ("not-identifiable", "not identifiable", "guest sale, no Customer ID", "out of customer table"),
    ("not-yet", "not yet happened", "churn date unknown at cutoff", "keep as of cutoff"),
]
WRONG = {
    "not-collected": "wrong move:  fillna(0)   ->  a real amount becomes zero",
    "not-applicable": "wrong move:  dropna()   ->  a valid order disappears",
    "not-identifiable": "wrong move:  fillna(0) ->  a customer id that is not a customer",
    "not-yet": "wrong move:  fill with mean date  ->  a future that already happened",
}

YS = [74.0, 58.0, 42.0, 26.0]
BH = 11.0
NA_X, NA_Y, NA_W, NA_H = 6.0, 44.0, 13.0, 12.0
CX, CW = 30.0, 27.0     # cause box
HX, HW = 68.0, 26.0     # handling box


def draw(state):
    fig, ax = canvas()
    title(ax, "one  <NA>   ->   four reasons   ->   four handlings")

    active = [b[0] for b in BRANCH].index(state)

    box(ax, NA_X, NA_Y, NA_W, NA_H, "<NA>", face=PRIMARY_FILL, edge=PRIMARY,
        tcol=PRIMARY, fs=22, lw=3.0, family=MONO)
    note(ax, NA_X + NA_W / 2, NA_Y - 4.5, "Customer ID", color=MUTED, size=13,
         ha="center", family=MONO)

    for i, (sid, cause, example, handling) in enumerate(BRANCH):
        on = i == active
        y = YS[i]
        edge = PRIMARY if on else FAINT
        tcol = INK if on else FAINT
        face = PRIMARY_FILL if on else CANVAS
        lw = 3.0 if on else 1.6

        arrow(ax, (NA_X + NA_W, NA_Y + NA_H / 2), (CX, y + BH / 2),
              color=PRIMARY if on else FAINT, lw=3.0 if on else 1.4)
        box(ax, CX, y, CW, BH, cause, face=face, edge=edge, tcol=tcol,
            fs=15, lw=lw, family=MONO)
        if on:
            note(ax, CX + CW / 2, y - 3.4, example, color=MUTED, size=12.5,
                 ha="center", family=SANS, weight="normal")

        arrow(ax, (CX + CW, y + BH / 2), (HX, y + BH / 2),
              color=ORANGE if on else FAINT, lw=3.0 if on else 1.4)
        box(ax, HX, y, HW, BH, handling,
            face=ORANGE_FILL if on else CANVAS,
            edge=ORANGE if on else FAINT,
            tcol=INK if on else FAINT, fs=14, lw=lw, family=MONO)

    note(ax, 50.0, 15.0, WRONG[state], color=ORANGE, size=14.5, ha="center", family=MONO)
    note(ax, 50.0, 9.0,
         "the symbol is identical  ->  ask why it is empty, not what to put in it",
         color=INK, size=14, ha="center")
    save(fig, OUT, state)


for b in BRANCH:
    draw(b[0])

#!/usr/bin/env python3
"""same-accuracy-two-failures (V11-2) — 같은 accuracy, 다른 실패.

난점: accuracy 하나만 보면 class imbalance 상황에서 "아무도 못 잡는" 모델을
      좋은 모델로 오해한다.
표현: N=1000, accuracy=0.95로 고정한 두 confusion matrix(prevalence 50% vs 5%).
      두 행렬을 나란히 두고 활성 상태를 강조, 나머지는 dim.
출처: scikit-learn classification metrics guide. 정수 confusion count.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en) 두 번째 인자로 보존.

실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python same-accuracy-two-failures.py
"""
from pathlib import Path

from tableframe import (CANVAS, FAINT, INK, MUTED, PRIMARY, PRIMARY_FILL, L,
                        canvas, note, save, table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "same-accuracy-two-failures"

# 고정 confusion count (tn, fp, fn, tp)
BALANCED = dict(tn=475, fp=25, fn=25, tp=475, prev="50%", prec="0.950", rec="0.950")
RARE = dict(tn=950, fp=0, fn=50, tp=0, prev="5%", prec="0.000", rec="0.000")

MX_HEADER = ["", L("예측 0", "pred 0"), L("예측 1", "pred 1")]


def matrix_rows(d):
    return [[L("실제 0", "act 0"), str(d["tn"]), str(d["fp"])],
            [L("실제 1", "act 1"), str(d["fn"]), str(d["tp"])]]


def render(state):
    fig, ax = canvas()
    active_left = state == "balanced"
    title(ax, L("같은 정확도(accuracy) 0.95, 반대의 재현율(recall) (N = 1000)",
                "same accuracy 0.95, opposite recall (N = 1000)"), y=93.0, size=17)
    note(ax, 50, 85.5, L("고정: N = 1000, 정확도 = 0.95",
                         "fixed: N = 1000, accuracy = 0.95"),
         color=MUTED, size=13, ha="center")

    # 왼쪽: balanced, 오른쪽: rare
    note(ax, 21, 78, L("균형  유병률 50%", "balanced  prevalence 50%"),
         color=PRIMARY if active_left else MUTED, size=14, ha="center")
    note(ax, 71, 78, L("희귀  유병률 5% (전부 음성)",
                       "rare  prevalence 5% (all-negative)"),
         color=PRIMARY if not active_left else MUTED, size=14, ha="center")

    # balanced 행렬
    lstyle = {}
    if active_left:
        lstyle = {(1, 1): (PRIMARY_FILL, PRIMARY, PRIMARY, "bold")}  # tp
    table(ax, 8.0, 72.0, MX_HEADER, matrix_rows(BALANCED), col_w=[12, 12, 12],
          row_h=7.0, fs=14, cell_style=lstyle, dim=not active_left)

    # rare 행렬
    rstyle = {}
    if not active_left:
        rstyle = {(1, 1): (PRIMARY_FILL, PRIMARY, PRIMARY, "bold")}  # tp=0
    table(ax, 58.0, 72.0, MX_HEADER, matrix_rows(RARE), col_w=[12, 12, 12],
          row_h=7.0, fs=14, cell_style=rstyle, dim=active_left)

    # 대조표
    header = [L("시나리오", "scenario"), L("유병률", "prev"), L("정밀도", "precision"),
              L("재현율", "recall"), L("정확도", "accuracy")]
    rows = [
        [L("균형", "balanced"), BALANCED["prev"], BALANCED["prec"],
         BALANCED["rec"], "0.950"],
        [L("희귀 5%", "rare 5%"), RARE["prev"], RARE["prec"], RARE["rec"], "0.950"],
    ]
    ar = 0 if active_left else 1
    style = {}
    for c in range(5):
        style[(ar, c)] = (PRIMARY_FILL, PRIMARY, PRIMARY, "bold")
    # recall 열 대비를 항상 강조(놓친 실패)
    style[(1, 3)] = (FAINT, INK, INK, "bold")
    if not active_left:
        style[(1, 3)] = (PRIMARY_FILL, PRIMARY, PRIMARY, "bold")
    table(ax, 16.0, 34.0, header, rows, col_w=[20, 12, 16, 14, 16], row_h=6.0,
          fs=13, cell_style=style,
          label=L("유병률 / 정밀도 / 재현율 / 정확도",
                  "prevalence / precision / recall / accuracy"))

    msg = L("균형 모델은 절반을 잡지만 희귀 모델은 하나도 못 잡습니다 — 같은 정확도가 재현율 0을 가립니다",
            "balanced model catches half; rare-case model catches none — "
            "same accuracy hides recall = 0")
    note(ax, 50, 5.0, msg, color=INK, size=13, ha="center")
    save(fig, OUT, state)


for name in ("balanced", "rare"):
    render(name)

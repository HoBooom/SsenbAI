#!/usr/bin/env python3
"""pipeline-fit-boundary (V11-24) — pipeline search의 fit 경계.

난점: imputer/scaler/selector 같은 전처리 parameter도 학습 대상이라 반드시 inner
      fold train에서만 fit해야 한다. 전체 데이터에서 먼저 하면 누수가 생긴다.
표현: imputer->scaler->selector->model 4단계 상자 + 행 범위 막대. fold-a/fold-b에서
      fit 범위(train)와 val 범위가 다르며 val은 어떤 fit에도 들어가지 않는다.
출처: scikit-learn Pipeline / GridSearchCV documentation. 행 배정 고정.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en) 두 번째 인자로 보존.

실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python pipeline-fit-boundary.py
"""
from pathlib import Path

from matplotlib.patches import Rectangle

from tableframe import (FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                        PRIMARY_FILL, L, arrow, box, canvas, note, save, table,
                        title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "pipeline-fit-boundary"

STAGES = ["imputer", "scaler", "selector", "model"]

# 12개 행. fold별 fit(train) 행 범위와 val 행 범위(1-indexed inclusive)
FOLDS = {
    "fold-a": {"fit": (1, 8), "val": (9, 12), "C": "0.1"},
    "fold-b": {"fit": (5, 12), "val": (1, 4), "C": "10.0"},
}
N_ROWS = 12


def render(state):
    d = FOLDS[state]
    fig, ax = canvas()
    title(ax, L("파이프라인은 inner train에서만 다시 fit되고, validation은 어떤 fit에도 들어가지 않습니다",
                "pipeline re-fit on inner-train only; validation never enters a fit"),
          y=93.0, size=16)
    note(ax, 50, 85.8, L("inner fold = %s · 후보 C = %s",
                          "inner fold = %s,  candidate C = %s") % (state, d["C"]),
         color=MUTED, size=13, ha="center")

    # 4단계 상자 + 화살표
    bw, bh = 15.0, 11.0
    xs = [8.0, 30.0, 52.0, 74.0]
    by = 66.0
    for i, name in enumerate(STAGES):
        box(ax, xs[i], by, bw, bh, name, face=PRIMARY_FILL, edge=PRIMARY,
            tcol=PRIMARY, fs=13)
        note(ax, xs[i] + bw / 2, by - 3.2, "fit", color=PRIMARY, size=11,
             ha="center")
        if i < 3:
            arrow(ax, (xs[i] + bw, by + bh / 2), (xs[i + 1], by + bh / 2),
                  color=INK, lw=2.4)
    note(ax, 50, 58.0, L("네 단계 모두 같은 inner train 행에서 fit됩니다",
                         "all four stages are fit on the SAME inner-train rows"),
         color=INK, size=12.5, ha="center")

    # 행 범위 막대
    bar_x0 = 12.0
    bar_w = 76.0
    bar_y = 42.0
    bar_h = 8.0
    cellw = bar_w / N_ROWS
    fit_lo, fit_hi = d["fit"]
    val_lo, val_hi = d["val"]
    for r in range(1, N_ROWS + 1):
        x = bar_x0 + (r - 1) * cellw
        if fit_lo <= r <= fit_hi:
            face, edge, tcol = PRIMARY_FILL, PRIMARY, PRIMARY
        else:
            face, edge, tcol = FAINT, MUTED, MUTED
        ax.add_patch(Rectangle((x, bar_y), cellw, bar_h, facecolor=face,
                               edgecolor=edge, linewidth=1.8, zorder=3,
                               joinstyle="miter"))
        ax.text(x + cellw / 2, bar_y + bar_h / 2, f"r{r}", ha="center",
                va="center", fontsize=10, color=tcol,
                fontfamily=MONO, fontweight="bold", zorder=4)

    # 범위 라벨
    fit_cx = bar_x0 + ((fit_lo - 1) + fit_hi) / 2 * cellw
    val_cx = bar_x0 + ((val_lo - 1) + val_hi) / 2 * cellw
    note(ax, fit_cx, bar_y + bar_h + 3.0,
         L("fit 범위: 행 %d-%d", "fit scope: rows %d-%d") % (fit_lo, fit_hi),
         color=PRIMARY, size=12,
         ha="center")
    note(ax, val_cx, bar_y - 3.4,
         L("val 행 %d-%d (fit에 절대 안 들어감)", "val rows %d-%d (never fit)")
         % (val_lo, val_hi), color=MUTED, size=11.5,
         ha="center")

    # 표: 단계별 fit 행 범위
    header = [L("단계", "stage"), L("fit 행", "fit rows"),
              L("val 통계를 봄?", "sees val stats?")]
    rows = [[s, f"{fit_lo}-{fit_hi}", L("아니오", "no")] for s in STAGES]
    table(ax, 26.0, 30.0, header, rows, col_w=[16, 16, 18], row_h=4.4, fs=11.5,
          label=L("모든 단계가 inner train 행만으로 fit",
                  "every stage fit on inner-train rows only"))

    note(ax, 50, 3.4,
         L("모든 전처리 parameter는 inner train 안에서 학습됩니다",
           "every preprocessing param is learned inside the inner train"),
         color=INK, size=13, ha="center")
    save(fig, OUT, state)


for name in ("fold-a", "fold-b"):
    render(name)

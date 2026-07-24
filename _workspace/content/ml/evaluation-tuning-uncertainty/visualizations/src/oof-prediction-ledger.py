#!/usr/bin/env python3
"""oof-prediction-ledger (V11-35) — out-of-fold 예측 ledger.

난점: fold score만 저장하면 threshold·slice·calibration을 다르게 재계산하기 어렵다.
      각 행의 row ID·fold ID·y_true·score·model ID를 남긴 out-of-fold 예측을 중심
      artifact로 두어야 감사 가능한 비교가 된다.
표현: fold models -> validation predictions -> row-keyed ledger -> metric/slice report의
      4단 데이터 계보 체인. 활성 단계에 따라 아래에 fold 모델·ledger 표·report를 보여준다.
출처: cross-validation out-of-fold evaluation 원칙. ledger 예시 행·report 값은 교육용 고정값.

실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python oof-prediction-ledger.py
"""
from pathlib import Path

from tableframe import (CANVAS, FAINT, INK, MUTED, ORANGE, PRIMARY,
                        PRIMARY_FILL, Rectangle, arrow, box, canvas, note, save,
                        table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "oof-prediction-ledger"

STAGES = ["fold models", "val predictions", "row ledger", "metric report"]
STAGE_STATE = {
    "fold-models": 0,
    "ledger": 2,
    "report": 3,
}

# ledger 예시 행(교육용 고정값): 각 행은 그 행을 학습하지 않은 model이 예측
LEDGER_HEADER = ["row_id", "fold_id", "y_true", "score", "model_id"]
LEDGER_ROWS = [
    ["r0007", "2", "1", "0.83", "m2"],
    ["r0012", "4", "0", "0.21", "m4"],
    ["r0034", "1", "1", "0.67", "m1"],
    ["r0051", "0", "0", "0.12", "m0"],
    ["r0088", "3", "1", "0.91", "m3"],
]

REPORT_HEADER = ["metric", "value"]
REPORT_ROWS = [
    ["n_rows", "300"],
    ["avg_precision", "0.88"],
    ["brier", "0.11"],
    ["worst_slice", "0.72"],
]


def draw_chain(ax, active):
    sx, sw, sh, gap = 6.0, 20.0, 8.0, 3.5
    y = 74.0
    centers = []
    for i, name in enumerate(STAGES):
        x = sx + i * (sw + gap)
        on = i == active
        face = PRIMARY_FILL if on else CANVAS
        edge = PRIMARY if on else FAINT
        tcol = PRIMARY if on else MUTED
        ax.add_patch(Rectangle((x, y), sw, sh, facecolor=face, edgecolor=edge,
                               linewidth=2.8 if on else 1.8, zorder=2,
                               joinstyle="miter"))
        ax.text(x + sw / 2, y + sh / 2, name, ha="center", va="center",
                fontsize=12.5, color=tcol, fontfamily="DejaVu Sans",
                fontweight="bold", zorder=3)
        centers.append((x, x + sw))
        if i > 0:
            arrow(ax, (centers[i - 1][1], y + sh / 2), (x, y + sh / 2),
                  color=INK, lw=2.4)
    return y


def render(state):
    fig, ax = canvas()
    active = STAGE_STATE[state]
    title(ax, "out-of-fold predictions become one auditable ledger", y=93.0,
          size=17)
    draw_chain(ax, active)

    if state == "fold-models":
        note(ax, 50, 63.0,
             "k fold models: each predicts only its held-out validation rows",
             color=MUTED, size=13, ha="center")
        fx, fw, fh = 8.0, 14.0, 8.0
        for k in range(5):
            x = fx + k * 17.5
            ax.add_patch(Rectangle((x, 42.0), fw, fh, facecolor=PRIMARY_FILL,
                                   edgecolor=PRIMARY, linewidth=2.4, zorder=2,
                                   joinstyle="miter"))
            ax.text(x + fw / 2, 46.0, "model m%d" % k, ha="center", va="center",
                    fontsize=11.5, color=PRIMARY, fontfamily="DejaVu Sans Mono",
                    fontweight="bold", zorder=3)
            # held-out rows 표시
            ax.add_patch(Rectangle((x, 26.0), fw, 8.0, facecolor=CANVAS,
                                   edgecolor=INK, linewidth=2.0, zorder=2,
                                   joinstyle="miter"))
            ax.text(x + fw / 2, 30.0, "fold %d" % k, ha="center", va="center",
                    fontsize=11, color=INK, fontfamily="DejaVu Sans Mono",
                    zorder=3)
            arrow(ax, (x + fw / 2, 42.0), (x + fw / 2, 34.0), color=INK, lw=2.2)
        note(ax, 50, 19.5, "predicts held-out rows", color=MUTED, size=11.5,
             ha="center")

    elif state == "ledger":
        note(ax, 50, 63.0,
             "one row per prediction, keyed by row_id and fold_id",
             color=MUTED, size=13, ha="center")
        table(ax, 20.0, 56.0, LEDGER_HEADER, LEDGER_ROWS,
              col_w=[13, 12, 12, 11, 12], row_h=5.6, fs=12.5,
              label="oof ledger (example rows)")

    else:  # report
        note(ax, 50, 63.0,
             "metrics and slices recomputed from the same ledger",
             color=MUTED, size=13, ha="center")
        table(ax, 34.0, 56.0, REPORT_HEADER, REPORT_ROWS, col_w=[24, 14],
              row_h=6.2, fs=13, label="report from ledger (illustrative)")

    note(ax, 50, 11.0,
         "no row is evaluated by a model that trained on it",
         color=ORANGE, size=12.5, ha="center")
    note(ax, 50, 5.0, "the OOF ledger is the auditable center of comparison",
         color=INK, size=14, ha="center")
    save(fig, OUT, state)


for s in ["fold-models", "ledger", "report"]:
    render(s)

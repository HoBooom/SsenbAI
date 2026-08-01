#!/usr/bin/env python3
"""automl-verification-card (V11-26) — AutoML 검증 카드.

난점: leaderboard 최고 score만 보면 재현·감사에 필요한 증거(split hash, pipeline,
      budget, artifact) 없이 승인해버린다.
표현: 필수 검증 필드 6행 체크 카드. complete-run은 모두 통과, missing-fields는 split
      hash·artifact hash 누락으로 최고점에도 승인 차단(BLOCKED) 배너.
출처: scikit-learn model selection documentation. run manifest 하드코딩.

실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python automl-verification-card.py
"""
from pathlib import Path

from matplotlib.patches import Rectangle

from tableframe import (FAINT, INK, L, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                        PRIMARY_FILL, canvas, note, save, table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "automl-verification-card"

FIELDS = [
    (L("데이터 split hash", "data split hash"), "sha 4f9c..a1",
     L("데이터 팀", "data eng")),
    (L("탐색 공간", "search space"), L("pipeline 42개", "42 pipelines"),
     L("ML 리드", "ml lead")),
    (L("시간 예산", "time budget"), L("6.0 h 상한", "6.0 h cap"),
     L("ML 리드", "ml lead")),
    (L("승자 pipeline", "winner pipeline"), "gbm + scaler", "automl"),
    ("outer score", "roc_auc 0.912", L("검수자", "reviewer")),
    ("artifact hash", "sha 8bd2..c7", "mlops"),
]
MISSING_ROWS = {0, 5}  # split hash, artifact hash


def render(state):
    complete = state == "complete-run"
    fig, ax = canvas()
    title(ax, L("최고점에도 split·pipeline·예산·artifact 증거가 필요합니다",
                "top score needs split, pipeline, budget, artifact evidence"),
          y=93.0, size=16)
    note(ax, 50, 85.6,
         L("두 상태 모두 leaderboard 1위(최고점)입니다",
           "leaderboard rank 1 in both states (highest score)"),
         color=MUTED, size=12.5, ha="center")

    header = [L("항목", "field"), L("값 / 상태", "value / status"),
              L("담당", "owner")]
    rows = []
    style = {}
    for i, (fname, val, owner) in enumerate(FIELDS):
        missing = (not complete) and (i in MISSING_ROWS)
        if missing:
            status = L("[X] 누락", "[X] MISSING")
            rows.append([fname, status, owner])
            style[(i, 1)] = (ORANGE_FILL, ORANGE, ORANGE, "bold")
            style[(i, 0)] = (ORANGE_FILL, ORANGE, ORANGE, "bold")
        else:
            status = "[OK] " + val
            rows.append([fname, status, owner])
            style[(i, 1)] = (PRIMARY_FILL, PRIMARY, PRIMARY, "bold")
    table(ax, 20.0, 76.0, header, rows, col_w=[22, 24, 14], row_h=5.8, fs=12.5,
          cell_style=style,
          label=L("필수 검증 항목", "required verification fields"))

    # 배너
    if complete:
        ax.add_patch(Rectangle((26.0, 16.0), 48.0, 9.0, facecolor=PRIMARY_FILL,
                               edgecolor=PRIMARY, linewidth=2.6, zorder=4,
                               joinstyle="miter"))
        note(ax, 50, 20.5,
             L("승인: 6개 항목 모두 검증됨", "APPROVED: all 6 fields verified"),
             color=PRIMARY, size=15, ha="center")
    else:
        ax.add_patch(Rectangle((22.0, 16.0), 56.0, 9.0, facecolor=ORANGE_FILL,
                               edgecolor=ORANGE, linewidth=2.8, zorder=4,
                               joinstyle="miter"))
        note(ax, 50, 20.5,
             L("차단: 승인 불가(항목 2개 누락)",
               "BLOCKED: cannot approve (2 fields missing)"),
             color=ORANGE, size=15, ha="center")

    note(ax, 50, 6.0,
         L("split·pipeline·예산 증거 없는 최고점은 승인할 수 없습니다",
           "top score without split/pipeline/budget evidence cannot be approved"),
         color=INK, size=13, ha="center")
    save(fig, OUT, state)


for name in ("complete-run", "missing-fields"):
    render(name)

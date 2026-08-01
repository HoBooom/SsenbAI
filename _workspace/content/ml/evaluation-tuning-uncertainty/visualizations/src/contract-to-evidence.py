#!/usr/bin/env python3
"""contract-to-evidence (V11-34) — 공통 실험 계약에서 후보 evidence로.

난점: 처음 배우는 사람은 모델 코드부터 바꾸려 하지만, 같은 snapshot·fold·metric·
      budget을 고정하지 않으면 모델 차이가 아니라 실험 차이를 비교하게 된다.
표현: 왼쪽 experiment contract(고정 조건)가 logistic·forest·boosting pipeline으로
      갈라졌다가 오른쪽 evidence table로 합쳐지는 흐름. 후보를 선택하면 그 후보의
      parameter·artifact lineage가 강조된다.
출처: scikit-learn model selection·Pipeline documentation. 값은 교육용 고정값.

실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python contract-to-evidence.py
"""
from pathlib import Path

from tableframe import (CANVAS, FAINT, INK, L, MONO, MUTED, ORANGE, PRIMARY,
                        PRIMARY_FILL, Rectangle, arrow, box, canvas, note, save,
                        table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "contract-to-evidence"

# 고정 계약(모든 후보 공유)
CONTRACT = [
    "snapshot: v3",
    "fold: k=5 seed4",
    "metric: avg_prec",
    "budget: cpu=1",
]

# 후보별 pipeline·lineage(교육용 고정값)
CANDS = ["logistic", "forest", "boosting"]
PIPE = {
    "logistic": "scaler -> logreg -> predict",
    "forest":   "impute -> forest -> predict",
    "boosting": "impute -> gbdt   -> predict",
}
LINEAGE = {
    "logistic": ("C=1.0", "logreg.pkl", "oof_logistic.parquet"),
    "forest":   ("trees=80", "forest.pkl", "oof_forest.parquet"),
    "boosting": ("lr=0.1", "boost.pkl", "oof_boosting.parquet"),
}

ROW_Y = {"logistic": 60.0, "forest": 46.0, "boosting": 32.0}


def render(state):
    fig, ax = canvas()
    title(ax, L("하나의 공유 계약이 후보로 갈라졌다가 증거로 합쳐집니다",
                "one shared contract splits to candidates, merges to evidence"),
          y=93.0, size=16)
    note(ax, 50, 86.0,
         L("고정: snapshot, fold 명세, 지표, 예산 (모든 후보 동일)",
           "fixed: snapshot, fold manifest, metric, budget (same for every candidate)"),
         color=MUTED, size=12.5, ha="center")

    # 왼쪽: experiment contract 상자
    cx, cy, cw, ch = 3.0, 34.0, 22.0, 40.0
    ax.add_patch(Rectangle((cx, cy), cw, ch, facecolor=CANVAS, edgecolor=INK,
                           linewidth=2.6, zorder=2, joinstyle="miter"))
    note(ax, cx + cw / 2, cy + ch - 4.0, L("실험", "experiment"), color=INK,
         size=13.5, ha="center")
    note(ax, cx + cw / 2, cy + ch - 8.5, L("계약", "contract"), color=INK,
         size=13.5, ha="center")
    for i, line in enumerate(CONTRACT):
        note(ax, cx + 2.0, cy + ch - 15.0 - i * 5.6, line, color=PRIMARY,
             size=12, ha="left", family=MONO)
    note(ax, cx + cw / 2, cy - 3.0, L("봉인", "locked"), color=MUTED, size=11,
         ha="center")

    # 가운데: 3개 pipeline 행
    px, pw, ph = 31.0, 30.0, 9.5
    for cand in CANDS:
        y = ROW_Y[cand]
        sel = cand == state
        face = PRIMARY_FILL if sel else CANVAS
        edge = PRIMARY if sel else FAINT
        tcol = PRIMARY if sel else MUTED
        ax.add_patch(Rectangle((px, y), pw, ph, facecolor=face, edgecolor=edge,
                               linewidth=2.8 if sel else 1.8, zorder=2,
                               joinstyle="miter"))
        note(ax, px + 1.6, y + ph - 3.0, cand, color=tcol, size=12.5, ha="left")
        note(ax, px + 1.6, y + 3.0, PIPE[cand], color=tcol if sel else FAINT,
             size=10.5, ha="left", family=MONO, weight="normal")
        # 계약 -> pipeline (split)
        arrow(ax, (cx + cw, cy + ch / 2), (px, y + ph / 2),
              color=PRIMARY if sel else FAINT, lw=2.6 if sel else 1.4)
        # pipeline -> evidence (merge)
        arrow(ax, (px + pw, y + ph / 2), (58.0, 52.0),
              color=PRIMARY if sel else FAINT, lw=2.6 if sel else 1.4)

    # 선택 후보 lineage 라인
    par, art, pred = LINEAGE[state]
    note(ax, px, 22.0, L("선택된 후보 계보:", "selected lineage:"), color=INK,
         size=12, ha="left")
    note(ax, px, 17.0,
         "params %s | artifact %s | preds %s" % (par, art, pred),
         color=PRIMARY, size=11, ha="left", family=MONO)

    # 오른쪽: evidence table (shared vs candidate)
    header = [L("항목", "field"), L("범위", "scope"), L("값", "value")]
    shared = L("공유", "shared")
    cand_s = L("후보", "cand")
    rows = [
        ["snapshot", shared, "v3"],
        ["fold", shared, "k5s4"],
        [L("지표", "metric"), shared, "avg_prec"],
        [L("예산", "budget"), shared, "cpu1"],
        ["params", cand_s, par],
        ["artifact", cand_s, art],
    ]
    style = {}
    for r in range(4):  # 공통(고정) 행
        for c in range(3):
            style[(r, c)] = (CANVAS, FAINT, MUTED, "normal")
    for r in (4, 5):    # 후보별 행 강조
        for c in range(3):
            style[(r, c)] = (PRIMARY_FILL, PRIMARY, PRIMARY, "bold")
    table(ax, 61.0, 74.0, header, rows, col_w=[13, 8, 13], row_h=5.4, fs=11.5,
          cell_style=style,
          label=L("증거: 공유 vs 후보", "evidence: shared vs candidate"))

    note(ax, 50, 10.5,
         L("공유 조건이 다른 실행은 같은 leaderboard에 올리지 않습니다",
           "runs with different shared conditions do not go on the same leaderboard"),
         color=ORANGE, size=12.5, ha="center")
    note(ax, 50, 5.0,
         L("후보를 비교하기 전에 계약을 고정하십시오",
           "fix the contract before comparing candidates"),
         color=INK, size=14, ha="center")
    save(fig, OUT, state)


for s in ["logistic", "forest", "boosting"]:
    render(s)

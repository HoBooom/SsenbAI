#!/usr/bin/env python3
"""decision-to-metric-map (V11-1) — 업무 결정에서 metric까지의 번역 지도.

난점: 처음 배우는 사람은 metric 이름부터 고르려 하지만, 실제로는 cohort·예측시점·
      action·오류 비용을 먼저 확정해야 metric이 정해진다.
표현: churn call -> cohort -> predict time -> action -> FP/FN cost -> primary metric
      의 좌->우 사각 체인. 놓침/연락 비용을 바꾸면 마지막 metric 상자가 바뀐다.
출처: UCI Iranian Churn (archive.ics.uci.edu/dataset/563). 연락 예산 100명 고정.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en) 두 번째 인자로 보존.

실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python decision-to-metric-map.py
"""
from pathlib import Path

from tableframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL,
                        PRIMARY, PRIMARY_FILL, L, arrow, box, canvas, note,
                        save, table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "decision-to-metric-map"

# 체인 앞 5개 상자(고정) — 사각형, 좌->우
CHAIN = [
    (L("이탈\n전화", "churn\ncall"), L("목표", "goal")),
    (L("cohort", "cohort"), L("누구", "who")),
    (L("예측\n시점", "predict\ntime"), L("언제", "when")),
    (L("action", "action"), L("무엇을", "do")),
]

BX_W, BX_H = 13.6, 15.0
BX_Y = 55.0
XS = [2.0, 18.6, 35.2, 51.8, 68.4, 85.0]  # 6개 상자 좌측 x

# 상태별: 비용 상자 텍스트, metric 상자 (텍스트, face, edge, tcol)
STATES = {
    "contract": {
        "title": L("계약 고정: cohort와 action을 먼저 못 박고 지표는 아직 비워 둡니다",
                   "contract: fix cohort and action first, metric is still open"),
        "cost": "cFP = ?\ncFN = ?",
        "cost_style": (CANVAS, INK, INK),
        "metric": L("주지표\n= ?", "primary\nmetric = ?"),
        "metric_style": (CANVAS, INK, INK),
        "active": None,
    },
    "recall-priority": {
        "title": L("놓침 비용↑: 이탈 고객을 놓치는 쪽이 비쌉니다 (cFN >> cFP)",
                   "recall-priority: a missed churner is costly (cFN >> cFP)"),
        "cost": "cFP = 2\ncFN = 20",
        "cost_style": (PRIMARY_FILL, PRIMARY, PRIMARY),
        "metric": L("재현율\n(가드레일)", "recall\n(guardrail)"),
        "metric_style": (PRIMARY_FILL, PRIMARY, PRIMARY),
        "active": "recall",
    },
    "precision-priority": {
        "title": L("연락 비용↑: 연락 한 건이 비쌉니다 (cFP >> cFN)",
                   "precision-priority: each contact is costly (cFP >> cFN)"),
        "cost": "cFP = 10\ncFN = 3",
        "cost_style": (ORANGE_FILL, ORANGE, ORANGE),
        "metric": L("정밀도\n/ top-k", "precision\n/ top-k"),
        "metric_style": (ORANGE_FILL, ORANGE, ORANGE),
        "active": "precision",
    },
}

# 상태별 권장 metric 대조표(모든 프레임 공통, 현재 행 강조)
TBL_HEADER = [L("시나리오", "scenario"), "cost_FP", "cost_FN",
              L("권장 주지표", "recommended metric")]
TBL_ROWS = [
    [L("계약 고정", "contract"), "?", "?", L("나중에 결정", "decide later")],
    [L("놓침 비용↑", "recall-priority"), "2", "20", L("재현율 (가드레일)", "recall (guardrail)")],
    [L("연락 비용↑", "precision-priority"), "10", "3", L("정밀도 / top-k", "precision / top-k")],
]
ROW_INDEX = {"contract": 0, "recall-priority": 1, "precision-priority": 2}


def render(state, cfg):
    fig, ax = canvas()
    title(ax, cfg["title"], y=93.0, size=16)
    note(ax, 50, 85.5, L("고정: 연락 예산 100명 · 평가 cohort 봉인",
                          "fixed: contact budget = 100 people, evaluation cohort locked"),
         color=MUTED, size=13, ha="center")

    # 앞 4개 고정 상자 + 화살표
    for i, (txt, cap) in enumerate(CHAIN):
        box(ax, XS[i], BX_Y, BX_W, BX_H, txt, face=CANVAS, edge=INK, tcol=INK, fs=14)
        note(ax, XS[i] + BX_W / 2, BX_Y - 3.2, cap, color=MUTED, size=11, ha="center")
        arrow(ax, (XS[i] + BX_W, BX_Y + BX_H / 2),
              (XS[i + 1], BX_Y + BX_H / 2), color=INK, lw=2.4)

    # 5번째: FP/FN cost 상자
    cf, ce, ct = cfg["cost_style"]
    box(ax, XS[4], BX_Y, BX_W, BX_H, cfg["cost"], face=cf, edge=ce, tcol=ct,
        fs=14, family=MONO)
    note(ax, XS[4] + BX_W / 2, BX_Y - 3.2, L("오류 비용", "cost"), color=MUTED, size=11,
         ha="center")
    arrow(ax, (XS[4] + BX_W, BX_Y + BX_H / 2),
          (XS[5], BX_Y + BX_H / 2), color=INK, lw=2.4)

    # 6번째: primary metric 상자
    mf, me, mt = cfg["metric_style"]
    box(ax, XS[5], BX_Y, BX_W, BX_H, cfg["metric"], face=mf, edge=me, tcol=mt, fs=14)
    note(ax, XS[5] + BX_W / 2, BX_Y - 3.2, L("지표", "metric"), color=MUTED, size=11,
         ha="center")

    # 대조표
    style = {}
    r = ROW_INDEX[state]
    hl = (PRIMARY_FILL, PRIMARY, PRIMARY, "bold") if cfg["active"] == "recall" else \
         (ORANGE_FILL, ORANGE, ORANGE, "bold") if cfg["active"] == "precision" else \
         (FAINT, INK, INK, "bold")
    for c in range(4):
        style[(r, c)] = hl
    table(ax, 12.0, 40.0, TBL_HEADER, TBL_ROWS, col_w=[24, 12, 12, 28], row_h=5.6,
          fs=13, cell_style=style, label=L("오류 비용 -> 권장 주지표", "cost -> recommended metric"))

    note(ax, 50, 5.0,
         L("지표 이름보다 action과 오류 비용이 먼저 정해집니다",
           "action and error cost are decided before the metric name"),
         color=INK, size=14, ha="center")
    save(fig, OUT, state)


for name, cfg in STATES.items():
    render(name, cfg)

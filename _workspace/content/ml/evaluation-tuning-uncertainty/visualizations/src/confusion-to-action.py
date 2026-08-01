#!/usr/bin/env python3
"""confusion-to-action (V11-6) — confusion matrix에서 업무 action으로.

난점: TN·FP·FN·TP를 추상 약어로만 외우면 같은 "오분류"라도 어느 팀에
      어떤 비용을 발생시키는지 연결하지 못한다.
표현: 양성=30일 이탈로 고정한 2x2 confusion matrix(고정 count TN=60 FP=12
      FN=8 TP=20). 상태마다 한 칸을 강조하고 그 칸의 action·비용·owner를
      캡션으로 보여준다. 좋은 칸(TP·TN)은 PRIMARY, 오류 칸(FP·FN)은 ORANGE.
출처: UCI Iranian Churn. 고정 count·비용표(결정론).

실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python confusion-to-action.py
"""
from pathlib import Path

from tableframe import (CANVAS, INK, L, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                        PRIMARY_FILL, box, canvas, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "confusion-to-action"

# 고정 count (positive = 30-day churn)
COUNT = {"TN": 60, "FP": 12, "FN": 8, "TP": 20}

# 셀 좌하단 좌표 (x, y, w, h)
CELL = {
    "TN": (32, 46, 25, 18),  # actual 0 loyal, pred 0 skip
    "FP": (57, 46, 25, 18),  # actual 0 loyal, pred 1 contact
    "FN": (32, 28, 25, 18),  # actual 1 churn, pred 0 skip
    "TP": (57, 28, 25, 18),  # actual 1 churn, pred 1 contact
}

# 상태별: (강조 셀, good?)  good=True -> PRIMARY, False -> ORANGE
STATE = {
    "tp": ("TP", True),
    "fp": ("FP", False),
    "fn": ("FN", False),
    "tn": ("TN", True),
}

CAPTION = {
    "tp": L("TP  실제 이탈 & 연락함  ->  이탈 방지 성공 : 매출 유지   (담당: 리텐션 팀)",
            "TP  actual churn & contacted  ->  retention save : revenue kept   (owner: retention team)"),
    "fp": L("FP  유지 고객 & 연락함  ->  연락 비용 낭비   (담당: 마케팅 팀)",
            "FP  loyal & contacted  ->  wasted contact cost   (owner: marketing team)"),
    "fn": L("FN  실제 이탈 & 놓침  ->  매출 손실   (담당: 아무도 경보받지 못함)",
            "FN  actual churn & missed  ->  lost revenue   (owner: none alerted)"),
    "tn": L("TN  유지 고객 & 건너뜀  ->  올바른 무대응   (정상)",
            "TN  loyal & skipped  ->  correct no-action   (ok)"),
}


def render(state):
    fig, ax = canvas()
    focus, good = STATE[state]
    hi_face = PRIMARY_FILL if good else ORANGE_FILL
    hi_edge = PRIMARY if good else ORANGE
    hi_txt = PRIMARY if good else ORANGE

    title(ax, L("혼동행렬 -> 업무 action", "Confusion matrix -> business action"),
          y=93.0, size=18)
    note(ax, 50, 85.5,
         L("양성 = 30일 이탈   (개수 고정, 30일 지평)",
           "positive = 30-day churn   (fixed counts, 30-day horizon)"),
         color=MUTED, size=13, ha="center")

    # 열 헤더
    note(ax, 44.5, 68.0, L("예측 0 : 건너뜀", "pred 0 : skip"), color=INK,
         size=13, ha="center")
    note(ax, 69.5, 68.0, L("예측 1 : 연락", "pred 1 : contact"), color=INK,
         size=13, ha="center")
    # 행 라벨
    note(ax, 30.0, 55.0, L("실제 0 : 유지", "actual 0 : loyal"), color=INK,
         size=13, ha="right")
    note(ax, 30.0, 37.0, L("실제 1 : 이탈", "actual 1 : churn"), color=INK,
         size=13, ha="right")

    # 네 칸
    for name, (x, y, w, h) in CELL.items():
        is_focus = name == focus
        face = hi_face if is_focus else CANVAS
        edge = hi_edge if is_focus else INK
        tcol = hi_txt if is_focus else INK
        lw = 3.4 if is_focus else 2.2
        box(ax, x, y, w, h, f"{name}\n{COUNT[name]}",
            face=face, edge=edge, tcol=tcol, fs=20, lw=lw)

    # 캡션 (강조 색)
    box(ax, 8, 12, 84, 9, CAPTION[state],
        face=hi_face, edge=hi_edge, tcol=INK, fs=12.5, lw=2.6)

    note(ax, 50, 5.5,
         L("같은 오분류라도 FP와 FN은 서로 다른 팀과 비용을 때립니다.",
           "Same misclassification, but FP and FN hit different teams and costs."),
         color=INK, size=13, ha="center")
    save(fig, OUT, state)


for name in ("tp", "fp", "fn", "tn"):
    render(name)

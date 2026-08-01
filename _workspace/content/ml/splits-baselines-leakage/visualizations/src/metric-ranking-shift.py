#!/usr/bin/env python3
"""metric-ranking-shift — 지표에 따라 후보 순위가 바뀐다 (section: baseline-models).

상태: by-accuracy / by-f1 / by-cost.
작은 리더보드: 3행(Dummy, Rule, Model) x 3지표열(accuracy, F1, cost). 예측·정답 고정,
정렬 지표만 바뀐다. accuracy #1이 F1·cost #1이 아닐 수 있음을 보인다.

고정 표(가정한 혼동행렬 유래값, 문서화):
  Dummy: acc 0.63, F1 0.00, cost 92
  Rule:  acc 0.72, F1 0.55, cost 60
  Model: acc 0.70, F1 0.66, cost 48
정렬 결과:
  by-accuracy: Rule(0.72) > Model(0.70) > Dummy(0.63)  -> #1 Rule
  by-f1:       Model(0.66) > Rule(0.55) > Dummy(0.00)  -> #1 Model
  by-cost(낮을수록↑): Model(48) < Rule(60) < Dummy(92) -> #1 Model

디자인: tools/viz/DESIGN.md — 각진·고대비·정사각·볼드·중앙정렬.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en)의 두 번째 인자로 보존하며
VIZ_LANG=en으로 재실행하면 영어 자산이 나온다.
16x9 데이터좌표 = 1280x720 고정.
실행: .venv/bin/python metric-ranking-shift.py → ../frames/metric-ranking-shift/{state}.webp
"""
from pathlib import Path

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L, use_korean_font  # noqa: E402

use_korean_font()
plt.rcParams["axes.unicode_minus"] = False

CANVAS = "#ffffff"
INK = "#37352f"
PRIMARY = "#2a6fdb"; PRIMARY_FILL = "#e3ecfb"
ORANGE = "#e07b16"; ORANGE_FILL = "#f8e8d4"
MUTED = "#787774"; FAINT = "#D3D1CB"

OUT = Path(__file__).resolve().parent.parent / "frames" / "metric-ranking-shift"

# 고정 값 (acc·F1 높을수록 좋음, cost 낮을수록 좋음)
ROWS = {
    "Dummy": dict(acc=0.63, f1=0.00, cost=92),
    "Rule":  dict(acc=0.72, f1=0.55, cost=60),
    "Model": dict(acc=0.70, f1=0.66, cost=48),
}
METRICS = ["acc", "f1", "cost"]
HEAD = {"acc": L("정확도(accuracy)", "accuracy"), "f1": "F1",
        "cost": L("비용 ($)", "cost ($)")}
# 행 이름 표기 (정렬 키는 ROWS 키를 그대로 사용)
DISPLAY = {"Dummy": "Dummy", "Rule": L("규칙", "Rule"), "Model": L("모델", "Model")}
STATE_COL = {"by-accuracy": "acc", "by-f1": "f1", "by-cost": "cost"}


def sort_order(metric):
    names = list(ROWS.keys())
    if metric == "cost":
        return sorted(names, key=lambda n: ROWS[n]["cost"])         # 낮을수록 상위
    return sorted(names, key=lambda n: ROWS[n][metric], reverse=True)  # 높을수록 상위


def fmt(metric, v):
    return "%d" % v if metric == "cost" else "%.2f" % v


# 표 기하: 이름열 + 3지표열
COL_X = {"name": 2.2, "acc": 6.4, "f1": 9.2, "cost": 12.0}
COL_W = 2.6
NAME_W = 4.0
ROW_H = 1.15
TOP_Y = 5.15          # 첫 데이터행 하단 y
HEAD_Y = 6.7          # 헤더 텍스트 중심


def render(state):
    active = STATE_COL[state]
    order = sort_order(active)
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 16); ax.set_ylim(0, 9); ax.axis("off")

    ax.text(8, 8.35, L("지표에 따라 순위가 바뀝니다", "ranking shifts with the metric"),
            ha="center", va="center",
            fontsize=25, color=INK, fontweight="bold")
    ax.text(8, 7.7, L("같은 예측을 다른 열로 정렬했습니다",
                      "same predictions, sorted by different columns"), ha="center",
            va="center", fontsize=14, color=MUTED, fontweight="bold")

    # 헤더행
    ax.text(COL_X["name"], HEAD_Y, L("후보 모델", "candidate"), ha="left", va="center",
            fontsize=15, color=MUTED, fontweight="bold")
    for m in METRICS:
        is_act = (m == active)
        cx = COL_X[m] + COL_W / 2
        if is_act:
            ax.add_patch(Rectangle((COL_X[m], HEAD_Y - 0.28), COL_W,
                                   0.56, facecolor=PRIMARY, edgecolor=PRIMARY,
                                   linewidth=2.0, zorder=1, joinstyle="miter"))
            ax.text(cx, HEAD_Y + 0.02, HEAD[m], ha="center", va="center",
                    fontsize=15, color=CANVAS, fontweight="bold")
        else:
            ax.text(cx, HEAD_Y + 0.04, HEAD[m], ha="center", va="center",
                    fontsize=15, color=MUTED, fontweight="bold")
    # 정렬 방향 힌트
    arrow = (L("낮을수록 좋음", "lower is better") if active == "cost"
             else L("높을수록 좋음", "higher is better"))
    ax.text(COL_X[active] + COL_W / 2, HEAD_Y + 0.75, L("정렬 v", "sort v"), ha="center",
            va="center", fontsize=12, color=PRIMARY, fontweight="bold")

    # 데이터행 (정렬 순서)
    for rank, name in enumerate(order):
        y = TOP_Y - rank * ROW_H
        is_top = (rank == 0)
        row = ROWS[name]
        # 순위 뱃지
        ax.text(COL_X["name"] - 0.55, y + ROW_H / 2, "%d" % (rank + 1), ha="center",
                va="center", fontsize=15,
                color=PRIMARY if is_top else MUTED, fontweight="bold")
        # 이름 셀
        nedge = PRIMARY if is_top else FAINT
        nface = PRIMARY_FILL if is_top else CANVAS
        ax.add_patch(Rectangle((COL_X["name"], y), NAME_W, ROW_H, facecolor=nface,
                               edgecolor=nedge, linewidth=2.6 if is_top else 2.0,
                               zorder=2, joinstyle="miter"))
        ax.text(COL_X["name"] + 0.35, y + ROW_H / 2, DISPLAY[name], ha="left", va="center",
                fontsize=18, color=PRIMARY if is_top else INK, fontweight="bold")

        # 지표 셀들
        for m in METRICS:
            cx = COL_X[m] + COL_W / 2
            mark_top = is_top and (m == active)
            if mark_top:
                ax.add_patch(Rectangle((COL_X[m], y), COL_W, ROW_H,
                                       facecolor=PRIMARY_FILL, edgecolor=PRIMARY,
                                       linewidth=3.0, zorder=2, joinstyle="miter"))
                tcol = PRIMARY
            else:
                ax.add_patch(Rectangle((COL_X[m], y), COL_W, ROW_H,
                                       facecolor=CANVAS, edgecolor=FAINT,
                                       linewidth=1.6, zorder=2, joinstyle="miter"))
                tcol = INK if m == active else MUTED
            ax.text(cx, y + ROW_H / 2, fmt(m, row[m]), ha="center", va="center",
                    fontsize=18, color=tcol, fontweight="bold")

    # #1 캡션
    ax.text(8, 1.35, L("%s 기준 #1: %s", "#1 by %s: %s")
            % (HEAD[active], DISPLAY[order[0]]), ha="center",
            va="center", fontsize=18, color=PRIMARY, fontweight="bold")
    ax.text(8, 0.7, arrow, ha="center", va="center", fontsize=13, color=MUTED,
            fontweight="bold")

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", dpi=100, facecolor=CANVAS)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    for s in ["by-accuracy", "by-f1", "by-cost"]:
        render(s)

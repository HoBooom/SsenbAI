#!/usr/bin/env python3
"""score-to-roc-pr — score 정렬에서 ROC·PR 점으로 (V11-11, 섹션 roc-pr-lift).

난점: threshold 하나가 ROC의 점 하나와 PR의 점 하나를 동시에 만든다는 사실,
      그리고 그 두 점이 서로 다르게 움직인다는 사실을 처음에는 연결하지 못한다.
표현: score 내림차순 10건 스트립 + 세로 threshold 선(왼쪽=양성 예측), ROC(FPR,TPR)와
      PR(recall,precision) 미니 패널에 현재 점을 강조, 하단에 세 상태 count·좌표 표.
출처: scikit-learn ROC·precision-recall guides.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en) 두 번째 인자로 보존.

고정 fixture(score desc, label): .95+ .88+ .80- .72+ .65- .55+ .44- .33- .22- .10-
  (양성 4, 음성 6). 임계값별 counts는 fixture에서 직접 세어 검증·하드코딩.

상태: high-t(t=0.85, top2) / mid-t(t=0.60, top5, 기본) / low-t(t=0.40, top7).
실행: tools/viz/.venv/bin/python score-to-roc-pr.py
"""
from tableframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL,
                        PRIMARY, PRIMARY_FILL, SANS, L, Path, Rectangle, canvas,
                        note, save, table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "score-to-roc-pr"

# fixture: (score, label) score desc
SCORES = [0.95, 0.88, 0.80, 0.72, 0.65, 0.55, 0.44, 0.33, 0.22, 0.10]
LABELS = [1, 1, 0, 1, 0, 1, 0, 0, 0, 0]

# 전체 ROC·PR 곡선 점(k=1..10) — 배경 곡선용
ROC_CURVE = [(0.0, 0.0), (0.0, 0.25), (0.0, 0.5), (0.167, 0.5), (0.167, 0.75),
             (0.333, 0.75), (0.333, 1.0), (0.5, 1.0), (0.667, 1.0),
             (0.833, 1.0), (1.0, 1.0)]
PR_CURVE = [(0.25, 1.0), (0.5, 1.0), (0.5, 0.667), (0.75, 0.75), (0.75, 0.6),
            (1.0, 0.667), (1.0, 0.571), (1.0, 0.5), (1.0, 0.444), (1.0, 0.4)]

# 상태: k(양성 예측 개수), 표에 쓸 검증된 counts·좌표, ROC/PR 강조 점
STATES = {
    "high-t": dict(k=2, t="0.85", TP=2, FP=0, FN=2, TN=6,
                   TPR="0.50", FPR="0.00", prec="1.00", rec="0.50",
                   roc=(0.0, 0.5), pr=(0.5, 1.0)),
    "mid-t": dict(k=5, t="0.60", TP=3, FP=2, FN=1, TN=4,
                  TPR="0.75", FPR="0.33", prec="0.60", rec="0.75",
                  roc=(0.333, 0.75), pr=(0.75, 0.6)),
    "low-t": dict(k=7, t="0.40", TP=4, FP=3, FN=0, TN=3,
                  TPR="1.00", FPR="0.50", prec="0.57", rec="1.00",
                  roc=(0.5, 1.0), pr=(1.0, 0.571)),
}

# 스트립 배치
SX0, SW, SPACE = 8.0, 7.0, 8.4
SY0, SH = 77.0, 8.5


def cell_x(i):
    return SX0 + i * SPACE


def thr_x(k):
    return 7.3 + SPACE * k  # k개 뒤 gap 중앙


def strip(ax, k):
    for i, (sc, lab) in enumerate(zip(SCORES, LABELS)):
        x = cell_x(i)
        pred_pos = i < k
        if lab == 1:
            edge, fill, mark = PRIMARY, PRIMARY_FILL, "+"
        else:
            edge, fill, mark = MUTED, "#eef0f3", "-"
        lw = 2.6 if pred_pos else 1.6
        face = fill if pred_pos else CANVAS
        ax.add_patch(Rectangle((x, SY0), SW, SH, facecolor=face, edgecolor=edge,
                               linewidth=lw, zorder=3, joinstyle="miter"))
        ax.text(x + SW / 2, SY0 + SH * 0.62, mark, ha="center", va="center",
                fontsize=17, color=edge if pred_pos else MUTED,
                fontfamily=SANS, fontweight="bold", zorder=4)
        ax.text(x + SW / 2, SY0 + SH * 0.22, f"{sc:.2f}", ha="center",
                va="center", fontsize=10.5, color=INK if pred_pos else MUTED,
                fontfamily=MONO, zorder=4)
    tx = thr_x(k)
    ax.plot([tx, tx], [SY0 - 6.5, SY0 + SH + 2.0], color=ORANGE, linewidth=3.0,
            zorder=5)
    ax.text(tx, SY0 - 8.6, "threshold", ha="center", va="center",
            fontsize=11.5, color=ORANGE, fontfamily=SANS, fontweight="bold",
            zorder=5)
    ax.text(cell_x(0), SY0 - 4.6, L("양성 예측 +  (score >= t)", "predict +  (score >= t)"),
            ha="left",
            va="center", fontsize=11, color=PRIMARY, fontfamily=MONO, zorder=4)
    ax.text(cell_x(9) + SW, SY0 - 4.6, L("음성 예측 -", "predict -"), ha="right",
            va="center",
            fontsize=11, color=MUTED, fontfamily=MONO, zorder=4)


def panel(ax, x0, y0, wx, hy, xlabel, ylabel, name, curve, cur, chance):
    # 축(왼쪽·아래) + 상단·우측 옅은 테두리
    ax.add_patch(Rectangle((x0, y0), wx, hy, facecolor=CANVAS, edgecolor=FAINT,
                           linewidth=1.4, zorder=1, joinstyle="miter"))
    ax.plot([x0, x0], [y0, y0 + hy], color=INK, linewidth=2.2, zorder=3)
    ax.plot([x0, x0 + wx], [y0, y0], color=INK, linewidth=2.2, zorder=3)
    for v in (0.0, 0.5, 1.0):
        ax.text(x0 + v * wx, y0 - 2.6, f"{v:.1f}", ha="center", va="center",
                fontsize=9.5, color=MUTED, fontfamily=MONO, zorder=3)
        ax.text(x0 - 2.0, y0 + v * hy, f"{v:.1f}", ha="right", va="center",
                fontsize=9.5, color=MUTED, fontfamily=MONO, zorder=3)
    ax.text(x0 + wx / 2, y0 - 6.4, xlabel, ha="center", va="center",
            fontsize=11.5, color=INK, fontfamily=MONO, zorder=3)
    ax.text(x0 - 6.6, y0 + hy / 2, ylabel, ha="center", va="center",
            fontsize=11.5, color=INK, fontfamily=MONO, rotation=90, zorder=3)
    ax.text(x0 + wx / 2, y0 + hy + 3.2, name, ha="center", va="center",
            fontsize=13, color=INK, fontfamily=SANS, fontweight="bold",
            zorder=3)
    if chance:
        ax.plot([x0, x0 + wx], [y0, y0 + hy], color=FAINT, linewidth=1.6,
                linestyle=(0, (4, 3)), zorder=2)
    xs = [x0 + px * wx for px, py in curve]
    ys = [y0 + py * hy for px, py in curve]
    ax.plot(xs, ys, color=FAINT, linewidth=2.4, zorder=2, marker="o",
            markersize=3.5, markerfacecolor=FAINT, markeredgecolor=FAINT)
    cx, cy = x0 + cur[0] * wx, y0 + cur[1] * hy
    ax.plot([cx], [cy], marker="s", markersize=13, markerfacecolor=PRIMARY_FILL,
            markeredgecolor=PRIMARY, markeredgewidth=2.6, zorder=5)
    ax.text(cx + 2.5, cy - 3.0, f"({cur[0]:.2f}, {cur[1]:.2f})", ha="left",
            va="center", fontsize=10.5, color=PRIMARY, fontfamily=MONO,
            fontweight="bold", zorder=6)



def draw(state):
    st = STATES[state]
    fig, ax = canvas()
    title(ax, L("threshold 하나(t=%s)가 ROC 점 하나와 PR 점 하나를 동시에 만듭니다",
                "one threshold (t=%s) -> one ROC point AND one PR point") % st["t"])

    strip(ax, st["k"])

    panel(ax, 9.0, 26.0, 24.0, 37.0, "FPR", "TPR", "ROC", ROC_CURVE,
          st["roc"], chance=True)
    panel(ax, 45.0, 26.0, 24.0, 37.0, L("재현율", "recall"), L("정밀도", "precision"),
          "PR", PR_CURVE,
          st["pr"], chance=False)

    # 우측 메시지
    note(ax, 74.0, 58.0, L("읽는 법", "reading"), MUTED, 13)
    msg = [
        L("threshold를 score 하나씩", "move the threshold by"),
        L("옮겨 봅니다:", "one score at a time:"),
        "",
        L("TPR, FPR, 정밀도가", "TPR, FPR, precision"),
        L("같은 한 칸에서 각각", "each move DIFFERENTLY"),
        L("다르게 움직입니다.", "on the same step."),
        "",
        L("ROC와 PR은 하나의 절단을", "ROC and PR are two"),
        L("바라보는 두 시선입니다.", "views of ONE cut."),
    ]
    STRONG = {4, 8}   # 강조 줄(언어와 무관하게 같은 줄을 굵게)
    for i, line in enumerate(msg):
        col = INK if i in STRONG else MUTED
        w = "bold" if col == INK else "normal"
        ax.text(74.0, 52.0 - i * 4.4, line, ha="left", va="center",
                fontsize=12, color=col, fontfamily=MONO, fontweight=w, zorder=4)

    # 하단 표(세 상태, 현재 강조)
    header = ["t", "TP", "FP", "FN", "TN", "TPR", "FPR", "prec", "rec"]
    order = ["high-t", "mid-t", "low-t"]
    rows = []
    for s in order:
        d = STATES[s]
        rows.append([d["t"], str(d["TP"]), str(d["FP"]), str(d["FN"]),
                     str(d["TN"]), d["TPR"], d["FPR"], d["prec"], d["rec"]])
    cell_style = {}
    r = order.index(state)
    for c in range(len(header)):
        cell_style[(r, c)] = (PRIMARY_FILL, PRIMARY, INK, "bold")
    col_w = [9.0] + [8.5] * 8
    table(ax, 9.0, 15.5, header, rows, col_w, row_h=3.4, fs=11.5,
          cell_style=cell_style)

    save(fig, OUT, state)


for s in ("high-t", "mid-t", "low-t"):
    draw(s)

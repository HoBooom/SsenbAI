#!/usr/bin/env python3
"""fpr-one-percent — FPR 1%의 절대 업무량 (V11-12, 섹션 roc-pr-lift).

난점: ROC의 낮은 FPR(예: 1%)이 항상 작은 운영 부담을 뜻한다고 오해한다. 같은 좌표라도
      음성 모집단이 크면 FP 절대 수와 처리 비용이 선형으로 커진다.
표현: 100칸 격자(1% = 100칸 중 1칸, 모든 상태 동일) + 음성 pool FAINT 막대와 그 1%인
      ORANGE FP 막대(log 폭·정확 라벨), 하단에 모집단·FPR·FP·비용(@2) 표.
출처: scikit-learn roc_curve / roc_auc_score 정의.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en) 두 번째 인자로 보존.

상태: n-1k(neg 1,000, 기본) / n-100k(100,000) / n-1m(1,000,000).
  FP = 1% -> 10 / 1,000 / 10,000.  cost @2/FP -> 20 / 2,000 / 20,000.
실행: tools/viz/.venv/bin/python fpr-one-percent.py
"""
import math

from tableframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL,
                        PRIMARY, PRIMARY_FILL, SANS, L, Path, Rectangle, canvas,
                        note, save, table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "fpr-one-percent"


STATES = {
    "n-1k": dict(pop=1000, fp=10, cost=20, pop_s="1,000", fp_s="10",
                 cost_s="20"),
    "n-100k": dict(pop=100000, fp=1000, cost=2000, pop_s="100,000",
                   fp_s="1,000", cost_s="2,000"),
    "n-1m": dict(pop=1000000, fp=10000, cost=20000, pop_s="1,000,000",
                 fp_s="10,000", cost_s="20,000"),
}
ORDER = ["n-1k", "n-100k", "n-1m"]


def grid_10x10(ax, x0, y0):
    cw, ch = 1.9, 3.4
    for r in range(10):
        for c in range(10):
            flagged = (r == 0 and c == 0)
            ax.add_patch(Rectangle((x0 + c * cw, y0 - r * ch), cw * 0.86,
                                   ch * 0.86,
                                   facecolor=ORANGE if flagged else "#eef0f3",
                                   edgecolor=ORANGE if flagged else FAINT,
                                   linewidth=1.8 if flagged else 1.0, zorder=3,
                                   joinstyle="miter"))
    ax.text(x0, y0 + 6.0, L("FPR = 1%  =  음성 100건 중 1건",
                            "FPR = 1%  =  1 of 100 negatives"), ha="left",
            va="center", fontsize=13, color=INK, fontfamily=SANS,
            fontweight="bold", zorder=4)
    ax.text(x0, y0 - 10 * ch + 0.5, L("어느 상태에서도 ROC 좌표는 같습니다",
                                       "same ROC coordinate in every state"),
            ha="left", va="center", fontsize=11.5, color=MUTED,
            fontfamily=MONO, zorder=4)


def pool_bar(ax, y, st, active):
    x0 = 47.0
    pool_w = 8.0 + (math.log10(st["pop"]) - 3.0) * 13.3   # 1k->8 .. 1m->48
    fp_w = 2.0 + math.log10(st["fp"]) * 3.0                # 10->5 .. 10000->14
    pool_edge = INK if active else FAINT
    pool_face = "#f5f6f8" if active else CANVAS
    ax.add_patch(Rectangle((x0, y), pool_w, 6.0, facecolor=pool_face,
                           edgecolor=pool_edge, linewidth=2.4 if active else 1.4,
                           zorder=2, joinstyle="miter"))
    ax.add_patch(Rectangle((x0, y), fp_w, 6.0,
                           facecolor=ORANGE_FILL if active else "#f6ede6",
                           edgecolor=ORANGE if active else FAINT,
                           linewidth=2.6 if active else 1.2, zorder=3,
                           joinstyle="miter"))
    lc = INK if active else MUTED
    ax.text(x0 - 2.0, y + 3.0, L("음성", "neg"), ha="right", va="center", fontsize=11,
            color=lc, fontfamily=MONO, fontweight="bold", zorder=4)
    if active:
        ax.text(x0, y + 9.2,
                L("모집단 = %s    FP = %s (1%%)    비용 = %s",
                  "pool = %s    FP = %s (1%%)    cost = %s")
                % (st["pop_s"], st["fp_s"], st["cost_s"]),
                ha="left", va="center", fontsize=13, color=ORANGE,
                fontfamily=MONO, fontweight="bold", zorder=4)
    else:
        # 가장 긴 pool 막대(1m)는 오른쪽 라벨이 캔버스를 넘으므로 막대 안쪽에 붙인다
        if x0 + pool_w > 85.0:
            ax.text(x0 + pool_w - 2.0, y + 3.0, st["pop_s"], ha="right", va="center",
                    fontsize=10.5, color=MUTED, fontfamily=MONO, zorder=4)
        else:
            ax.text(x0 + pool_w + 2.5, y + 3.0, st["pop_s"], ha="left", va="center",
                    fontsize=10.5, color=MUTED, fontfamily=MONO, zorder=4)


def draw(state):
    st = STATES[state]
    fig, ax = canvas()
    title(ax, L("FPR 1%는 비율입니다 -- FP 건수와 비용은 모집단에 비례해 커집니다",
                "FPR 1% is a RATE -- the FP COUNT and cost scale with the pool"))

    grid_10x10(ax, 8.0, 78.0)

    note(ax, 46.0, 74.0, L("음성 모집단(log 폭)과 그 1%에 해당하는 FP 덩어리",
                           "negative pool (log width) with its 1% FP block"),
         MUTED, 12)
    ys = {"n-1k": 62.0, "n-100k": 52.0, "n-1m": 42.0}
    for s in ORDER:
        pool_bar(ax, ys[s], STATES[s], active=(s == state))

    note(ax, 46.0, 33.0,
         L("좌표는 같아도 FP 건수와 비용은 모집단에 비례해 커집니다",
           "same coordinate, FP count and cost grow linearly with pool"),
         INK, 12.5)

    header = [L("음성 모집단", "neg population"), "FPR", L("FP 건수", "FP count"),
              L("비용 @2/FP", "cost @2/FP")]
    rows = [[STATES[s]["pop_s"], "1%", STATES[s]["fp_s"], STATES[s]["cost_s"]]
            for s in ORDER]
    cell_style = {}
    r = ORDER.index(state)
    for c in range(len(header)):
        face = ORANGE_FILL if c >= 2 else PRIMARY_FILL
        edge = ORANGE if c >= 2 else PRIMARY
        cell_style[(r, c)] = (face, edge, INK, "bold")
    table(ax, 8.0, 25.0, header, rows, [22.0, 12.0, 20.0, 20.0], row_h=4.4,
          fs=13, cell_style=cell_style)

    save(fig, OUT, state)


for s in ORDER:
    draw(s)

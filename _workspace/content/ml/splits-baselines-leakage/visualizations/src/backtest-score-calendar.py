#!/usr/bin/env python3
"""backtest-score-calendar — 백테스트 fold 오차: 전체 평균 vs 최근 성능 2상태 프레임.

상태: overall / recent-3.
6개 fold 오차 점수(고정)를 F1..F6 캘린더 셀 위에 놓고 라인 차트로 잇는다.
- overall : 6개 모두 표시, "mean = 0.132" 요약 밴드.
- recent-3: 마지막 3개 fold를 음영, "recent-3 mean = 0.160 (rising)" (ORANGE) + 상승 화살표.
전체 평균은 괜찮아 보여도 최근 fold가 악화될 수 있음을 대비.
디자인: tools/viz/DESIGN.md — 각진·고대비 굵은 잉크 테두리·강조 위계·가운데 정렬.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en)의 두 번째 인자로 보존하며
VIZ_LANG=en으로 재실행하면 영어 자산이 나온다.
1280x720 고정, bbox_inches 미사용.
실행: python3 backtest-score-calendar.py  → ../frames/backtest-score-calendar/{state}.webp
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "backtest-score-calendar"

# 6개 fold 오차 (고정) — 후반부로 갈수록 상승
SCORES = [0.10, 0.11, 0.10, 0.13, 0.16, 0.19]
OVERALL_MEAN = sum(SCORES) / len(SCORES)          # 0.1317 -> 0.132
RECENT_MEAN = sum(SCORES[-3:]) / 3                # 0.160

# 셀 레이아웃 (상단 캘린더 셀)
CW = 1.4
GAP = 0.5
X0 = 3.0
Y_CELL = 6.7

# 라인 차트 영역
Y_BASE = 2.2          # error 0 기준 y
Y_SPAN = 2.6          # 스케일: error -> y
E_MAX = 0.20


def cell_x(i):
    return X0 + i * (CW + GAP)


def ey(e):
    return Y_BASE + e / E_MAX * Y_SPAN


def render(state):
    recent = state == "recent-3"
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor(CANVAS)

    ax.text(8.0, 8.4, L("백테스트 fold 오차", "BACKTEST FOLD ERROR"), ha="center",
            va="center", fontsize=23, color=INK, fontweight="bold")

    # 캘린더 셀 + 값
    for i, e in enumerate(SCORES):
        x = cell_x(i)
        hot = recent and i >= 3
        if hot:
            edge, fill, tcol, lw = ORANGE, ORANGE_FILL, ORANGE, 3.1
        else:
            edge, fill, tcol, lw = INK, CANVAS, INK, 2.6
        ax.add_patch(Rectangle((x, Y_CELL), CW, CW * 0.62, facecolor=fill, edgecolor=edge,
                               linewidth=lw, zorder=2, joinstyle="miter"))
        ax.text(x + CW / 2, Y_CELL + CW * 0.62 - 0.24, f"F{i + 1}", ha="center",
                va="center", fontsize=13, color=MUTED, fontweight="bold", zorder=3)
        ax.text(x + CW / 2, Y_CELL + 0.26, f"{e:.2f}", ha="center", va="center",
                fontsize=17, color=tcol, fontweight="bold", zorder=3)

    # recent-3 음영 밴드 (라인 영역)
    if recent:
        bx0 = cell_x(3) - GAP / 2
        bx1 = cell_x(5) + CW + 0.1
        ax.add_patch(Rectangle((bx0, Y_BASE - 0.2), bx1 - bx0, Y_SPAN + 0.9,
                               facecolor=ORANGE_FILL, edgecolor="none", alpha=0.55,
                               zorder=0))

    # y 기준선
    ax.plot([X0 - 0.3, cell_x(5) + CW + 0.3], [Y_BASE, Y_BASE], color=FAINT, lw=1.6,
            zorder=1)

    # 라인 차트
    xs = [cell_x(i) + CW / 2 for i in range(6)]
    ys = [ey(e) for e in SCORES]
    ax.plot(xs, ys, color=INK, lw=3.0, zorder=3, solid_joinstyle="miter")
    for i in range(6):
        hot = recent and i >= 3
        ax.plot(xs[i], ys[i], "o", ms=11, color=(ORANGE if hot else PRIMARY),
                markeredgecolor=INK, markeredgewidth=1.5, zorder=4)

    # 요약 밴드 + 화살표
    if recent:
        # 상승 화살표 (F4 -> F6)
        ax.annotate("", xy=(xs[5], ys[5] + 0.25), xytext=(xs[3], ys[3] + 0.25),
                    arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=3.2), zorder=5)
        ax.text(8.0, 1.05, L("최근 3개 fold 평균 = 0.160  (상승)",
                             "recent-3 mean = 0.160  (rising)"),
                ha="center", va="center",
                fontsize=20, color=ORANGE, fontweight="bold")
    else:
        # overall 평균선
        ax.plot([X0 - 0.3, cell_x(5) + CW + 0.3], [ey(OVERALL_MEAN), ey(OVERALL_MEAN)],
                color=PRIMARY, lw=2.4, ls=(0, (5, 3)), zorder=2)
        ax.text(cell_x(5) + CW + 0.35, ey(OVERALL_MEAN), L("평균", "mean"), ha="left",
                va="center", fontsize=12.5, color=PRIMARY, fontweight="bold")
        ax.text(8.0, 1.05, L("평균 = 0.132", "mean = 0.132"), ha="center", va="center",
                fontsize=20, color=PRIMARY, fontweight="bold")

    ax.set_xlim(0, 16)
    ax.set_ylim(0, 9)
    ax.axis("off")

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", dpi=100, facecolor=CANVAS)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    for s in ["overall", "recent-3"]:
        render(s)

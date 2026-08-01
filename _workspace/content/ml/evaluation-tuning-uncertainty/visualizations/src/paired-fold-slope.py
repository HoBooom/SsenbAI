#!/usr/bin/env python3
"""paired-fold-slope (V11-36) — paired fold slope와 차이 분포.

난점: 후보 평균만 보면(logistic 0.740 vs forest 0.883) 개선이 모든 fold에서 고른지
      한두 fold에 집중됐는지 알 수 없다. 같은 fold에서의 paired 차이를 봐야 한다.
표현: slope 상태는 fold별 logistic->forest score를 잇는 slope chart, difference 상태는
      fold별 (forest-logistic) 차이 dot plot과 mean=0.143 선.
출처: 실습 ml-11-07-paired-candidates의 측정값(average_precision, StratifiedKFold k=5).
결정론: 아래 fold 값은 실측 하드코딩. RNG 없음.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en) 두 번째 인자로 보존.

실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python paired-fold-slope.py
"""
from pathlib import Path

from tableframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, PRIMARY,
                        PRIMARY_FILL, SANS, L, canvas, note, save, table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "paired-fold-slope"

LOGI = [0.697, 0.676, 0.730, 0.763, 0.833]
FORE = [0.894, 0.923, 0.933, 0.812, 0.853]
DIFF = [0.197, 0.247, 0.203, 0.049, 0.020]
DIFF_MEAN = 0.143

# y축 average_precision 0.6..1.0 -> 화면 y 24..78
Y0, Y1 = 24.0, 78.0
V0, V1 = 0.6, 1.0


def vy(v):
    return Y0 + (v - V0) / (V1 - V0) * (Y1 - Y0)


def draw_yaxis(ax, x, label):
    ax.plot([x, x], [Y0, Y1], color=INK, lw=2.0, zorder=2)
    for v in [0.6, 0.7, 0.8, 0.9, 1.0]:
        y = vy(v)
        ax.plot([x - 1.0, x], [y, y], color=INK, lw=1.6, zorder=2)
        ax.text(x - 2.0, y, "%.1f" % v, ha="right", va="center", fontsize=10.5,
                color=MUTED, fontfamily=MONO, zorder=3)
    ax.text(x - 6.5, (Y0 + Y1) / 2, label, ha="center", va="center", rotation=90,
            fontsize=11.5, color=MUTED, fontfamily=SANS, zorder=3)


def table_block(ax):
    header = ["fold", "logistic", "forest", L("차이", "diff")]
    rows = [[str(i), "%.3f" % LOGI[i], "%.3f" % FORE[i], "%.3f" % DIFF[i]]
            for i in range(5)]
    style = {}
    for i in range(5):
        style[(i, 3)] = (PRIMARY_FILL, PRIMARY, PRIMARY, "bold")
    table(ax, 56.0, 74.0, header, rows, col_w=[7, 12, 11, 10], row_h=5.2, fs=11.5,
          cell_style=style, label=L("fold별 짝지은 점수", "per-fold paired scores"))


def render_slope():
    fig, ax = canvas()
    title(ax, L("fold를 짝지은 기울기: 같은 fold에서 logistic -> forest",
                "paired fold slopes: logistic -> forest on same folds"), y=93.0,
          size=17)
    note(ax, 30, 86.0, "y = average_precision", color=MUTED, size=12,
         ha="center")

    xL, xR = 22.0, 46.0
    draw_yaxis(ax, 14.0, "average_precision")
    ax.text(xL, Y0 - 3.5, "logistic", ha="center", va="center", fontsize=12,
            color=INK, fontfamily=SANS, fontweight="bold")
    ax.text(xR, Y0 - 3.5, "forest", ha="center", va="center", fontsize=12,
            color=INK, fontfamily=SANS, fontweight="bold")
    for i in range(5):
        yl, yr = vy(LOGI[i]), vy(FORE[i])
        ax.plot([xL, xR], [yl, yr], color=PRIMARY, lw=2.8, zorder=4)
        ax.scatter([xL], [yl], marker="s", s=70, color=MUTED, zorder=5)
        ax.scatter([xR], [yr], marker="s", s=70, color=PRIMARY, zorder=5)
        ax.text(xR + 2.5, yr, "f%d" % i, ha="left", va="center", fontsize=10,
                color=MUTED, fontfamily=MONO, zorder=5)
    note(ax, 34, 78.0, L("평균 0.740 -> 0.883", "mean 0.740 -> 0.883"), color=INK,
         size=12, ha="center")

    table_block(ax)
    note(ax, 50, 5.0,
         L("개선이 모든 fold에 고른가, 아니면 몇 개에 몰려 있나?",
           "is the gain consistent across folds or concentrated in a few?"),
         color=INK, size=14, ha="center")
    save(fig, OUT, "slope")


def render_difference():
    fig, ax = canvas()
    title(ax, L("fold별 차이 (forest - logistic) · 평균 = 0.143",
                "per-fold difference (forest - logistic), mean = 0.143"), y=93.0,
          size=17)

    # x축 0..0.30 -> 화면 14..58, dot plot: 세로로 fold 배치
    dx0, dx1 = 16.0, 58.0
    D0, D1 = 0.0, 0.30
    def dx(v):
        return dx0 + (v - D0) / (D1 - D0) * (dx1 - dx0)
    ys = [72.0, 62.0, 52.0, 42.0, 32.0]
    # 축
    ax.plot([dx0, dx1], [24.0, 24.0], color=INK, lw=2.0, zorder=2)
    for v in [0.0, 0.1, 0.2, 0.3]:
        x = dx(v)
        ax.plot([x, x], [24.0, 23.0], color=INK, lw=1.6, zorder=2)
        ax.text(x, 21.0, "%.1f" % v, ha="center", va="center", fontsize=10.5,
                color=MUTED, fontfamily=MONO, zorder=3)
    ax.text((dx0 + dx1) / 2, 16.5, L("average_precision의 차이",
                                     "difference in average_precision"), ha="center",
            va="center", fontsize=11.5, color=MUTED, fontfamily=SANS)
    # mean 선
    mx = dx(DIFF_MEAN)
    ax.plot([mx, mx], [26.0, 78.0], color=ORANGE, lw=2.4, linestyle="--", zorder=3)
    ax.text(mx, 80.0, L("평균 0.143", "mean 0.143"), ha="center", va="center", fontsize=12,
            color=ORANGE, fontfamily=SANS, fontweight="bold")
    # 점
    for i in range(5):
        x = dx(DIFF[i])
        ax.plot([dx0, x], [ys[i], ys[i]], color=FAINT, lw=1.6, zorder=2)
        ax.scatter([x], [ys[i]], marker="s", s=110, color=PRIMARY, zorder=5)
        ax.text(dx0 - 1.5, ys[i], "f%d" % i, ha="right", va="center", fontsize=11,
                color=INK, fontfamily=MONO, zorder=5)
        # 값 라벨이 오른쪽 표(x=56)의 테두리에 닿는 fold는 점 왼쪽에 붙인다(좌표만)
        if x > 48.0:
            ax.text(x - 2.0, ys[i], "%.3f" % DIFF[i], ha="right", va="center",
                    fontsize=10.5, color=PRIMARY, fontfamily=MONO, zorder=5)
        else:
            ax.text(x + 2.0, ys[i], "%.3f" % DIFF[i], ha="left", va="center",
                    fontsize=10.5, color=PRIMARY, fontfamily=MONO, zorder=5)

    table_block(ax)
    note(ax, 50, 5.0,
         L("개선의 대부분을 두 fold가 떠맡고 있습니다 · f3과 f4는 작습니다",
           "two folds carry most of the gain; f3 and f4 are small"),
         color=INK, size=14, ha="center")
    save(fig, OUT, "difference")


render_slope()
render_difference()

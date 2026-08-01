#!/usr/bin/env python3
"""selection-max-boxplot — 후보 수가 늘수록 max test score 가 올라가는 선택 편향 3상태.

상태: k-1 / k-10 / k-100.
고정: 후보별 참 분포 pool ~ Normal(0.80, 0.02).
변하는 것: 후보 수 k. 관찰: k 가 커질수록 "운 좋은 max" 가 선택된다.
결정론: numpy default_rng(SEED). k in {1,10,100}, max over k draws 를 400회 반복.
측정 median: k=1 ~ 0.800, k=10 ~ 0.829, k=100 ~ 0.849 (SEED=36).
활성 k 박스는 PRIMARY 강조, 나머지는 FAINT 참조. 1280x720.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en)의 두 번째 인자로 보존하며
VIZ_LANG=en으로 재실행하면 영어 자산이 나온다.
실행: .venv/bin/python selection-max-boxplot.py -> ../frames/selection-max-boxplot/{state}.webp
"""
from pathlib import Path

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L, use_korean_font  # noqa: E402

use_korean_font()
plt.rcParams["axes.unicode_minus"] = False

CANVAS = "#ffffff"
INK = "#37352f"
PRIMARY = "#2a6fdb"; PRIMARY_FILL = "#e3ecfb"
ORANGE = "#e07b16"; ORANGE_FILL = "#f8e8d4"
MUTED = "#787774"; FAINT = "#D3D1CB"

OUT = Path(__file__).resolve().parent.parent / "frames" / "selection-max-boxplot"

SEED = 36
KS = [1, 10, 100]
REPS = 400
POOL_MEAN, POOL_SD = 0.80, 0.02

# --- 결정론 계산 ---
rng = np.random.default_rng(SEED)
DATA = {}
for k in KS:
    DATA[k] = np.array([rng.normal(POOL_MEAN, POOL_SD, k).max() for _ in range(REPS)])

# y (score) -> 캔버스 좌표 매핑
Y_LO, Y_HI = 0.74, 0.90
YB, YT = 1.4, 7.6                    # 캔버스 y 범위


def sy(score):
    return YB + (score - Y_LO) / (Y_HI - Y_LO) * (YT - YB)


SLOT_X = {1: 4.0, 10: 8.0, 100: 12.0}
BW = 1.7                             # 박스 너비


def draw_box(ax, k, active):
    d = DATA[k]
    q1, med, q3 = np.percentile(d, [25, 50, 75])
    lo, hi = np.percentile(d, [5, 95])
    cx = SLOT_X[k]
    if active:
        face, edge, lw, mcol = PRIMARY_FILL, PRIMARY, 3.0, PRIMARY
        z = 4
    else:
        face, edge, lw, mcol = CANVAS, FAINT, 2.0, MUTED
        z = 2
    # whisker
    ax.plot([cx, cx], [sy(lo), sy(hi)], color=edge, linewidth=lw - 0.6, zorder=z)
    for yy in (lo, hi):
        ax.plot([cx - 0.4, cx + 0.4], [sy(yy), sy(yy)], color=edge,
                linewidth=lw - 0.6, zorder=z)
    # IQR box (각진)
    ax.add_patch(Rectangle((cx - BW / 2, sy(q1)), BW, sy(q3) - sy(q1),
                           facecolor=face, edgecolor=edge, linewidth=lw,
                           joinstyle="miter", zorder=z))
    # median
    ax.plot([cx - BW / 2, cx + BW / 2], [sy(med), sy(med)], color=mcol,
            linewidth=lw + 0.4, zorder=z + 1)
    # x 라벨
    ax.text(cx, YB - 0.50, "k = %d" % k, ha="center", va="top",
            fontsize=17, color=(INK if active else MUTED), fontweight="bold")
    ax.text(cx, YB - 1.02,
            L("후보 %d개" % k, "%d candidate%s" % (k, "" if k == 1 else "s")),
            ha="center", va="top", fontsize=12, color=MUTED, fontweight="bold")
    return med, hi


def render(state):
    k_active = int(state.split("-")[1])
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_position([0, 0, 1, 1])

    # y 축 + 눈금
    ax.plot([2.0, 2.0], [YB, YT], color=INK, linewidth=2.2, zorder=1)
    for s in np.arange(0.74, 0.905, 0.02):
        ax.plot([1.9, 2.0], [sy(s), sy(s)], color=INK, linewidth=1.8, zorder=1)
        ax.plot([2.0, 13.4], [sy(s), sy(s)], color=FAINT, linewidth=0.9, zorder=0)
        ax.text(1.78, sy(s), "%.2f" % s, ha="right", va="center",
                fontsize=12, color=MUTED, fontweight="bold")
    # 한글 라벨은 세로쓰기 폭이 더 커서 눈금 숫자와 겹침 → x 만 왼쪽으로 미세 조정
    ax.text(0.85, (YB + YT) / 2, L("최대 테스트 점수", "max test score"), ha="center",
            va="center", fontsize=15, color=INK, fontweight="bold", rotation=90)

    # 비활성 박스 먼저, 활성 박스 나중(위)
    for k in KS:
        if k != k_active:
            draw_box(ax, k, active=False)
    med, hi = draw_box(ax, k_active, active=True)

    # 활성 median: 플롯 전역 기준선 + 활성 박스 위 주석
    cx = SLOT_X[k_active]
    ax.plot([2.6, 13.4], [sy(med), sy(med)], color=PRIMARY,
            linewidth=1.4, linestyle=(0, (4, 3)), zorder=2)
    ax.text(cx, sy(hi) + 0.35,
            L("최대값의 중앙값 = %.3f", "median of max = %.3f") % med,
            ha="center", va="bottom",
            fontsize=15, color=PRIMARY, fontweight="bold", zorder=6)

    ax.text(8.0, 8.35,
            L("평균이 같은 후보가 많을수록  ->  더 운 좋은 최대값이 선택됩니다",
              "more equal-mean candidates  ->  luckier selected max"),
            ha="center", va="center", fontsize=19, color=INK, fontweight="bold")
    ax.text(8.0, 7.75,
            L("후보 풀 ~ Normal(0.80, 0.02)   k회 추출의 최대값   400회 반복",
              "pool ~ Normal(0.80, 0.02)   max over k draws   400 reps"),
            ha="center", va="center", fontsize=13, color=MUTED, fontweight="bold")

    ax.set_xlim(0, 16)
    ax.set_ylim(0, 9)
    ax.axis("off")

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", dpi=100, facecolor=CANVAS)
    plt.close(fig)
    print(f"rendered {state}.webp  (median={med:.3f})")


if __name__ == "__main__":
    for s in ["k-1", "k-10", "k-100"]:
        render(s)

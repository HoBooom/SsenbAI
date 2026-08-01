#!/usr/bin/env python3
"""histogram-vs-ecdf (V2-12) — 같은 수요의 histogram과 ECDF.

상태: bins=5 / bins=10 / bins=20.
동일한 48개 시간별 수요값을 왼쪽 histogram(bin 수만 변화)·오른쪽 ECDF(불변)로 나란히.
histogram 봉우리는 bin에 따라 달라 보여도 ECDF의 분위수 위치는 변하지 않는다.
프레임 텍스트는 한국어(2026-07-28 전환). 영어 원문은 L() 둘째 인자에 보존한다.
세 상태 동일 픽셀 크기.
실행: python3 histogram-vs-ecdf.py → ../frames/histogram-vs-ecdf/{state}.webp
"""
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L, use_korean_font  # noqa: E402

use_korean_font()
plt.rcParams["axes.unicode_minus"] = False

CANVAS = "#ffffff"; INK = "#37352f"; PRIMARY = "#2a6fdb"; PRIMARY_FILL = "#e3ecfb"
ORANGE = "#e07b16"; MUTED = "#787774"; FAINT = "#D3D1CB"

OUT = Path(__file__).resolve().parent.parent / "frames" / "histogram-vs-ecdf"

# 48개 시간별 교육용 수요 — 출퇴근 두 봉우리 + 야간 낮은 값(고정 배열)
DEMAND = np.array([
    2, 1, 0, 0, 1, 3, 9, 22, 41, 30, 14, 12,
    13, 15, 16, 14, 18, 33, 45, 38, 21, 12, 7, 4,
    3, 1, 0, 1, 2, 4, 11, 25, 43, 28, 15, 11,
    12, 14, 17, 15, 19, 35, 47, 36, 20, 10, 6, 3,
])


def ecdf_xy(a):
    xs = np.sort(a)
    ys = np.arange(1, len(xs) + 1) / len(xs)
    return xs, ys


def render(nbins):
    fig, (axh, axe) = plt.subplots(1, 2, figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    fig.subplots_adjust(left=0.07, right=0.97, top=0.82, bottom=0.12, wspace=0.22)
    fig.suptitle(L("같은 수요 데이터(n=48)   |   histogram bins = {}   vs   ECDF(고정)",
                   "Same demand data (n=48)   |   histogram bins = {}   vs   ECDF (fixed)")
                 .format(nbins),
                 fontsize=18, fontweight="bold", color=INK, y=0.93)

    axh.set_facecolor(CANVAS)
    axh.hist(DEMAND, bins=nbins, range=(0, 48), color=PRIMARY_FILL, edgecolor=PRIMARY,
             linewidth=1.8, zorder=2)
    axh.set_title("histogram", fontsize=15, fontweight="bold", color=INK, pad=8)
    axh.set_xlabel(L("수요", "demand"), fontsize=11, color=MUTED)
    axh.set_ylabel(L("건수", "count"), fontsize=11, color=MUTED)
    axh.set_xlim(0, 48)

    xs, ys = ecdf_xy(DEMAND)
    axe.set_facecolor(CANVAS)
    axe.step(xs, ys, where="post", color=PRIMARY, linewidth=2.6, zorder=3)
    # 분위수 위치(불변) 표시: p50, p90
    for q, col in [(0.50, ORANGE), (0.90, "#EB5757")]:
        vx = float(np.quantile(DEMAND, q))
        axe.plot([vx, vx], [0, q], color=col, linewidth=2.0, linestyle="--", zorder=4)
        axe.plot([0, vx], [q, q], color=col, linewidth=2.0, linestyle="--", zorder=4)
        axe.text(vx + 1, q - 0.06, f"p{int(q*100)}={vx:.0f}", color=col, fontsize=12,
                 fontweight="bold", va="top")
    axe.set_title(L("ECDF (bin 수와 무관)", "ECDF (does not depend on bins)"),
                  fontsize=15, fontweight="bold", color=INK, pad=8)
    axe.set_xlabel(L("수요", "demand"), fontsize=11, color=MUTED)
    axe.set_ylabel("P(X <= x)", fontsize=11, color=MUTED)
    axe.set_xlim(0, 48); axe.set_ylim(0, 1.02)

    for ax in (axh, axe):
        ax.tick_params(labelsize=10, colors=MUTED)
        for s in ax.spines.values():
            s.set_color(FAINT)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"bins-{nbins}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print("rendered", nbins)


if __name__ == "__main__":
    for n in [5, 10, 20]:
        render(n)

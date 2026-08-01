#!/usr/bin/env python3
"""same-mean-distributions (V2-11) — 평균은 같고 모양은 다른 세 분포.

상태(summary overlay): mean / median / p90.
세 히스토그램(대칭형·오른쪽 꼬리형·두 봉우리형)은 평균이 모두 20.0으로 같지만
중앙값·90분위수는 크게 다르다 — 평균 하나로 분포를 대표할 수 없음을 보인다.
프레임 텍스트는 한국어(2026-07-28 전환). 영어 원문은 L() 둘째 인자에 보존한다.
세 상태 동일 픽셀 크기(1280x720, bbox 크롭 안 함).
실행: python3 same-mean-distributions.py → ../frames/same-mean-distributions/{state}.webp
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "same-mean-distributions"

# 세 교육용 배열 — 평균이 모두 정확히 20.0 (합=200, n=10)
DISTS = {
    "symmetric": np.array([11, 14, 17, 19, 20, 20, 21, 23, 26, 29]),
    "right-tail": np.array([4, 5, 6, 7, 8, 9, 11, 14, 26, 110]),
    "bimodal": np.array([2, 3, 4, 5, 6, 34, 35, 36, 37, 38]),
}
BINS = np.arange(0, 121, 10)
# 상태 id(mean/median/p90)는 index.json·본문 인용이 걸린 식별자 — 불변. 표시 문면만 언어 전환.
STAT = {
    "mean": (L("평균", "mean"), PRIMARY),
    "median": (L("중앙값", "median"), ORANGE),
    "p90": (L("p90", "p90"), "#EB5757"),
}
# 분포 모양 이름 — index.json alt가 쓰는 낱말과 같게 유지
SHAPE = {
    "symmetric": L("대칭형", "symmetric"),
    "right-tail": L("오른쪽 꼬리형", "right-tail"),
    "bimodal": L("두 봉우리형", "bimodal"),
}


def stat_val(arr, which):
    if which == "mean":
        return float(arr.mean())
    if which == "median":
        return float(np.median(arr))
    return float(np.quantile(arr, 0.90))


def render(state):
    label, color = STAT[state]
    fig, axes = plt.subplots(1, 3, figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    fig.subplots_adjust(left=0.06, right=0.97, top=0.80, bottom=0.12, wspace=0.22)
    fig.suptitle(L("평균은 같고(=20.0) 모양은 다릅니다   |   표시: {}",
                   "Same mean (=20.0), different shapes   |   overlay: {}").format(label),
                 fontsize=19, fontweight="bold", color=INK, y=0.93)

    for ax, (name, arr) in zip(axes, DISTS.items()):
        ax.set_facecolor(CANVAS)
        ax.hist(arr, bins=BINS, color=PRIMARY_FILL, edgecolor=PRIMARY, linewidth=1.8, zorder=2)
        v = stat_val(arr, state)
        ax.axvline(v, color=color, linewidth=3.0, zorder=4)
        ax.text(v, 4.35, f"{label}={v:.1f}", color=color, fontsize=13, fontweight="bold",
                ha="center", va="bottom", zorder=5)
        # 세 요약값을 항상 작게 병기(강조는 현재 상태만)
        mn, md, p9 = arr.mean(), np.median(arr), np.quantile(arr, 0.90)
        ax.text(0.5, 0.97,
                L("평균={:.1f}  중앙값={:.1f}  p90={:.1f}",
                  "mean={:.1f}  median={:.1f}  p90={:.1f}").format(mn, md, p9),
                transform=ax.transAxes, ha="center", va="top", fontsize=10.5, color=MUTED)
        ax.set_title(SHAPE[name], fontsize=15, fontweight="bold", color=INK, pad=8)
        ax.set_xlim(0, 120); ax.set_ylim(0, 5)
        ax.set_yticks([0, 1, 2, 3, 4])
        ax.tick_params(labelsize=10, colors=MUTED)
        for s in ax.spines.values():
            s.set_color(FAINT)
        ax.set_xlabel(L("값", "value"), fontsize=11, color=MUTED)
    axes[0].set_ylabel(L("건수", "count"), fontsize=11, color=MUTED)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print("rendered", state)


if __name__ == "__main__":
    for s in ["mean", "median", "p90"]:
        render(s)

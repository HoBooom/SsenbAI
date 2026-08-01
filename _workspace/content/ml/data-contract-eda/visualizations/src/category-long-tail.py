#!/usr/bin/env python3
"""category-long-tail (V2-14) — 범주 빈도의 긴 꼬리.

상태: rare threshold = 1 / 5 / 10.
12개 교육용 날씨 세부 범주의 빈도 막대 + 누적 비율 선. 임계값 이하 범주는
'other'로 묶일 후보(주황)로 강조 — 위험 날씨가 묶여 사라질 수 있음을 보인다.
프레임 텍스트는 한국어(2026-07-28 전환). 영어 원문은 L() 둘째 인자에 보존한다.
단 범주 값(clear·storm·hail…)과 'other' 버킷 이름은 데이터 값이므로 영문 유지.
세 상태 동일 픽셀 크기.
실행: python3 category-long-tail.py → ../frames/category-long-tail/{state}.webp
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
ORANGE = "#e07b16"; ORANGE_FILL = "#f8e8d4"; MUTED = "#787774"; FAINT = "#D3D1CB"

OUT = Path(__file__).resolve().parent.parent / "frames" / "category-long-tail"

# 12개 교육용 날씨 세부 범주 — 빈도 내림차순(긴 꼬리). 위험 날씨는 희귀.
CATS = ["clear", "cloudy", "mist", "lightrain", "drizzle", "fog",
        "heavyrain", "snow", "storm", "hail", "sleet", "tornado"]
FREQ = np.array([420, 260, 150, 70, 40, 22, 9, 6, 4, 2, 1, 1])


def render(threshold):
    order = np.argsort(-FREQ)
    cats = [CATS[i] for i in order]
    freq = FREQ[order]
    cum = np.cumsum(freq) / freq.sum()
    rare = freq < threshold

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    fig.subplots_adjust(left=0.07, right=0.93, top=0.83, bottom=0.20)
    fig.suptitle(L("범주 빈도의 긴 꼬리   |   희귀 기준: 건수 < {}",
                   "Category frequency long tail   |   rare threshold: count < {}")
                 .format(threshold),
                 fontsize=18, fontweight="bold", color=INK, y=0.94)

    x = np.arange(len(cats))
    bar_face = [ORANGE_FILL if r else PRIMARY_FILL for r in rare]
    bar_edge = [ORANGE if r else PRIMARY for r in rare]
    for xi, f, fc, ec in zip(x, freq, bar_face, bar_edge):
        ax.bar(xi, f, width=0.72, color=fc, edgecolor=ec, linewidth=1.8, zorder=2)
        ax.text(xi, f + 6, str(int(f)), ha="center", va="bottom", fontsize=9.5,
                color=(ORANGE if f < threshold else MUTED), fontweight="bold")
    ax.set_ylabel(L("건수", "count"), fontsize=12, color=MUTED)
    ax.set_xticks(x)
    ax.set_xticklabels(cats, rotation=35, ha="right", fontsize=10.5, color=INK)
    ax.set_ylim(0, 460)
    for s in ax.spines.values():
        s.set_color(FAINT)
    ax.tick_params(labelsize=10, colors=MUTED)

    ax2 = ax.twinx()
    ax2.plot(x, cum, color=INK, linewidth=2.4, marker="o", markersize=4, zorder=5)
    ax2.set_ylim(0, 1.02)
    ax2.set_ylabel(L("누적 비율", "cumulative share"), fontsize=12, color=INK)
    ax2.tick_params(labelsize=10, colors=MUTED)
    for s in ax2.spines.values():
        s.set_color(FAINT)

    grouped = [c for c, r in zip(cats, rare) if r]
    note = L("'other'로 묶임: ", "grouped into 'other': ") + (
        ", ".join(grouped) if grouped else L("(없음)", "(none)"))
    ax.text(0.5, -0.34, note, transform=ax.transAxes, ha="center", va="top",
            fontsize=12, color=ORANGE, fontweight="bold")

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"threshold-{threshold}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print("rendered", threshold)


if __name__ == "__main__":
    for t in [1, 5, 10]:
        render(t)

#!/usr/bin/env python3
"""time-circle (V2-15) — 23시와 0시를 잇는 시간 원.

상태: linear / circular.
0~23시 교육용 수요를 직선축(linear)과 원형축(circular)으로 표현.
직선에서는 23시와 0시가 양 끝(거리 23)이지만 원에서는 인접(거리 1)임을 보인다.
프레임 텍스트는 한국어(2026-07-28 전환). 영어 원문은 L() 둘째 인자에 보존한다.
두 상태 동일 픽셀 크기.
실행: python3 time-circle.py → ../frames/time-circle/{state}.webp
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "time-circle"

HOURS = np.arange(24)
# 교육용 시간별 수요(출퇴근 봉우리)
DEMAND = np.array([3, 1, 0, 0, 1, 4, 12, 30, 48, 33, 16, 14,
                   15, 17, 18, 16, 22, 40, 52, 38, 21, 12, 7, 4])


def render(state):
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    fig.subplots_adjust(left=0.06, right=0.96, top=0.86, bottom=0.10)

    if state == "linear":
        fig.suptitle(L("직선 시간축  —  23시와 0시가 멀어 보입니다(거리 23)",
                       "Linear time axis  —  hour 23 and hour 0 look far apart (distance 23)"),
                     fontsize=17, fontweight="bold", color=INK, y=0.95)
        ax.bar(HOURS, DEMAND, width=0.7, color=PRIMARY_FILL, edgecolor=PRIMARY, linewidth=1.6, zorder=2)
        for h in (23, 0):
            ax.bar(h, DEMAND[h], width=0.7, color="#f8e8d4", edgecolor=ORANGE, linewidth=2.4, zorder=3)
        ax.annotate("", xy=(23, 56), xytext=(0, 56),
                    arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=2.2))
        ax.text(11.5, 58, L("직선에서는 거리 23", "distance 23 on the line"), ha="center",
                color=ORANGE, fontsize=13, fontweight="bold")
        ax.set_xticks(HOURS); ax.set_xticklabels(HOURS, fontsize=9, color=MUTED)
        ax.set_xlabel(L("시각", "hour"), fontsize=12, color=MUTED)
        ax.set_ylabel(L("수요", "demand"), fontsize=12, color=MUTED)
        ax.set_ylim(0, 62)
        for s in ax.spines.values():
            s.set_color(FAINT)
        ax.tick_params(colors=MUTED)
    else:  # circular
        fig.suptitle(L("원형 시간축  —  23시와 0시가 이웃입니다(거리 1)",
                       "Circular time axis  —  hour 23 and hour 0 are neighbors (distance 1)"),
                     fontsize=17, fontweight="bold", color=INK, y=0.95)
        ax.set_aspect("equal"); ax.axis("off")
        ang = -(HOURS / 24.0) * 2 * np.pi + np.pi / 2  # 0시 위, 시계방향
        R = 1.0
        ax.add_patch(plt.Circle((0, 0), R, fill=False, edgecolor=FAINT, linewidth=1.6))
        dmax = DEMAND.max()
        for h in HOURS:
            r = R + 0.05 + 0.55 * DEMAND[h] / dmax
            x0, y0 = R * np.cos(ang[h]), R * np.sin(ang[h])
            x1, y1 = r * np.cos(ang[h]), r * np.sin(ang[h])
            hot = h in (23, 0)
            ax.plot([x0, x1], [y0, y1], color=(ORANGE if hot else PRIMARY),
                    linewidth=(3.2 if hot else 2.0), zorder=3)
            ax.plot(x1, y1, "o", color=(ORANGE if hot else PRIMARY), markersize=(6 if hot else 4), zorder=4)
            lx, ly = (R + 0.78) * np.cos(ang[h]), (R + 0.78) * np.sin(ang[h])
            ax.text(lx, ly, str(h), ha="center", va="center", fontsize=9,
                    color=(ORANGE if hot else MUTED), fontweight=("bold" if hot else "normal"))
        # 23<->0 인접 호 강조
        # y=1.62는 시각 라벨 링(반지름 R+0.78=1.78)과 겹쳤다(영문 판에서도 '23'을 덮었음).
        # 1.45로 내려 라벨 링 아래 빈 띠에 앉힌다 — 데이터·색·상태는 불변.
        ax.annotate(L("23시와 0시는 바로 이웃", "23 and 0 are adjacent"), xy=(0, 1.45),
                    ha="center", color=ORANGE, fontsize=13, fontweight="bold")
        ax.set_xlim(-1.9, 1.9); ax.set_ylim(-1.9, 1.9)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print("rendered", state)


if __name__ == "__main__":
    for s in ["linear", "circular"]:
        render(s)

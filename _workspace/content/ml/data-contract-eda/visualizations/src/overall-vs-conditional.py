#!/usr/bin/env python3
"""overall-vs-conditional (V2-16) — 전체 관계와 조건부 관계.

상태: overall / by-season / by-workingday.
교육용 96시간의 (temperature, demand). 왼쪽 전체 산점도, 오른쪽 slice 소그래프.
전체 기울기가 slice마다 유지되는지, 표본이 적은 영역이 어디인지 관찰.
무작위 jitter 없음 — 고정 배열.
프레임 텍스트는 한국어(2026-07-28 전환). 영어 원문은 L() 둘째 인자에 보존한다.
단 계절 값(winter·spring·summer·fall)은 소그래프 제목 폭이 좁아 데이터 값 그대로 유지.
세 상태 동일 픽셀 크기.
실행: python3 overall-vs-conditional.py → ../frames/overall-vs-conditional/{state}.webp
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

CANVAS = "#ffffff"; INK = "#37352f"; PRIMARY = "#2a6fdb"; ORANGE = "#e07b16"
GREEN = "#1f9d76"; PURPLE = "#7a4fd0"; MUTED = "#787774"; FAINT = "#D3D1CB"

OUT = Path(__file__).resolve().parent.parent / "frames" / "overall-vs-conditional"

# 96개 고정 (temp, demand, season, workingday). 결정론적으로 생성(난수 X).
temps, demand, season, working = [], [], [], []
seasons = ["winter", "spring", "summer", "fall"]
for i in range(96):
    s = i % 4
    base_t = [4, 14, 26, 16][s]
    t = base_t + (i // 4 % 6) - 2          # 결정적 변동
    wd = 1 if (i // 2) % 2 == 0 else 0
    d = 8 + 1.6 * t + (10 if wd else -4) + ((i * 7) % 11 - 5)  # temp에 양의 기울기
    temps.append(t); demand.append(max(0, d)); season.append(s); working.append(wd)
temps = np.array(temps, float); demand = np.array(demand, float)
season = np.array(season); working = np.array(working)


def scatter(ax, mask, color, title):
    ax.set_facecolor(CANVAS)
    ax.scatter(temps[mask], demand[mask], s=26, color=color, alpha=0.85,
               edgecolor="white", linewidth=0.4, zorder=3)
    # 최소제곱 추세선
    if mask.sum() >= 2:
        b, a = np.polyfit(temps[mask], demand[mask], 1)
        xs = np.array([temps.min(), temps.max()])
        ax.plot(xs, b * xs + a, color=INK, linewidth=1.8, zorder=4)
        ax.text(0.04, 0.92,
                L("기울기={:.2f}, n={}", "slope={:.2f}, n={}").format(b, int(mask.sum())),
                transform=ax.transAxes, fontsize=10.5, color=MUTED, va="top")
    ax.set_title(title, fontsize=12.5, fontweight="bold", color=INK, pad=5)
    ax.set_xlim(-2, 34); ax.set_ylim(0, 80)
    ax.tick_params(labelsize=9, colors=MUTED)
    for sp in ax.spines.values():
        sp.set_color(FAINT)


def render(state):
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    fig.suptitle(L("온도와 수요   |   전체 관계와 조건부 slice",
                   "Temperature vs demand   |   overall relationship vs conditional slices"),
                 fontsize=17, fontweight="bold", color=INK, y=0.95)

    axL = fig.add_axes([0.06, 0.10, 0.40, 0.74])
    scatter(axL, np.ones(96, bool), PRIMARY, L("전체(96시간 전부)", "overall (all 96 hours)"))
    axL.set_xlabel(L("온도", "temperature"), fontsize=11, color=MUTED)
    axL.set_ylabel(L("수요", "demand"), fontsize=11, color=MUTED)

    if state == "overall":
        axR = fig.add_axes([0.55, 0.10, 0.40, 0.74])
        scatter(axR, np.ones(96, bool), PRIMARY,
                L("같은 데이터(slice 버튼을 눌러 보세요)", "same data (press a slice button)"))
        axR.set_xlabel(L("온도", "temperature"), fontsize=11, color=MUTED)
    elif state == "by-season":
        cols = [PRIMARY, GREEN, ORANGE, PURPLE]
        pos = [[0.55, 0.50, 0.19, 0.34], [0.76, 0.50, 0.19, 0.34],
               [0.55, 0.10, 0.19, 0.34], [0.76, 0.10, 0.19, 0.34]]
        for s in range(4):
            ax = fig.add_axes(pos[s])
            scatter(ax, season == s, cols[s], seasons[s])
            if s in (2, 3):
                ax.set_xlabel(L("온도", "temp"), fontsize=9, color=MUTED)
    else:  # by-workingday
        for k, (lab, msk, col) in enumerate(
                [(L("근무일", "workingday"), working == 1, PRIMARY),
                 (L("비근무일", "non-working"), working == 0, ORANGE)]):
            ax = fig.add_axes([0.55 + k * 0.21, 0.10, 0.19, 0.74])
            scatter(ax, msk, col, lab)
            ax.set_xlabel(L("온도", "temp"), fontsize=9, color=MUTED)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print("rendered", state)


if __name__ == "__main__":
    for s in ["overall", "by-season", "by-workingday"]:
        render(s)

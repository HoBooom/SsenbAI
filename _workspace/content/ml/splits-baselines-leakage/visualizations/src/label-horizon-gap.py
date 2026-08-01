#!/usr/bin/env python3
"""label-horizon-gap — 라벨 지평(horizon) 누수와 gap 밴드 2상태 프레임.

상태: no-gap / with-gap.
TRAIN 구간 -> VALIDATION 구간의 타임라인. 학습 후반부 예측시점에서 앞으로 30일
'label horizon' 막대를 그린다.
- no-gap : 후반 train 예측시점의 30일 라벨 막대가 VALIDATION 구간으로 침범 -> 겹침(ORANGE)
           "OVERLAP: future label leaks".
- with-gap: train과 validation 사이에 빈 GAP 밴드(>=30d) 삽입 -> 막대가 validation 전에 끝남
           "gap >= 30d, no overlap".
디자인: tools/viz/DESIGN.md — 각진·고대비 굵은 잉크 테두리·강조 위계·가운데 정렬.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en)의 두 번째 인자로 보존하며
VIZ_LANG=en으로 재실행하면 영어 자산이 나온다.
1280x720 고정, bbox_inches 미사용.
실행: python3 label-horizon-gap.py  → ../frames/label-horizon-gap/{state}.webp
"""
from pathlib import Path

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrow

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L, use_korean_font  # noqa: E402

use_korean_font()
plt.rcParams["axes.unicode_minus"] = False

CANVAS = "#ffffff"
INK = "#37352f"
PRIMARY = "#2a6fdb"; PRIMARY_FILL = "#e3ecfb"
ORANGE = "#e07b16"; ORANGE_FILL = "#f8e8d4"
MUTED = "#787774"; FAINT = "#D3D1CB"

OUT = Path(__file__).resolve().parent.parent / "frames" / "label-horizon-gap"

HORIZON = 30                      # 고정 라벨 지평 (days)
PRED_DAYS = [40, 48, 56, 62]     # 학습 후반부 예측시점 (day)
TRAIN = (5, 65)                  # 두 상태 공통 train 구간

# day -> x 좌표 매핑: day 0..140 -> x 1.0..15.0
DAY_MIN, DAY_MAX = 0, 140
XL, XR = 1.0, 15.0


def dx(day):
    return XL + (day - DAY_MIN) / (DAY_MAX - DAY_MIN) * (XR - XL)


def band(ax, d0, d1, y, h, fill, edge, lw=2.6):
    ax.add_patch(Rectangle((dx(d0), y - h / 2), dx(d1) - dx(d0), h, facecolor=fill,
                           edgecolor=edge, linewidth=lw, zorder=2, joinstyle="miter"))


def render(state):
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor(CANVAS)

    if state == "no-gap":
        valid = (65, 125)
        gap = None
    else:
        gap = (65, 100)          # 35d 빈 GAP 밴드 (>=30d)
        valid = (100, 140)

    y_region = 5.4               # region 밴드 y
    hR = 1.5
    y_bar0 = 3.55                # 라벨 막대 시작 y (아래로 쌓임)
    bar_h = 0.42
    bar_gap = 0.14

    # 제목
    ax.text(8.0, 8.35,
            L("라벨 지평(label horizon) = %dd      (%s)",
              "LABEL HORIZON = %dd      (%s)") % (HORIZON, state), ha="center",
            va="center", fontsize=22, color=INK, fontweight="bold")

    # region 밴드
    band(ax, *TRAIN, y_region, hR, PRIMARY_FILL, PRIMARY, 2.8)
    ax.text((dx(TRAIN[0]) + dx(TRAIN[1])) / 2, y_region, L("학습(train)", "TRAIN"),
            ha="center", va="center", fontsize=17, color=PRIMARY, fontweight="bold")
    if gap:
        band(ax, *gap, y_region, hR, CANVAS, FAINT, 2.2)
        ax.text((dx(gap[0]) + dx(gap[1])) / 2, y_region,
                L("간격\n>= 30d", "GAP\n>= 30d"), ha="center",
                va="center", fontsize=13.5, color=MUTED, fontweight="bold")
    band(ax, *valid, y_region, hR, ORANGE_FILL, ORANGE, 2.8)
    ax.text((dx(valid[0]) + dx(valid[1])) / 2, y_region,
            L("검증(validation)", "VALIDATION"), ha="center",
            va="center", fontsize=17, color=ORANGE, fontweight="bold")

    # validation 시작 경계선
    ax.plot([dx(valid[0]), dx(valid[0])], [1.5, y_region + hR / 2 + 0.35],
            color=ORANGE, lw=2.2, ls=(0, (5, 3)), zorder=1)

    overlap_seen = False
    for k, pd in enumerate(PRED_DAYS):
        yb = y_bar0 - k * (bar_h + bar_gap)
        end = pd + HORIZON
        # 예측 시점 점
        ax.plot(dx(pd), yb, "o", ms=8, color=INK, zorder=4)
        # 라벨 막대 (pd -> pd+HORIZON)
        ov_start = max(pd, valid[0])
        if end > valid[0]:               # validation 구간과 겹침
            overlap_seen = True
            # 겹침 이전(정상) 구간
            if ov_start > pd:
                ax.add_patch(Rectangle((dx(pd), yb - bar_h / 2), dx(ov_start) - dx(pd),
                                       bar_h, facecolor=PRIMARY_FILL, edgecolor=PRIMARY,
                                       linewidth=2.0, zorder=3, joinstyle="miter"))
            # 겹침 구간 (ORANGE 강조)
            ax.add_patch(Rectangle((dx(ov_start), yb - bar_h / 2), dx(end) - dx(ov_start),
                                   bar_h, facecolor=ORANGE, edgecolor=ORANGE,
                                   linewidth=2.4, zorder=3, joinstyle="miter"))
        else:                            # 겹침 없음
            ax.add_patch(Rectangle((dx(pd), yb - bar_h / 2), dx(end) - dx(pd), bar_h,
                                   facecolor=PRIMARY_FILL, edgecolor=PRIMARY,
                                   linewidth=2.0, zorder=3, joinstyle="miter"))
    ax.text(dx(PRED_DAYS[0]) - 0.15, y_bar0 + 0.55,
            L("라벨 구간 = %dd  ->", "label window = %dd  ->") % HORIZON,
            ha="left", va="center", fontsize=12.5, color=MUTED, fontweight="bold")

    # 하단 주석
    if overlap_seen:
        ax.text(8.0, 1.05, L("겹침: 미래 라벨이 새어 들어옵니다",
                             "OVERLAP: future label leaks"), ha="center", va="center",
                fontsize=20, color=ORANGE, fontweight="bold")
    else:
        ax.text(8.0, 1.05, L("간격 >= 30d, 겹침 없음", "gap >= 30d, no overlap"),
                ha="center", va="center",
                fontsize=20, color=PRIMARY, fontweight="bold")

    ax.set_xlim(0, 16)
    ax.set_ylim(0, 9)
    ax.axis("off")

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", dpi=100, facecolor=CANVAS)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    for s in ["no-gap", "with-gap"]:
        render(s)

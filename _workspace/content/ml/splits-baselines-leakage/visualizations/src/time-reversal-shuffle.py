#!/usr/bin/env python3
"""time-reversal-shuffle — 시간 순서 분할 vs 무작위 셔플 2상태 프레임.

상태: ordered / shuffled.
12개월 카드(M01..M12)를 TRAIN/TEST 두 행으로 배치한다.
- ordered : 앞 9개월(M01..M09)=TRAIN, 뒤 3개월(M10..M12)=TEST → train.max < test.min (OK).
- shuffled: 고정 셔플로 M11,M12가 TRAIN에, M02,M03가 TEST에 섞임 → train.max > test.min (REVERSED).
디자인: tools/viz/DESIGN.md — 각진 셀·고대비 굵은 잉크 테두리·정사각·가운데 정렬·강조 위계.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en)의 두 번째 인자로 보존하며
VIZ_LANG=en으로 재실행하면 영어 자산이 나온다. 1280x720 고정, bbox_inches 미사용.
실행: python3 time-reversal-shuffle.py  → ../frames/time-reversal-shuffle/{state}.webp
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "time-reversal-shuffle"

# 고정 월별 수요 픽스처 (month 1..12)
DEMAND = {1: 120, 2: 130, 3: 110, 4: 140, 5: 155, 6: 170,
          7: 180, 8: 175, 9: 160, 10: 150, 11: 135, 12: 190}

SPLITS = {
    "ordered": {
        "train": [1, 2, 3, 4, 5, 6, 7, 8, 9],
        "test": [10, 11, 12],
        "bad": set(),
        "title": L("순서 유지  분할", "ORDERED  SPLIT"),
        "note": L(r"train.max = M09  $<$  test.min = M10    (정상)",
                  r"train.max = M09  $<$  test.min = M10    (OK)"),
        "note_col": PRIMARY,
    },
    "shuffled": {
        "train": [4, 11, 1, 7, 12, 5, 9, 8, 6],
        "test": [2, 10, 3],
        "bad": {11, 12, 2, 3},          # 미래가 train으로 / 과거가 test로
        "title": L("무작위 섞기  분할", "SHUFFLED  SPLIT"),
        "note": L(r"train.max = M12  $>$  test.min = M02    (역전)",
                  r"train.max = M12  $>$  test.min = M02    (REVERSED)"),
        "note_col": ORANGE,
    },
}

CW = 1.28          # card width/height (square)
GAP = 0.14
X0 = 2.55          # first card left x


def card(ax, idx, month, y, base_col, base_fill, bad):
    x = X0 + idx * (CW + GAP)
    if bad:
        edge, fill, tcol, lw = ORANGE, ORANGE_FILL, ORANGE, 3.2
    else:
        edge, fill, tcol, lw = base_col, base_fill, base_col, 2.6
    ax.add_patch(Rectangle((x, y - CW / 2), CW, CW, facecolor=fill, edgecolor=edge,
                           linewidth=lw, zorder=2, joinstyle="miter"))
    ax.text(x + CW / 2, y + CW / 2 - 0.26, f"M{month:02d}", ha="center", va="center",
            fontsize=12, color=MUTED, fontweight="bold", zorder=3)
    ax.text(x + CW / 2, y - 0.14, str(DEMAND[month]), ha="center", va="center",
            fontsize=21, color=tcol, fontweight="bold", zorder=3)
    if bad:
        ax.text(x + CW - 0.16, y + CW / 2 - 0.02, "!", ha="center", va="center",
                fontsize=16, color=ORANGE, fontweight="bold", zorder=4)


def render(state):
    cfg = SPLITS[state]
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor(CANVAS)

    y_train, y_test = 5.95, 3.35

    # 제목
    ax.text(8.0, 8.45, cfg["title"], ha="center", va="center",
            fontsize=23, color=INK, fontweight="bold")
    ax.text(8.0, 7.75, L("월별 수요 카드 12개  (M01 = 가장 이른 달, M12 = 가장 늦은 달)",
                         "12 monthly demand cards  (M01 = earliest, M12 = latest)"),
            ha="center", va="center", fontsize=13.5, color=MUTED, fontweight="bold")

    # 행 라벨
    ax.text(2.15, y_train, L("학습(train)", "TRAIN"), ha="right", va="center", fontsize=16,
            color=PRIMARY, fontweight="bold")
    ax.text(2.15, y_test, L("테스트(test)", "TEST"), ha="right", va="center", fontsize=16,
            color=ORANGE, fontweight="bold")

    for i, m in enumerate(cfg["train"]):
        card(ax, i, m, y_train, PRIMARY, PRIMARY_FILL, m in cfg["bad"])
    for i, m in enumerate(cfg["test"]):
        card(ax, i, m, y_test, ORANGE, ORANGE_FILL, m in cfg["bad"])

    # 하단 주석
    ax.text(8.0, 1.35, cfg["note"], ha="center", va="center", fontsize=20,
            color=cfg["note_col"], fontweight="bold")

    ax.set_xlim(0, 16)
    ax.set_ylim(0, 9)
    ax.axis("off")

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", dpi=100, facecolor=CANVAS)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    for s in ["ordered", "shuffled"]:
        render(s)

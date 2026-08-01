#!/usr/bin/env python3
"""scaler-crossing-split — fit_transform 순서가 만드는 누수 2상태 프레임 (leakage-catalog).

상태: wrong / right.
고정: train/test 값과 split. 변하는 것: 연산 순서.
tiny array : TRAIN=[2,4,6] (mean 4), TEST=[8,10] (mean 9), ALL mean=6.
 - wrong: [ALL DATA] -> [scaler.fit_transform] -> [split].
          ORANGE arrow: TEST mean(9) -> scaler box. "test mean leaks into scaler".
          all-data mean 6 은 test 에 오염됨.
 - right: [split] -> [scaler.fit(TRAIN)] -> [transform TRAIN] + [transform TEST].
          test box 는 transform 만 받음(fit 로 가는 화살표 없음). "train-only fit".
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en)의 두 번째 인자로 보존하며
VIZ_LANG=en으로 재실행하면 영어 자산이 나온다.
1280x720, bbox_inches 미사용. 두 상태 동일 캔버스(고정 xlim/ylim).
실행: .venv/bin/python scaler-crossing-split.py -> ../frames/scaler-crossing-split/{state}.webp
"""
from pathlib import Path

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L, use_korean_font  # noqa: E402

use_korean_font()
plt.rcParams["axes.unicode_minus"] = False

CANVAS = "#ffffff"
INK = "#37352f"
PRIMARY = "#2a6fdb"; PRIMARY_FILL = "#e3ecfb"
ORANGE = "#e07b16"; ORANGE_FILL = "#f8e8d4"
MUTED = "#787774"; FAINT = "#D3D1CB"

OUT = Path(__file__).resolve().parent.parent / "frames" / "scaler-crossing-split"


def box(ax, cx, cy, w, h, lines, face=CANVAS, edge=INK, tcol=INK, lw=2.6, fs=15):
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, facecolor=face,
                           edgecolor=edge, linewidth=lw, joinstyle="miter", zorder=2))
    n = len(lines)
    for i, ln in enumerate(lines):
        yy = cy + (n - 1) / 2 * 0.45 - i * 0.45
        ax.text(cx, yy, ln, ha="center", va="center", fontsize=fs,
                color=tcol, fontweight="bold", zorder=3)


def arrow(ax, p0, p1, color=INK, lw=2.8, style="-|>", ms=20):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=ms,
                                 color=color, linewidth=lw, zorder=3))


def render(state):
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_position([0, 0, 1, 1])

    if state == "wrong":
        title = L("잘못된 순서:  스케일링  ->  분할   (fit이 전체를 봅니다)",
                  "WRONG:  scale  ->  split   (fit sees everything)")
        tcolor = ORANGE
        yb = 5.4
        box(ax, 2.6, yb, 3.0, 1.7,
            [L("전체 데이터", "ALL DATA"), "[2,4,6, 8,10]",
             L("평균 = 6", "mean = 6")], fs=15)
        box(ax, 7.9, yb, 3.2, 1.7, [L("스케일러(scaler)", "scaler"), ".fit_transform"],
            face=ORANGE_FILL, edge=ORANGE, tcol=ORANGE, lw=3.0, fs=17)
        box(ax, 13.1, yb, 2.9, 1.7,
            [L("분할", "split"), L("학습 / 테스트", "train / test")], fs=15)
        arrow(ax, (4.15, yb), (6.25, yb))
        arrow(ax, (9.55, yb), (11.6, yb))
        # TEST mean 노드 + 오염 화살표
        box(ax, 7.9, 2.5, 3.0, 1.3,
            [L("테스트 = [8,10]", "TEST = [8,10]"), L("평균 = 9", "mean = 9")],
            face=CANVAS, edge=ORANGE, tcol=ORANGE, lw=2.6, fs=14)
        arrow(ax, (7.9, 3.2), (7.9, 4.5), color=ORANGE, lw=3.2)
        ax.text(8.35, 3.85, L("테스트 평균이", "test mean leaks"), ha="left",
                va="center", fontsize=14, color=ORANGE, fontweight="bold")
        ax.text(8.35, 3.45, L("스케일러로 새어듭니다", "into scaler"), ha="left",
                va="center", fontsize=14, color=ORANGE, fontweight="bold")
        ax.text(8.0, 1.15, L("스케일러 통계를 학습+테스트로 계산  ->  누수",
                             "scaler statistics computed on train+test  ->  LEAK"),
                ha="center", va="center", fontsize=18, color=ORANGE, fontweight="bold")
    else:  # right
        title = L("올바른 순서:  분할  ->  fit(TRAIN)  ->  transform",
                  "RIGHT:  split  ->  fit(TRAIN)  ->  transform")
        tcolor = PRIMARY
        box(ax, 2.4, 4.6, 2.8, 1.7,
            [L("분할", "split"), L("학습 / 테스트", "train / test")], fs=15)
        box(ax, 7.4, 4.6, 3.3, 1.7,
            ["scaler.fit(TRAIN)", L("학습 평균 = 4", "train mean = 4")],
            face=PRIMARY_FILL, edge=PRIMARY, tcol=PRIMARY, lw=3.0, fs=15)
        box(ax, 12.9, 6.4, 3.0, 1.4, ["transform", L("학습", "TRAIN")],
            face=PRIMARY_FILL, edge=PRIMARY, tcol=PRIMARY, lw=2.6, fs=15)
        box(ax, 12.9, 2.8, 3.0, 1.4, ["transform", L("테스트", "TEST")], fs=15)
        arrow(ax, (3.8, 4.6), (5.7, 4.6))
        arrow(ax, (9.1, 5.0), (11.4, 6.2), color=PRIMARY)
        arrow(ax, (9.1, 4.2), (11.4, 3.1), color=PRIMARY)
        ax.text(7.4, 3.15, L("학습만으로 fit", "train-only fit"), ha="center",
                va="center", fontsize=15, color=PRIMARY, fontweight="bold")
        # TEST 는 transform 만: fit 로 향하는 화살표 없음 (명시)
        ax.text(12.9, 1.75, L("테스트: transform만  --  fit으로 가는 경로 없음",
                              "TEST: transform only  --  no path into fit"),
                ha="center", va="center", fontsize=14, color=MUTED, fontweight="bold")
        ax.text(8.0, 0.95, L("테스트가 스케일러 fit에 닿지 않습니다  ->  안전",
                             "test never touches the scaler fit  ->  safe"),
                ha="center", va="center", fontsize=18, color=PRIMARY, fontweight="bold")

    ax.text(8.0, 8.3, title, ha="center", va="center", fontsize=20,
            color=tcolor, fontweight="bold")

    ax.set_xlim(0, 16)
    ax.set_ylim(0, 9)
    ax.axis("off")

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", dpi=100, facecolor=CANVAS)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    for s in ["wrong", "right"]:
        render(s)

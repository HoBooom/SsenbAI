#!/usr/bin/env python3
"""seed-scatter — one score is one sample from a distribution (section: generalization-diagnostics).

상태: all-seeds / best-only.
WDBC, split & forest seed = 0..9 (data/model 고정, seed만 변함).
measured accuracy per seed 0..9:
  [0.944,0.937,0.958,0.972,0.951,0.965,0.965,0.958,0.979,0.951]
  mean 0.958, std 0.012, range 0.937 .. 0.979
- all-seeds : 10점 전부 + mean 0.958 선 + +/-0.012 band  (정직한 보고).
- best-only : 0.979 한 점만 강조, 분포는 회색, ORANGE "cherry-picked - misleading" 경고.
축/스케일 공통 고정.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en)의 두 번째 인자로 보존하며
VIZ_LANG=en으로 재실행하면 영어 자산이 나온다.
1280x720 고정, bbox_inches 미사용.
실행: .venv/bin/python seed-scatter.py  → ../frames/seed-scatter/{state}.webp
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "seed-scatter"

SCORES = [0.944, 0.937, 0.958, 0.972, 0.951, 0.965, 0.965, 0.958, 0.979, 0.951]
MEAN = 0.958
STD = 0.012
BEST_IDX = SCORES.index(0.979)          # seed 8

# accuracy axis
AX0, AX1 = 0.930, 0.985
PX0, PX1 = 3.3, 14.2


def mx(a):
    return PX0 + (a - AX0) / (AX1 - AX0) * (PX1 - PX0)


def yrow(k):
    return 6.35 - k * 0.44                # seed 0 top .. seed 9 bottom


def render(state):
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 16); ax.set_ylim(0, 9); ax.axis("off")

    best = (state == "best-only")

    # 제목
    if best:
        ax.text(8.0, 8.45, L("가장 좋은 seed만 골라내기", "Cherry-picking the best seed"),
                ha="center", va="center",
                fontsize=22, color=ORANGE, fontweight="bold")
        ax.text(8.0, 7.82, L("0.979만 보고하면 퍼짐이 숨습니다",
                             "reporting only 0.979 hides the spread"),
                ha="center", va="center", fontsize=13.5, color=MUTED, fontweight="bold")
    else:
        ax.text(8.0, 8.45, L("점수 하나는 분포에서 뽑은 표본 하나입니다",
                             "One score is one sample from a distribution"),
                ha="center", va="center", fontsize=22, color=INK, fontweight="bold")
        ax.text(8.0, 7.82, L("고정: 데이터 / 모델        변함: 분할·forest seed 0..9",
                             "fixed: data / model        varies: split & forest seed 0..9"),
                ha="center", va="center", fontsize=13.5, color=MUTED, fontweight="bold")

    ytop, ybot = yrow(0) + 0.35, yrow(9) - 0.35

    # +/- std band + mean line
    band_col = ORANGE_FILL if not best else "#E9E9E7"
    mean_col = PRIMARY if not best else FAINT
    if not best:
        x_lo, x_hi = mx(MEAN - STD), mx(MEAN + STD)
        ax.add_patch(Rectangle((x_lo, ybot), x_hi - x_lo, ytop - ybot,
                               facecolor=PRIMARY_FILL, edgecolor="none",
                               alpha=0.7, zorder=1))
    ax.plot([mx(MEAN), mx(MEAN)], [ybot, ytop], color=mean_col, lw=3.0,
            zorder=2, linestyle=(0, (1, 0)) if not best else (0, (4, 3)))

    # x axis
    ax.plot([PX0, PX1], [ybot - 0.15, ybot - 0.15], color=INK, lw=2.2, zorder=3)
    a = 0.93
    while a <= AX1 + 1e-9:
        ax.plot([mx(a), mx(a)], [ybot - 0.15, ybot - 0.3], color=INK, lw=1.8, zorder=3)
        ax.text(mx(a), ybot - 0.6, f"{a:.2f}", ha="center", va="center",
                fontsize=12, color=MUTED, fontweight="bold")
        a = round(a + 0.01, 2)
    ax.text((PX0 + PX1) / 2, ybot - 0.98, L("테스트 정확도", "test accuracy"),
            ha="center", va="center",
            fontsize=13.5, color=INK, fontweight="bold")

    # points
    for k, s in enumerate(SCORES):
        y = yrow(k)
        x = mx(s)
        is_best = (k == BEST_IDX)
        if best:
            if is_best:
                fc, ec, lw, r = ORANGE_FILL, ORANGE, 3.2, 0.17
                tcol = ORANGE
            else:
                fc, ec, lw, r = CANVAS, FAINT, 1.6, 0.11
                tcol = FAINT
        else:
            fc, ec, lw, r = PRIMARY_FILL, PRIMARY, 2.6, 0.15
            tcol = PRIMARY
        ax.add_patch(plt.Circle((x, y), r, facecolor=fc, edgecolor=ec,
                                linewidth=lw, zorder=4))
        # seed label at left
        slab = MUTED if not (best and not is_best) else FAINT
        ax.text(PX0 - 0.35, y, f"seed {k}", ha="right", va="center",
                fontsize=11.5, color=slab, fontweight="bold")
        # value label for best-only highlight
        if best and is_best:
            ax.text(x + 0.32, y, "0.979", ha="left", va="center",
                    fontsize=15, color=ORANGE, fontweight="bold", zorder=5)

    # side summary / verdict
    if not best:
        ax.text(mx(MEAN), ytop + 0.35, L("평균 0.958", "mean 0.958"), ha="center",
                va="bottom", fontsize=15, color=PRIMARY, fontweight="bold")
        ax.text(8.0, 0.42,
                L("범위 0.937 - 0.979와 평균 0.958을 보고합니다  (+/- std 0.012)",
                  "report the range 0.937 - 0.979  and mean 0.958  (+/- std 0.012)"),
                ha="center", va="center", fontsize=15.5, color=INK, fontweight="bold")
    else:
        ax.text(8.0, 0.42, L("유리한 것만 골라냄  -  오해를 유발합니다",
                             "cherry-picked  -  misleading"),
                ha="center", va="center", fontsize=20, color=ORANGE, fontweight="bold")

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", dpi=100, facecolor=CANVAS)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    for s in ["all-seeds", "best-only"]:
        render(s)

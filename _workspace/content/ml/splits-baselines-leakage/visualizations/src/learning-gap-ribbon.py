#!/usr/bin/env python3
"""learning-gap-ribbon — train-valid gap as diagnostic (section: generalization-diagnostics).

상태: train-view / valid-view / gap-view.
WDBC 3-size 학습곡선(StandardScaler+LogisticRegression, cv=5, seed 42).
x = train size 91,227,455 (linear). y = accuracy.
  train = [0.993, 0.988, 0.989]
  valid = [0.972, 0.974, 0.981]
  gap   = [0.022, 0.014, 0.009]   (shrinks as train size grows)
- train-view : train 곡선 파랑 볼드, valid 옅게.
- valid-view : valid 곡선 주황 볼드, train 옅게.
- gap-view   : 두 곡선 사이 리본 채움 + per-size gap 주석.
축/스케일은 세 상태 공통 고정.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en)의 두 번째 인자로 보존하며
VIZ_LANG=en으로 재실행하면 영어 자산이 나온다.
1280x720 고정, bbox_inches 미사용.
실행: .venv/bin/python learning-gap-ribbon.py  → ../frames/learning-gap-ribbon/{state}.webp
"""
from pathlib import Path

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L, use_korean_font  # noqa: E402

use_korean_font()
plt.rcParams["axes.unicode_minus"] = False

CANVAS = "#ffffff"
INK = "#37352f"
PRIMARY = "#2a6fdb"; PRIMARY_FILL = "#e3ecfb"
ORANGE = "#e07b16"; ORANGE_FILL = "#f8e8d4"
MUTED = "#787774"; FAINT = "#D3D1CB"

OUT = Path(__file__).resolve().parent.parent / "frames" / "learning-gap-ribbon"

SIZES = [91, 227, 455]
TRAIN = [0.993, 0.988, 0.989]
VALID = [0.972, 0.974, 0.981]
GAP = [0.022, 0.014, 0.009]

# plot box in 16x9 canvas coords
PX0, PX1 = 2.9, 14.0
PY0, PY1 = 1.7, 6.5
A0, A1 = 0.950, 1.000          # accuracy axis range


def mx(n):
    return PX0 + (n - SIZES[0]) / (SIZES[-1] - SIZES[0]) * (PX1 - PX0)


def my(a):
    return PY0 + (a - A0) / (A1 - A0) * (PY1 - PY0)


def render(state):
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 16); ax.set_ylim(0, 9); ax.axis("off")

    # 제목
    titles = {
        "train-view": L("학습 정확도 vs 학습 데이터 크기",
                        "Train accuracy vs train size"),
        "valid-view": L("검증 정확도 vs 학습 데이터 크기",
                        "Validation accuracy vs train size"),
        "gap-view":   L("데이터가 늘면 학습-검증 격차가 줄어듭니다",
                        "Train - Valid gap shrinks as data grows"),
    }
    ax.text(8.0, 8.45, titles[state], ha="center", va="center",
            fontsize=22, color=INK, fontweight="bold")
    ax.text(8.0, 7.82, L("고정: WDBC 3개 크기 점수 (seed 42)",
                         "fixed: WDBC 3-size scores (seed 42)"),
            ha="center", va="center", fontsize=13.5, color=MUTED, fontweight="bold")

    # y gridlines + labels
    a = A0
    while a <= A1 + 1e-9:
        yy = my(a)
        ax.plot([PX0, PX1], [yy, yy], color=FAINT, lw=1.2, zorder=1)
        ax.text(PX0 - 0.25, yy, f"{a:.2f}", ha="right", va="center",
                fontsize=12, color=MUTED, fontweight="bold")
        a = round(a + 0.01, 2)

    # axes
    ax.plot([PX0, PX0], [PY0, PY1], color=INK, lw=2.2, zorder=3)
    ax.plot([PX0, PX1], [PY0, PY0], color=INK, lw=2.2, zorder=3)
    ax.text((PX0 + PX1) / 2, PY0 - 0.85, L("학습 데이터 크기 (n)", "train size (n)"),
            ha="center", va="center",
            fontsize=13.5, color=INK, fontweight="bold")
    ax.text(PX0 - 1.05, (PY0 + PY1) / 2, L("정확도(accuracy)", "accuracy"),
            ha="center", va="center",
            fontsize=13.5, color=INK, fontweight="bold", rotation=90)
    for n in SIZES:
        ax.plot([mx(n), mx(n)], [PY0, PY0 - 0.12], color=INK, lw=2.2, zorder=3)
        ax.text(mx(n), PY0 - 0.42, str(n), ha="center", va="center",
                fontsize=13, color=INK, fontweight="bold")

    txp = [mx(n) for n in SIZES]
    typ = [my(v) for v in TRAIN]
    vyp = [my(v) for v in VALID]

    # emphasis
    if state == "train-view":
        tr_col, tr_lw, tr_a = PRIMARY, 4.2, 1.0
        va_col, va_lw, va_a = FAINT, 2.2, 1.0
    elif state == "valid-view":
        tr_col, tr_lw, tr_a = FAINT, 2.2, 1.0
        va_col, va_lw, va_a = ORANGE, 4.2, 1.0
    else:  # gap-view
        tr_col, tr_lw, tr_a = PRIMARY, 3.4, 1.0
        va_col, va_lw, va_a = ORANGE, 3.4, 1.0
        # ribbon fill between curves
        poly = txp + txp[::-1]
        polyy = typ + vyp[::-1]
        ax.add_patch(Polygon(list(zip(poly, polyy)), closed=True,
                             facecolor=ORANGE_FILL, edgecolor="none",
                             alpha=0.75, zorder=2))

    # curves
    ax.plot(txp, typ, color=tr_col, lw=tr_lw, alpha=tr_a, zorder=4,
            solid_capstyle="round")
    ax.plot(txp, vyp, color=va_col, lw=va_lw, alpha=va_a, zorder=4,
            solid_capstyle="round")
    for x, y, c in zip(txp, typ, [tr_col] * 3):
        ax.add_patch(Rectangle((x - 0.09, y - 0.09), 0.18, 0.18, facecolor=c,
                               edgecolor=INK, linewidth=1.4, zorder=5, joinstyle="miter"))
    for x, y, c in zip(txp, vyp, [va_col] * 3):
        ax.add_patch(Rectangle((x - 0.09, y - 0.09), 0.18, 0.18, facecolor=c,
                               edgecolor=INK, linewidth=1.4, zorder=5, joinstyle="miter"))

    # curve labels — near first point (left), clear of right-edge gap number
    lab_tr_col = PRIMARY if state != "valid-view" else MUTED
    lab_va_col = ORANGE if state != "train-view" else MUTED
    ax.text(txp[0] + 0.2, typ[0] + 0.28, L("학습", "train"), ha="left", va="bottom",
            fontsize=15, color=lab_tr_col, fontweight="bold")
    ax.text(txp[0] + 0.2, vyp[0] - 0.28, L("검증", "valid"), ha="left", va="top",
            fontsize=15, color=lab_va_col, fontweight="bold")

    # gap annotations
    if state == "gap-view":
        for x, ty, vy, g in zip(txp, typ, vyp, GAP):
            midy = (ty + vy) / 2
            ax.plot([x, x], [vy, ty], color=INK, lw=1.6, zorder=4)
            ax.text(x + 0.18, midy, f"{g:.3f}", ha="left", va="center",
                    fontsize=13.5, color=ORANGE, fontweight="bold", zorder=6)
        ax.text(8.0, 7.15, L("격차(gap)  0.022  ->  0.014  ->  0.009",
                             "gap  0.022  ->  0.014  ->  0.009"),
                ha="center", va="center", fontsize=17, color=ORANGE, fontweight="bold")

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", dpi=100, facecolor=CANVAS)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    for s in ["train-view", "valid-view", "gap-view"]:
        render(s)

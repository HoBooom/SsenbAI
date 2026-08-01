#!/usr/bin/env python3
"""stratify-ratio-mirror — stratification mirrors the class ratio into small eval sets (2 states).

States: random / stratified.
Fixture: 16 zeros + 4 ones (whole = 20 rows, pos ratio 0.200). test_size=0.25 -> train 15, test 5.
Measured (venv sklearn, seed 10):
  random     : TRAIN pos=4 (15 rows, 4/15=0.267)   TEST pos=0 (5 rows, 0/5=0.000  <- ORANGE alert)
  stratified : TRAIN pos=3 (15 rows, 3/15=0.200)   TEST pos=1 (5 rows, 1/5=0.200)
Three stacked horizontal bars per state (WHOLE / TRAIN / TEST), each normalized to full width and
split by class-0 (faint) vs class-1 (blue) proportion; segment counts + pos-ratio annotated.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en)의 두 번째 인자로 보존하며
VIZ_LANG=en으로 재실행하면 영어 자산이 나온다. 1280x720 px.
Run: .venv/bin/python stratify-ratio-mirror.py -> ../frames/stratify-ratio-mirror/{state}.webp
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

CANVAS = "#ffffff"; INK = "#37352f"
PRIMARY = "#2a6fdb"; PRIMARY_FILL = "#e3ecfb"
ORANGE = "#e07b16"; ORANGE_FILL = "#f8e8d4"
MUTED = "#787774"; FAINT = "#D3D1CB"; FAINT_FILL = "#F7F6F3"

OUT = Path(__file__).resolve().parent.parent / "frames" / "stratify-ratio-mirror"

# (n_zeros, n_ones) per bar, per state
DATA = {
    "random":     {"WHOLE": (16, 4), "TRAIN": (11, 4), "TEST": (5, 0)},
    "stratified": {"WHOLE": (16, 4), "TRAIN": (12, 3), "TEST": (4, 1)},
}
ORDER = ["WHOLE", "TRAIN", "TEST"]
ROW_LABEL = {
    "WHOLE": L("전체", "WHOLE"),
    "TRAIN": L("학습", "TRAIN"),
    "TEST": L("테스트", "TEST"),
}


def bar(ax, x0, y, w, h, n0, n1):
    total = n0 + n1
    ratio = n1 / total
    alert = (n1 == 0)
    if n1:
        w0 = w * (n0 / total)
        w1 = w * ratio
        # class-0 segment (faint)
        ax.add_patch(Rectangle((x0, y - h / 2), w0, h, facecolor=FAINT_FILL,
                               edgecolor=INK, linewidth=2.4, zorder=2, joinstyle="miter"))
        ax.text(x0 + w0 / 2, y, f"0 x {n0}", ha="center", va="center",
                fontsize=15, color=MUTED, fontweight="bold", zorder=3)
        # class-1 segment (blue)
        ax.add_patch(Rectangle((x0 + w0, y - h / 2), w1, h, facecolor=PRIMARY_FILL,
                               edgecolor=PRIMARY, linewidth=2.8, zorder=2, joinstyle="miter"))
        ax.text(x0 + w0 + w1 / 2, y, f"1 x {n1}", ha="center", va="center",
                fontsize=15, color=PRIMARY, fontweight="bold", zorder=3)
    else:
        # no positives: reserve a fixed empty slot at the right, hatched orange (alert)
        slot = 1.35
        w0 = w - slot
        ax.add_patch(Rectangle((x0, y - h / 2), w0, h, facecolor=FAINT_FILL,
                               edgecolor=INK, linewidth=2.4, zorder=2, joinstyle="miter"))
        ax.text(x0 + w0 / 2, y, f"0 x {n0}", ha="center", va="center",
                fontsize=15, color=MUTED, fontweight="bold", zorder=3)
        ax.add_patch(Rectangle((x0 + w0, y - h / 2), slot, h, facecolor=CANVAS,
                               edgecolor=ORANGE, linewidth=2.8, zorder=2,
                               joinstyle="miter", hatch="///"))
        ax.text(x0 + w0 + slot / 2, y, "1 x 0", ha="center", va="center",
                fontsize=15, color=ORANGE, fontweight="bold", zorder=3)
    # ratio annotation at right
    rcol = ORANGE if alert else INK
    ax.text(x0 + w + 0.4, y, L("양성 비율 = %.3f", "pos ratio = %.3f") % ratio,
            ha="left", va="center",
            fontsize=15.5, color=rcol, fontweight="bold", zorder=3)


def render(state):
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 16); ax.set_ylim(0, 9); ax.set_aspect("auto"); ax.axis("off")

    title = (L("무작위 분할 (seed 10)", "random split (seed 10)") if state == "random"
             else L("계층화 분할 (seed 10)", "stratified split (seed 10)"))
    ax.text(8.0, 8.35, title, ha="center", va="center", fontsize=25,
            color=INK, fontweight="bold")
    ax.text(8.0, 7.6, L(r"전체 $\rightarrow$ 학습(train) $\rightarrow$ 테스트(test) 로 이어지는 클래스 비율",
                        r"class ratio through WHOLE $\rightarrow$ TRAIN $\rightarrow$ TEST"),
            ha="center", va="center", fontsize=15, color=MUTED)

    x0, w, h = 3.4, 7.3, 1.05
    ys = [6.1, 4.2, 2.3]
    for name, y in zip(ORDER, ys):
        n0, n1 = DATA[state][name]
        ax.text(x0 - 0.35, y, ROW_LABEL[name], ha="right", va="center", fontsize=17,
                color=INK, fontweight="bold")
        bar(ax, x0, y, w, h, n0, n1)

    # bottom callout
    if state == "random":
        ax.text(8.0, 0.75, L("테스트에서 양성 클래스가 사라졌습니다:  테스트 양성 비율 = 0.000",
                             "TEST lost the positive class:  test pos ratio = 0.000"),
                ha="center", va="center", fontsize=17, color=ORANGE, fontweight="bold")
    else:
        ax.text(8.0, 0.75, L("모든 단계에서 비율이 유지됩니다:  테스트 양성 비율 = 0.200",
                             "ratio preserved everywhere:  test pos ratio = 0.200"),
                ha="center", va="center", fontsize=17, color=PRIMARY, fontweight="bold")

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", dpi=100, facecolor=CANVAS)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    for s in ["random", "stratified"]:
        render(s)

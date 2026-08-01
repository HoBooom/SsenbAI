#!/usr/bin/env python3
"""split-audit-panel — split-integrity audit cards, 3 seeds (splits-baselines-leakage).

Teaches: audit the SPLIT before you trust any performance gauge. Three cards
(TRAIN / VAL / TEST) show row count and positive-class ratio. Row counts stay
identical across seeds while the target ratio can drift a lot -> a silent,
non-stratified split hazard.

Numbers measured on this venv (NON-stratified three-way split:
  train_test_split(X,y,test_size=0.20,random_state=SEED)
  then split the dev with test_size=0.25,random_state=SEED):
  seed-42: n=341/114/114  pos=0.633/0.614/0.623
  seed-1 : n=341/114/114  pos=0.619/0.649/0.632
  seed-7 : n=341/114/114  pos=0.592/0.711/0.649

States: seed-42 / seed-1 / seed-7. ORANGE flags a ratio that drifts far from
the others (seed-7 VAL 0.711). DESIGN.md: angular, high-contrast.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en)의 두 번째 인자로 보존하며
VIZ_LANG=en으로 재실행하면 영어 자산이 나온다.
Fixed 16x9 canvas -> identical layout across states, only numbers change.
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "split-audit-panel"

LABELS = [L("학습", "TRAIN"), L("검증", "VAL"), L("테스트", "TEST")]
# fixtures: (seed_label, [n...], [pos...], drift_index or None)
DATA = {
    "seed-42": (r"$seed=42$", [341, 114, 114], [0.633, 0.614, 0.623], None),
    "seed-1":  (r"$seed=1$",  [341, 114, 114], [0.619, 0.649, 0.632], None),
    "seed-7":  (r"$seed=7$",  [341, 114, 114], [0.592, 0.711, 0.649], 1),
}

CARD_CX = [3.4, 8.0, 12.6]
CARD_W, CARD_H = 3.6, 4.0
CARD_Y = 2.3


def render(state):
    head, ns, pos, drift = DATA[state]
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor(CANVAS)

    # header
    ax.text(8.0, 8.35, L("분할 점검", "SPLIT AUDIT"), ha="center", va="center", fontsize=25,
            color=INK, fontweight="bold")
    ax.text(8.0, 7.45, head, ha="center", va="center", fontsize=20,
            color=MUTED, fontweight="bold")

    for k in range(3):
        cx = CARD_CX[k]
        x0 = cx - CARD_W / 2
        hot = drift == k
        ec = ORANGE if hot else INK
        title_fc = ORANGE_FILL if hot else PRIMARY_FILL
        title_tc = ORANGE if hot else PRIMARY

        # card body
        ax.add_patch(Rectangle((x0, CARD_Y), CARD_W, CARD_H, facecolor=CANVAS,
                               edgecolor=ec, linewidth=3.0, zorder=2,
                               joinstyle="miter"))
        # title bar
        bar_h = 0.9
        ax.add_patch(Rectangle((x0, CARD_Y + CARD_H - bar_h), CARD_W, bar_h,
                               facecolor=title_fc, edgecolor=ec, linewidth=3.0,
                               zorder=3, joinstyle="miter"))
        ax.text(cx, CARD_Y + CARD_H - bar_h / 2, LABELS[k], ha="center",
                va="center", fontsize=21, color=title_tc, fontweight="bold",
                zorder=4)

        # n
        ax.text(cx, CARD_Y + 2.55, "n =", ha="center", va="center",
                fontsize=15, color=MUTED, fontweight="bold")
        ax.text(cx, CARD_Y + 2.05, str(ns[k]), ha="center", va="center",
                fontsize=27, color=INK, fontweight="bold")

        # pos ratio
        ax.text(cx, CARD_Y + 1.15, L("양성 비율 =", "pos ratio ="), ha="center", va="center",
                fontsize=15, color=MUTED, fontweight="bold")
        pr_tc = ORANGE if hot else INK
        ax.text(cx, CARD_Y + 0.55, f"{pos[k]:.3f}", ha="center", va="center",
                fontsize=27, color=pr_tc, fontweight="bold")

        if hot:
            # drift flag placed in the empty band between n and pos blocks (centered)
            fy = CARD_Y + 1.6
            ax.add_patch(Rectangle((cx - 0.85, fy - 0.25), 0.5, 0.5,
                                   facecolor=ORANGE_FILL, edgecolor=ORANGE,
                                   linewidth=2.4, zorder=4, joinstyle="miter"))
            ax.text(cx - 0.6, fy, "!", ha="center", va="center",
                    fontsize=17, color=ORANGE, fontweight="bold", zorder=5)
            ax.text(cx - 0.05, fy, L("흔들림", "drift"), ha="left", va="center",
                    fontsize=15, color=ORANGE, fontweight="bold", zorder=5)

    # footer note
    ax.text(8.0, 1.3, L(r"$n$은 같음  341/114/114  —  양성 비율의 흔들림을 보십시오",
                        r"same $n$  341/114/114  —  watch $pos$ $ratio$ drift"),
            ha="center", va="center", fontsize=16, color=MUTED, fontweight="bold")

    ax.set_xlim(0, 16)
    ax.set_ylim(0, 9)
    ax.axis("off")

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    for s in ["seed-42", "seed-1", "seed-7"]:
        render(s)

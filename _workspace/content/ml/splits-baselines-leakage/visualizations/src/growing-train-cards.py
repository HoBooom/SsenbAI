#!/usr/bin/env python3
"""growing-train-cards — same-eval-procedure at 3 train sizes (section: generalization-diagnostics).

상태: size-91 / size-227 / size-455.
WDBC learning_curve(train_sizes=[0.2,0.5,1.0], cv=5, shuffle, seed 42) → n = 91 / 227 / 455.
모델/스플리터/시드 고정, train size만 변함. 각 크기에서 모델을 처음부터 refit.
왼쪽: 3개 train 카드 스택(20%/50%/100%). 활성 크기만 파랑 강조.
오른쪽: 활성 카드를 확대해 5-fold valid 점수 칩 + "refit from scratch" + train/valid 평균.

측정값(StandardScaler+LogisticRegression, cv=5, seed 42):
  91  : valid folds [0.947,0.956,1.000,0.974,0.982]  train 0.993 / valid 0.972
  227 : valid folds [0.974,0.974,0.991,0.965,0.965]  train 0.988 / valid 0.974
  455 : valid folds [0.982,0.982,0.974,0.974,0.991]  train 0.989 / valid 0.981

디자인: tools/viz/DESIGN.md — 각진(miter)·고대비 굵은 잉크 테두리·정사각 칩·볼드·중앙정렬.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en)의 두 번째 인자로 보존하며
VIZ_LANG=en으로 재실행하면 영어 자산이 나온다.
1280x720 고정, bbox_inches 미사용.
실행: .venv/bin/python growing-train-cards.py  → ../frames/growing-train-cards/{state}.webp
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "growing-train-cards"

STATES = {
    "size-91":  {"n": 91,  "pct": "20%",  "frac": 0.20,
                 "folds": [0.947, 0.956, 1.000, 0.974, 0.982], "tr": 0.993, "va": 0.972},
    "size-227": {"n": 227, "pct": "50%",  "frac": 0.50,
                 "folds": [0.974, 0.974, 0.991, 0.965, 0.965], "tr": 0.988, "va": 0.974},
    "size-455": {"n": 455, "pct": "100%", "frac": 1.00,
                 "folds": [0.982, 0.982, 0.974, 0.974, 0.991], "tr": 0.989, "va": 0.981},
}
ORDER = ["size-91", "size-227", "size-455"]


def render(state):
    cfg = STATES[state]
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 16); ax.set_ylim(0, 9); ax.axis("off")

    # 제목
    ax.text(8.0, 8.45,
            L("같은 평가 절차  -  학습 데이터 크기마다 모델을 다시 학습",
              "Same eval procedure  -  model refit at each train size"),
            ha="center", va="center", fontsize=21, color=INK, fontweight="bold")
    ax.text(8.0, 7.82,
            L("고정: 모델 / 분할기 / seed        변화: 학습 데이터 크기",
              "fixed: model / splitter / seed        varies: train size"),
            ha="center", va="center", fontsize=13.5, color=MUTED, fontweight="bold")

    # ---- 왼쪽: 3개 train 카드 스택 (크기에 비례한 폭) ----
    ax.text(2.6, 7.4, L("학습 데이터 크기", "train sizes"), ha="center", va="center",
            fontsize=13, color=MUTED, fontweight="bold")
    ys = [6.05, 4.55, 3.05]           # top=20%, bottom=100%
    for k, sid in enumerate(ORDER):
        c = STATES[sid]
        w = 2.4 + 2.6 * c["frac"]
        x0 = 1.0
        y0 = ys[k]
        active = (sid == state)
        if active:
            edge, fill, tcol, lw = PRIMARY, PRIMARY_FILL, PRIMARY, 3.4
        else:
            edge, fill, tcol, lw = FAINT, CANVAS, MUTED, 2.0
        ax.add_patch(Rectangle((x0, y0), w, 1.05, facecolor=fill, edgecolor=edge,
                               linewidth=lw, zorder=2, joinstyle="miter"))
        ax.text(x0 + 0.22, y0 + 0.52, f"{c['pct']}",
                ha="left", va="center", fontsize=17, color=tcol, fontweight="bold")
        ax.text(x0 + w - 0.22, y0 + 0.52, f"n={c['n']}",
                ha="right", va="center", fontsize=16, color=tcol, fontweight="bold")

    # ---- 오른쪽: 활성 카드 확대 ----
    px, py, pw, ph = 6.7, 1.55, 8.5, 5.05
    ax.add_patch(Rectangle((px, py), pw, ph, facecolor=CANVAS, edgecolor=PRIMARY,
                           linewidth=3.6, zorder=2, joinstyle="miter"))
    cx = px + pw / 2

    # 헤더
    ax.text(cx, py + ph - 0.55,
            f"{L('학습', 'TRAIN')}  n={cfg['n']}   ({cfg['pct']})",
            ha="center", va="center", fontsize=22, color=PRIMARY, fontweight="bold")
    ax.text(cx, py + ph - 1.18,
            L("처음부터 다시 학습  ->  5-fold 검증 점수",
              "refit from scratch  ->  5-fold valid scores"),
            ha="center", va="center", fontsize=13.5, color=ORANGE, fontweight="bold")

    # 5-fold 칩
    chip = 1.15
    gap = 0.28
    total = 5 * chip + 4 * gap
    startx = cx - total / 2
    chy = py + 2.05
    for i, fv in enumerate(cfg["folds"]):
        x = startx + i * (chip + gap)
        ax.add_patch(Rectangle((x, chy), chip, chip, facecolor=PRIMARY_FILL,
                               edgecolor=PRIMARY, linewidth=2.6, zorder=3,
                               joinstyle="miter"))
        ax.text(x + chip / 2, chy + chip / 2 + 0.02, f"{fv:.3f}",
                ha="center", va="center", fontsize=14.5, color=PRIMARY, fontweight="bold")
        ax.text(x + chip / 2, chy - 0.28, f"fold {i + 1}",
                ha="center", va="center", fontsize=10.5, color=MUTED, fontweight="bold")

    # train/valid 평균
    ax.text(cx - 2.05, py + 0.62,
            L("학습 평균 = %.3f", "train mean = %.3f") % cfg["tr"],
            ha="center", va="center", fontsize=16, color=INK, fontweight="bold")
    ax.text(cx + 2.05, py + 0.62,
            L("검증 평균 = %.3f", "valid mean = %.3f") % cfg["va"],
            ha="center", va="center", fontsize=16, color=PRIMARY, fontweight="bold")

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", dpi=100, facecolor=CANVAS)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    for s in ORDER:
        render(s)

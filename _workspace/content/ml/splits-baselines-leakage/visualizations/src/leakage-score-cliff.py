#!/usr/bin/env python3
"""leakage-score-cliff — post-outcome 피처가 만드는 가짜 '완벽' 모델 2상태.

상태: honest / with-post-outcome.
고정: synthetic data / split / model. 변하는 것: feature set.
관찰: 타깃을 베낀 post_outcome 피처를 넣으면 test acc 가 1.000 으로 치솟는다(가짜).
결정론 측정(numpy default_rng(42), LogisticRegression, test_size 0.25, random_state 0):
  honest features -> acc 0.567,   + post_outcome (= y + tiny noise) -> acc 1.000.
두 막대: honest(blue) / +post_outcome(orange, 매우 큼). cliff 점프 강조. 동일 캔버스.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en)의 두 번째 인자로 보존하며
VIZ_LANG=en으로 재실행하면 영어 자산이 나온다.
1280x720, bbox_inches 미사용.
실행: .venv/bin/python leakage-score-cliff.py -> ../frames/leakage-score-cliff/{state}.webp
"""
from pathlib import Path

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L, use_korean_font  # noqa: E402

use_korean_font()
plt.rcParams["axes.unicode_minus"] = False

CANVAS = "#ffffff"
INK = "#37352f"
PRIMARY = "#2a6fdb"; PRIMARY_FILL = "#e3ecfb"
ORANGE = "#e07b16"; ORANGE_FILL = "#f8e8d4"
MUTED = "#787774"; FAINT = "#D3D1CB"

OUT = Path(__file__).resolve().parent.parent / "frames" / "leakage-score-cliff"


def measure():
    rng = np.random.default_rng(42)
    n = 600
    X = rng.normal(0, 1, (n, 4))
    logit = 0.25 * X[:, 0] - 0.15 * X[:, 1]
    p = 1 / (1 + np.exp(-logit))
    y = (rng.uniform(0, 1, n) < p).astype(int)
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=0)
    acc_h = LogisticRegression().fit(Xtr, ytr).score(Xte, yte)
    post = y + rng.normal(0, 0.01, n)                 # 타깃 사본 (결과 이후 생성)
    X2 = np.column_stack([X, post])
    Xtr2, Xte2, ytr2, yte2 = train_test_split(X2, y, test_size=0.25, random_state=0)
    acc_p = LogisticRegression().fit(Xtr2, ytr2).score(Xte2, yte2)
    return round(float(acc_h), 3), round(float(acc_p), 3)


ACC_H, ACC_P = measure()   # 0.567, 1.000

YB, YT = 1.5, 7.0          # acc 0 -> YB, acc 1 -> YT
BX_H, BX_P = 5.0, 11.0     # 막대 중심 x
BW = 2.6


def bar_top(acc):
    return YB + acc * (YT - YB)


def draw_bar(ax, cx, acc, label, acc_str, active, color, fill):
    top = bar_top(acc)
    if active:
        face, edge, lw, tcol = fill, color, 3.2, color
        z = 4
    else:
        face, edge, lw, tcol = CANVAS, FAINT, 2.0, MUTED
        z = 2
    ax.add_patch(Rectangle((cx - BW / 2, YB), BW, top - YB, facecolor=face,
                           edgecolor=edge, linewidth=lw, joinstyle="miter", zorder=z))
    ax.text(cx, top + 0.28, acc_str, ha="center", va="bottom", fontsize=26,
            color=tcol, fontweight="bold", zorder=z + 1)
    ax.text(cx, YB - 0.55, label, ha="center", va="top", fontsize=16,
            color=(INK if active else MUTED), fontweight="bold", zorder=z + 1)


def render(state):
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_position([0, 0, 1, 1])

    # y 축 (accuracy 0..1)
    ax.plot([2.6, 2.6], [YB, YT], color=INK, linewidth=2.2, zorder=1)
    for a in (0.0, 0.25, 0.5, 0.75, 1.0):
        yy = bar_top(a)
        ax.plot([2.5, 2.6], [yy, yy], color=INK, linewidth=1.8, zorder=1)
        ax.plot([2.6, 13.4], [yy, yy], color=FAINT, linewidth=0.9, zorder=0)
        ax.text(2.4, yy, "%.2f" % a, ha="right", va="center", fontsize=12,
                color=MUTED, fontweight="bold")
    ax.text(1.75, (YB + YT) / 2, L("테스트 정확도", "test accuracy"), ha="center", va="center",
            fontsize=15, color=INK, fontweight="bold", rotation=90)

    honest_active = state == "honest"

    # honest 막대는 두 상태 모두 활성(blue). post 막대는 with-post-outcome 에서만 활성.
    draw_bar(ax, BX_H, ACC_H, L("정직한 특징", "honest features"), "%.3f" % ACC_H,
             active=True, color=PRIMARY, fill=PRIMARY_FILL)
    draw_bar(ax, BX_P, ACC_P, "+ post_outcome", "%.3f" % ACC_P,
             active=(not honest_active), color=ORANGE, fill=ORANGE_FILL)

    if honest_active:
        ax.text(8.0, 8.35, L("정직한 평가:  약하지만 실제인 모델",
                             "honest evaluation:  a weak but real model"),
                ha="center", va="center", fontsize=20, color=PRIMARY, fontweight="bold")
        ax.text(BX_P, bar_top(ACC_P) + 0.9, L("(타깃 복사 특징을 넣으면 ...)",
                                              "(add a target-copy feature ...)"),
                ha="center", va="bottom", fontsize=14, color=MUTED, fontweight="bold")
    else:
        ax.text(8.0, 8.35, L("post_outcome 추가  ->  가짜 '완벽' 점수",
                             "add post_outcome  ->  fake 'perfect' score"),
                ha="center", va="center", fontsize=20, color=ORANGE, fontweight="bold")
        # cliff 점프 화살표
        ax.add_patch(FancyArrowPatch((BX_H + BW / 2 + 0.15, bar_top(ACC_H)),
                                     (BX_P - BW / 2 - 0.15, bar_top(ACC_P) - 0.1),
                                     arrowstyle="-|>", mutation_scale=24,
                                     color=ORANGE, linewidth=3.2,
                                     connectionstyle="arc3,rad=-0.25", zorder=5))
        ax.text(8.0, bar_top(0.78), L("절벽:  0.567  ->  1.000",
                                      "cliff:  0.567  ->  1.000"),
                ha="center", va="center", fontsize=17, color=ORANGE, fontweight="bold")

    # 하단 주석: 생성 시점 화살표
    ax.text(8.0, 0.55,
            L("post_outcome = y + 작은 잡음   (결과가 나온 뒤에 생성됨)",
              "post_outcome = y + tiny noise   (generated AFTER the outcome)"),
            ha="center", va="center", fontsize=15, color=INK, fontweight="bold")

    ax.set_xlim(0, 16)
    ax.set_ylim(0, 9)
    ax.axis("off")

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", dpi=100, facecolor=CANVAS)
    plt.close(fig)
    print(f"rendered {state}.webp  (honest={ACC_H:.3f}, post={ACC_P:.3f})")


if __name__ == "__main__":
    assert (ACC_H, ACC_P) == (0.567, 1.0), (ACC_H, ACC_P)
    for s in ["honest", "with-post-outcome"]:
        render(s)

#!/usr/bin/env python3
"""cross-entropy-training-states — 학습이 정답 확률을 키워 손실을 낮추는 3상태 프레임.

상태: before(softmax [0.40,0.35,0.25], loss=-log0.40=0.916) / after([0.92,0.05,0.03],
loss=-log0.92=0.083) / loss-curve(-log p 곡선 위에서 두 지점을 잇는 감소 화살표).
학습 포인트: cross-entropy를 별도 공식으로 외우지 않고 '정답 확률을 키우면 손실이
내려간다'(=likelihood 최대화)로 읽기. 다중 상태 → 고정 캔버스 저장.

실행: tools/viz/.venv/bin/python cross-entropy-training-states.py
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, plt  # noqa: E402
import numpy as np  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "frames" / "cross-entropy-training-states"
OUT.mkdir(parents=True, exist_ok=True)

NAMES = ["cat", "dog", "bird"]
X = np.arange(3)
BEFORE = np.array([0.40, 0.35, 0.25])
AFTER = np.array([0.92, 0.05, 0.03])
L_BEFORE = -np.log(0.40)   # 0.916
L_AFTER = -np.log(0.92)    # 0.083


def save(f, name):
    f.savefig(OUT / f"{name}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("saved", name + ".webp")


def style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=12)


def render_bars(name, probs, loss, title, note):
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    style(ax)
    # 정답 클래스(cat)만 파란 강조, 나머지 옅게
    colors = [PRIMARY, FAINT, FAINT]
    edges = [INK, MUTED, MUTED]
    ax.bar(X, probs, width=0.5, color=colors, edgecolor=edges, linewidth=2.4)
    for i, v in enumerate(probs):
        ax.text(i, v + 0.02, f"{v:.2f}", ha="center", va="bottom", fontsize=16,
                color=INK if i == 0 else MUTED,
                fontweight="bold" if i == 0 else "normal")
    ax.text(0, -0.09, "true label", ha="center", va="top", fontsize=13,
            color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.94, title, transform=ax.transAxes, fontsize=20,
            color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.87, note, transform=ax.transAxes, fontsize=14, color=MUTED)
    ax.text(0.97, 0.90, f"loss = -log P(cat) = {loss:.3f}",
            transform=ax.transAxes, ha="right", fontsize=17, color=INK,
            fontweight="bold")
    ax.set_xticks(X)
    ax.set_xticklabels(NAMES, fontsize=14)
    ax.set_xlim(-0.8, 2.8)
    ax.set_ylim(0, 1.28)
    ax.set_ylabel("softmax probability", fontsize=13, color=INK)
    save(f, name)


def render_curve():
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    style(ax)
    p = np.linspace(0.02, 1.0, 600)
    ax.plot(p, -np.log(p), color=INK, linewidth=3.0, zorder=3)
    # 두 지점: 학습 전 -> 학습 후
    ax.plot([0.40], [L_BEFORE], marker="s", markersize=11, color=PRIMARY, zorder=4)
    ax.plot([0.92], [L_AFTER], marker="s", markersize=11, color=PRIMARY, zorder=4)
    ax.annotate("", xy=(0.88, L_AFTER + 0.06), xytext=(0.44, L_BEFORE - 0.02),
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=3.0,
                                mutation_scale=24), zorder=4)
    ax.text(0.70, 1.05, "training pushes P(true) up\n-> loss slides down the curve",
            ha="center", fontsize=15, color=PRIMARY, fontweight="bold")
    ax.annotate("before:  P(cat) = 0.40,  loss = 0.916",
                xy=(0.40, L_BEFORE), xytext=(0.13, 1.75),
                fontsize=14, color=INK, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=INK, lw=1.6))
    ax.annotate("after:  P(cat) = 0.92,  loss = 0.083",
                xy=(0.92, L_AFTER), xytext=(0.28, 0.18),
                fontsize=14, color=INK, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=INK, lw=1.6))
    ax.text(0.03, 0.94, "cross-entropy = -log P(true label)",
            transform=ax.transAxes, fontsize=20, color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.87, "raising the true-label probability IS lowering the loss (MLE)",
            transform=ax.transAxes, fontsize=14, color=MUTED)
    ax.set_xlim(0, 1.04)
    ax.set_ylim(0, 4.1)
    ax.set_xlabel("P(true label)", fontsize=13, color=INK)
    ax.set_ylabel("loss  -log p", fontsize=13, color=INK)
    save(f, "loss-curve")


if __name__ == "__main__":
    render_bars("before", BEFORE, L_BEFORE,
                "before training:  the model is unsure",
                "true label cat gets only 0.40")
    render_bars("after", AFTER, L_AFTER,
                "after training:  probability moved to the true label",
                "true label cat now gets 0.92")
    render_curve()

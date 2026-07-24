#!/usr/bin/env python3
"""pmf-pdf-states — 'PMF는 막대 높이, PDF는 곡선 아래 넓이' 3상태 프레임.

상태: dice-pmf(균등 PMF 막대 6개 — 높이=확률) / bernoulli-pmf(막대 2개, p=0.3)
      / normal-pdf(정규 PDF — 구간 [-1,1] 아래 넓이=확률 0.683, 한 점의 확률=0).
학습 포인트: 이산형은 막대 높이를, 연속형은 구간 넓이를 확률로 읽는다 — 같은 방식으로
읽는 혼동을 해소. 다중 상태 → 고정 캔버스 저장(bbox_inches 미사용).

실행: tools/viz/.venv/bin/python pmf-pdf-states.py
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from vizstyle import CANVAS, INK, PRIMARY, PRIMARY_FILL, MUTED, FAINT, plt  # noqa: E402
import numpy as np  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "frames" / "pmf-pdf-states"
OUT.mkdir(parents=True, exist_ok=True)


def base_axes():
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=11)
    return f, ax


def save(f, name):
    f.savefig(OUT / f"{name}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("saved", name + ".webp")


def render_dice():
    f, ax = base_axes()
    ks = np.arange(1, 7)
    p = np.full(6, 1 / 6)
    bars = ax.bar(ks, p, width=0.62, color=PRIMARY, edgecolor=INK, linewidth=2.4)
    # 막대 하나를 짚어 '높이 = 확률'을 명시
    k_star = 3
    ax.annotate("height = P(X = 3) = 0.167",
                xy=(k_star, 1 / 6), xytext=(4.05, 0.225),
                fontsize=16, color=INK, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=INK, lw=1.8))
    for k, v in zip(ks, p):
        ax.text(k, v + 0.005, "0.167", ha="center", va="bottom",
                fontsize=12, color=MUTED)
    ax.text(0.03, 0.94, "PMF (discrete):  bar height = probability",
            transform=ax.transAxes, fontsize=20, color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.87, "fair dice  P(X = k) = 1/6,   heights sum to 1",
            transform=ax.transAxes, fontsize=14, color=MUTED)
    ax.set_xlim(0.2, 6.8)
    ax.set_ylim(0, 0.26)
    ax.set_xticks(ks)
    ax.set_xlabel("k  (dice face)", fontsize=13, color=INK)
    ax.set_ylabel("P(X = k)", fontsize=13, color=INK)
    save(f, "dice-pmf")


def render_bernoulli():
    f, ax = base_axes()
    xs = np.array([0, 1])
    p = np.array([0.7, 0.3])
    ax.bar(xs, p, width=0.34, color=PRIMARY, edgecolor=INK, linewidth=2.4)
    for x, v in zip(xs, p):
        ax.text(x, v + 0.012, f"{v:.1f}", ha="center", va="bottom",
                fontsize=16, color=INK, fontweight="bold")
    ax.annotate("still bar height = probability",
                xy=(1, 0.3), xytext=(1.02, 0.52),
                fontsize=16, color=INK, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=INK, lw=1.8))
    ax.text(0.03, 0.94, "PMF (discrete):  Bernoulli(p = 0.3)",
            transform=ax.transAxes, fontsize=20, color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.87, "two outcomes only,   0.7 + 0.3 = 1",
            transform=ax.transAxes, fontsize=14, color=MUTED)
    ax.set_xlim(-0.7, 1.9)
    ax.set_ylim(0, 1.0)
    ax.set_xticks(xs)
    ax.set_xlabel("outcome", fontsize=13, color=INK)
    ax.set_ylabel("P(X = outcome)", fontsize=13, color=INK)
    save(f, "bernoulli-pmf")


def render_normal():
    f, ax = base_axes()
    xs = np.linspace(-4, 4, 800)
    ys = np.exp(-0.5 * xs**2) / np.sqrt(2 * np.pi)
    ax.plot(xs, ys, color=PRIMARY, linewidth=3.0, zorder=3)
    # 구간 [-1, 1] 아래 넓이만 칠한다 — 넓이 = 확률
    mask = (xs >= -1) & (xs <= 1)
    ax.fill_between(xs[mask], ys[mask], color=PRIMARY, alpha=0.30, zorder=2)
    for b in (-1, 1):
        ax.plot([b, b], [0, np.exp(-0.5 * b**2) / np.sqrt(2 * np.pi)],
                color=PRIMARY, linewidth=1.6, linestyle=":", zorder=2)
    ax.annotate("area = P(-1 <= X <= 1) = 0.683",
                xy=(0.45, 0.16), xytext=(1.55, 0.30),
                fontsize=16, color=INK, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=INK, lw=1.8))
    # 한 점의 확률은 0 — 점 높이는 확률이 아님
    x0 = -1.6
    y0 = np.exp(-0.5 * x0**2) / np.sqrt(2 * np.pi)
    ax.plot([x0], [y0], marker="s", markersize=8, color=INK, zorder=4)
    ax.annotate("curve height is NOT a probability\nP(X = exactly -1.6) = 0",
                xy=(x0, y0), xytext=(-3.9, 0.28),
                fontsize=13, color=MUTED,
                arrowprops=dict(arrowstyle="->", color=MUTED, lw=1.4))
    ax.text(0.03, 0.94, "PDF (continuous):  area under curve = probability",
            transform=ax.transAxes, fontsize=20, color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.87, "standard normal  N(0, 1)",
            transform=ax.transAxes, fontsize=14, color=MUTED)
    ax.set_xlim(-4.3, 4.3)
    ax.set_ylim(0, 0.46)
    ax.set_xlabel("x", fontsize=13, color=INK)
    ax.set_ylabel("density  f(x)", fontsize=13, color=INK)
    save(f, "normal-pdf")


if __name__ == "__main__":
    render_dice()
    render_bernoulli()
    render_normal()

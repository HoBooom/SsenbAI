#!/usr/bin/env python3
"""log-likelihood-transform-states — 곱 → 로그 합 → 음수(손실) 3상태 프레임.

상태: product(0.9^n이 0으로 붕괴 — 언더플로 위험) / log-sum(n·log0.9 — 곱이 합으로,
안정된 스케일) / negate(로그 가능도 봉우리 vs NLL 골짜기 — 같은 theta=0.7).
학습 포인트: MLE→cross-entropy 연결에서 '왜 로그와 마이너스가 나오나'를 단계로 해소.
다중 상태 → 고정 캔버스 저장(상태별 축이 달라도 픽셀 크기 고정).

실행: tools/viz/.venv/bin/python log-likelihood-transform-states.py
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, plt  # noqa: E402
import numpy as np  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "frames" / "log-likelihood-transform-states"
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


def render_product():
    f, ax = base_axes()
    n = np.arange(1, 101)
    prod = 0.9**n
    ax.plot(n, prod, color=PRIMARY, linewidth=3.2, zorder=3)
    ax.axhline(0, color=FAINT, linewidth=1.4, zorder=1)
    ax.annotate("0.9^100 = 0.000027...\ncloser and closer to 0 -> underflow risk",
                xy=(100, prod[-1]), xytext=(48, 0.42),
                fontsize=15, color=INK, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=INK, lw=1.8))
    ax.plot([100], [prod[-1]], marker="s", markersize=9, color=PRIMARY, zorder=4)
    ax.text(0.03, 0.94, "product of probabilities collapses to 0",
            transform=ax.transAxes, fontsize=20, color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.87, "likelihood = p1 x p2 x ... x pn   (each p = 0.9 here)",
            transform=ax.transAxes, fontsize=14, color=MUTED)
    ax.set_xlim(0, 105)
    ax.set_ylim(-0.04, 1.02)
    ax.set_xlabel("n  (number of observations)", fontsize=13, color=INK)
    ax.set_ylabel("product  0.9^n", fontsize=13, color=INK)
    save(f, "product")


def render_logsum():
    f, ax = base_axes()
    n = np.arange(1, 101)
    logsum = n * np.log(0.9)
    ax.plot(n, logsum, color=PRIMARY, linewidth=3.2, zorder=3)
    ax.axhline(0, color=FAINT, linewidth=1.4, zorder=1)
    ax.annotate("sum of logs = n x log(0.9)\nat n = 100:  -10.5   (stable scale)",
                xy=(100, logsum[-1]), xytext=(40, -4.2),
                fontsize=15, color=INK, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=INK, lw=1.8))
    ax.plot([100], [logsum[-1]], marker="s", markersize=9, color=PRIMARY, zorder=4)
    ax.text(0.03, 0.94, "log turns the product into a sum",
            transform=ax.transAxes, fontsize=20, color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.87,
            "log(p1 x ... x pn) = log p1 + ... + log pn,   argmax unchanged",
            transform=ax.transAxes, fontsize=14, color=MUTED)
    ax.set_xlim(0, 105)
    ax.set_ylim(-12.5, 2.6)
    ax.set_xlabel("n  (number of observations)", fontsize=13, color=INK)
    ax.set_ylabel("log-likelihood  n x log(0.9)", fontsize=13, color=INK)
    save(f, "log-sum")


def render_negate():
    f, ax = base_axes()
    th = np.linspace(0.05, 0.98, 600)
    ll = 7 * np.log(th) + 3 * np.log(1 - th)      # 동전 7앞/3뒤 로그 가능도
    nll = -ll
    ax.plot(th, ll, color=PRIMARY, linewidth=3.2, zorder=3)
    ax.plot(th, nll, color=INK, linewidth=3.2, zorder=3)
    # 봉우리 / 골짜기 — 같은 theta = 0.7
    t_star = 0.7
    ll_star = 7 * np.log(t_star) + 3 * np.log(1 - t_star)
    ax.plot([t_star, t_star], [ll_star, -ll_star], color=MUTED, linewidth=1.6,
            linestyle="--", zorder=2)
    ax.plot([t_star], [ll_star], marker="s", markersize=9, color=PRIMARY, zorder=4)
    ax.plot([t_star], [-ll_star], marker="s", markersize=9, color=INK, zorder=4)
    ax.annotate("log-likelihood: MAXIMIZE  (peak)",
                xy=(t_star, ll_star), xytext=(0.07, -3.2),
                fontsize=14, color=PRIMARY, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.8))
    ax.annotate("negative log-likelihood = LOSS: minimize  (valley)",
                xy=(t_star, -ll_star), xytext=(0.16, 13.5),
                fontsize=14, color=INK, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=INK, lw=1.8))
    ax.text(t_star + 0.03, 0.0, "same theta = 0.7", ha="left", va="center",
            fontsize=14, color=MUTED, fontweight="bold")
    ax.text(0.03, 0.94, "flip the sign:  max problem -> min problem",
            transform=ax.transAxes, fontsize=20, color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.87, "coin data (7 heads / 3 tails)  -  this loss is cross-entropy",
            transform=ax.transAxes, fontsize=14, color=MUTED)
    ax.set_xlim(0, 1.0)
    ax.set_ylim(-30, 30)
    ax.set_xlabel("theta  (probability of heads)", fontsize=13, color=INK)
    ax.set_ylabel("objective value", fontsize=13, color=INK)
    save(f, "negate")


if __name__ == "__main__":
    render_product()
    render_logsum()
    render_negate()

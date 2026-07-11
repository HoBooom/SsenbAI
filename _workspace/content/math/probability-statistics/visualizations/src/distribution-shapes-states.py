#!/usr/bin/env python3
"""distribution-shapes-states — 분포 모양 3상태 프레임 렌더 (content-schema §6.1).

상태: uniform(주사위 이산균등) / normal(정규분포) / bernoulli(베르누이).
각 분포의 실제 확률질량(PMF)·확률밀도(PDF)를 계산해 그린다(장식 아님).
학습 포인트: "분포마다 모양이 다르고, 그 모양이 곧 정보".

렌더 도구: matplotlib (기하 Scene이 아닌 단순 통계 플롯 — math-track.md §5 renderer 허용).
실행: python3 distribution-shapes-states.py  → ../frames/distribution-shapes-states/{state}.webp
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# SsenbAI math viz 팔레트 (design.md / apple-design-system 정합 — math-track.md §5)
CANVAS = "#ffffff"
INK = "#1d1d1f"
PRIMARY = "#0066cc"
MUTED = "#86868b"

OUT = Path(__file__).resolve().parent.parent / "frames" / "distribution-shapes-states"


def _style_axes(ax, title: str) -> None:
    ax.set_facecolor(CANVAS)
    ax.text(0.02, 0.95, title, transform=ax.transAxes, fontsize=22,
            color=PRIMARY, fontweight="bold", va="top")
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=12)


def render_uniform() -> None:
    # 주사위: 이산균등, 각 눈 1..6 이 나올 확률 = 1/6
    outcomes = np.arange(1, 7)
    pmf = np.full(6, 1.0 / 6.0)

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.bar(outcomes, pmf, width=0.6, color=PRIMARY, alpha=0.85, zorder=2)
    for x, p in zip(outcomes, pmf):
        ax.text(x, p + 0.006, f"{p:.3f}", ha="center", va="bottom",
                fontsize=12, color=INK)

    _style_axes(ax, "Uniform (dice):  P(X=k) = 1/6")
    ax.text(0.02, 0.86, r"$X \sim \mathrm{Uniform}\{1,\dots,6\}$",
            transform=ax.transAxes, fontsize=15, color=MUTED, va="top")
    ax.set_xlim(0.3, 6.7)
    ax.set_ylim(0, 0.24)
    ax.set_xlabel("k  (dice face)", fontsize=13, color=INK)
    ax.set_ylabel("P(X = k)", fontsize=13, color=INK)
    ax.set_xticks(outcomes)
    _save(fig, "uniform")


def render_normal() -> None:
    # 정규분포: 종 모양 밀도 곡선, mu=0, sigma=1
    mu, sigma = 0.0, 1.0
    xs = np.linspace(-4, 4, 400)
    pdf = np.exp(-0.5 * ((xs - mu) / sigma) ** 2) / (sigma * np.sqrt(2 * np.pi))

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.plot(xs, pdf, color=PRIMARY, linewidth=2.6, zorder=3)
    ax.fill_between(xs, pdf, color=PRIMARY, alpha=0.10, zorder=1)
    # 평균 위치 표시
    ax.axvline(mu, color=MUTED, linewidth=1.2, linestyle="--", zorder=2)
    peak = 1.0 / (sigma * np.sqrt(2 * np.pi))
    ax.text(mu + 0.08, peak * 0.5, "mu = 0", fontsize=12, color=MUTED)

    _style_axes(ax, "Normal:  bell-shaped density")
    ax.text(0.02, 0.86, r"$X \sim \mathcal{N}(0,\ 1)$",
            transform=ax.transAxes, fontsize=15, color=MUTED, va="top")
    ax.set_xlim(-4, 4)
    ax.set_ylim(0, 0.46)
    ax.set_xlabel("x", fontsize=13, color=INK)
    ax.set_ylabel("density  f(x)", fontsize=13, color=INK)
    _save(fig, "normal")


def render_bernoulli() -> None:
    # 베르누이: 결과가 0 또는 1, p = 0.3
    p = 0.3
    outcomes = np.array([0, 1])
    pmf = np.array([1 - p, p])

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.bar(outcomes, pmf, width=0.4, color=PRIMARY, alpha=0.85, zorder=2)
    for x, val in zip(outcomes, pmf):
        ax.text(x, val + 0.015, f"{val:.1f}", ha="center", va="bottom",
                fontsize=14, color=INK)

    _style_axes(ax, "Bernoulli:  two outcomes (0 / 1)")
    ax.text(0.02, 0.86, r"$X \sim \mathrm{Bernoulli}(p=0.3)$",
            transform=ax.transAxes, fontsize=15, color=MUTED, va="top")
    ax.set_xlim(-0.6, 1.6)
    ax.set_ylim(0, 0.85)
    ax.set_xlabel("outcome", fontsize=13, color=INK)
    ax.set_ylabel("P(X = outcome)", fontsize=13, color=INK)
    ax.set_xticks([0, 1])
    _save(fig, "bernoulli")


def _save(fig, state: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    render_uniform()
    render_normal()
    render_bernoulli()

#!/usr/bin/env python3
"""mle-map-peak-states — likelihood vs posterior 봉우리 2상태 프레임 렌더 (content-schema §6.1).

동전 데이터(10번 던져 7번 앞면) 위에서
  - likelihood: L(theta) = theta^7 (1-theta)^3        → 봉우리(MLE) = 0.70 (데이터에만 의존)
  - posterior : L(theta) * Beta(2,2) prior            → 봉우리(MAP) = 8/12 ≈ 0.667 (사전 믿음 0.5 쪽으로 당겨짐)
실제 베타/이항 계산으로 곡선을 그린다(가짜 데이터 아님).

렌더 도구: matplotlib (단순 플롯 — math-track.md §5 renderer 허용). 한글 텍스트 없음.
실행: python3 mle-map-peak-states.py  → ../frames/mle-map-peak-states/{state}.webp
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "mle-map-peak-states"

# 데이터: 10번 던져 7번 앞면
N, K = 10, 7
# 사전분포 Beta(alpha, beta) — "동전은 아마 공정할 것"(0.5 중심)이라는 약한 믿음
ALPHA, BETA = 2.0, 2.0

theta = np.linspace(1e-4, 1 - 1e-4, 1000)


def normalize(curve: np.ndarray) -> np.ndarray:
    return curve / curve.max()


# likelihood ∝ theta^K (1-theta)^(N-K)
likelihood = theta**K * (1 - theta) ** (N - K)
# prior ∝ theta^(alpha-1) (1-theta)^(beta-1)
prior = theta ** (ALPHA - 1) * (1 - theta) ** (BETA - 1)
# posterior ∝ likelihood * prior
posterior = likelihood * prior

mle = K / N                                   # 0.70
map_est = (K + ALPHA - 1) / (N + ALPHA + BETA - 2)  # 8/12 ≈ 0.6667

like_n = normalize(likelihood)
post_n = normalize(posterior)


def style_axes(ax) -> None:
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1.12)
    ax.set_xlabel("theta  (probability of heads)", fontsize=13, color=INK)
    ax.set_ylabel("relative height", fontsize=13, color=INK)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=10)
    ax.set_yticks([])


def new_fig():
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    return fig, ax


def save(fig, name: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{name}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {name}.webp")


def render_likelihood() -> None:
    fig, ax = new_fig()
    ax.plot(theta, like_n, color=PRIMARY, linewidth=2.6, zorder=3)
    ax.fill_between(theta, like_n, color=PRIMARY, alpha=0.08, zorder=1)
    # 봉우리(MLE) 표시
    ax.axvline(mle, color=PRIMARY, linestyle="--", linewidth=1.6, alpha=0.8, zorder=2)
    ax.plot([mle], [1.0], marker="o", markersize=11, color=PRIMARY, zorder=4)
    ax.annotate(f"MLE = {mle:.2f}", xy=(mle, 1.0), xytext=(mle + 0.06, 1.02),
                fontsize=18, color=PRIMARY, fontweight="bold")

    ax.text(0.03, 1.07, "Likelihood only  (fits the data)", fontsize=20,
            color=INK, fontweight="bold")
    ax.text(0.03, 1.005, r"$L(\theta)=\theta^{7}(1-\theta)^{3}$   (7 heads / 10 flips)",
            fontsize=14, color=MUTED)
    style_axes(ax)
    save(fig, "likelihood")


def render_posterior() -> None:
    fig, ax = new_fig()
    # 참고용: likelihood 봉우리 위치(데이터만 볼 때의 답)
    ax.plot(theta, like_n, color=MUTED, linewidth=1.6, linestyle=":",
            alpha=0.75, zorder=2)
    ax.axvline(mle, color=MUTED, linestyle="--", linewidth=1.3, alpha=0.7, zorder=2)
    ax.plot([mle], [1.0], marker="o", markersize=8, color=MUTED, zorder=3)
    ax.annotate(f"MLE {mle:.2f}", xy=(mle, 1.0), xytext=(mle + 0.055, 1.0),
                fontsize=13, color=MUTED)

    # posterior 곡선과 봉우리(MAP)
    ax.plot(theta, post_n, color=PRIMARY, linewidth=2.6, zorder=4)
    ax.fill_between(theta, post_n, color=PRIMARY, alpha=0.08, zorder=1)
    ax.axvline(map_est, color=PRIMARY, linestyle="--", linewidth=1.6, alpha=0.85, zorder=3)
    ax.plot([map_est], [1.0], marker="o", markersize=11, color=PRIMARY, zorder=5)
    ax.annotate(f"MAP = {map_est:.3f}", xy=(map_est, 0.995), xytext=(0.155, 0.86),
                fontsize=18, color=PRIMARY, fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.6), zorder=6)

    # 사전 믿음 방향(0.5)으로 당겨짐을 화살표로
    ax.annotate("", xy=(map_est - 0.005, 0.62), xytext=(mle, 0.62),
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=2.0), zorder=6)
    ax.text((mle + map_est) / 2, 0.55, "pulled toward\nprior (0.5)", fontsize=13,
            color=INK, ha="center", va="top")
    ax.axvline(0.5, color=MUTED, linestyle="-", linewidth=1.0, alpha=0.4, zorder=1)
    ax.text(0.5, 0.16, "prior\nbelief 0.5", fontsize=12, color=MUTED,
            ha="center", va="top")

    ax.text(0.03, 1.07, "Posterior  (data + prior belief)", fontsize=20,
            color=INK, fontweight="bold")
    ax.text(0.03, 1.005, r"$\propto L(\theta)\cdot \mathrm{Beta}(2,2)$   prior says 'probably fair'",
            fontsize=14, color=MUTED)
    style_axes(ax)
    save(fig, "posterior")


if __name__ == "__main__":
    print(f"MLE = {mle}")
    print(f"MAP = {map_est}")
    render_likelihood()
    render_posterior()

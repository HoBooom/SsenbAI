#!/usr/bin/env python3
"""vae-reparam-states — VAE reparameterization trick 2상태 프레임 렌더 (content-schema §6.1).

상태:
  dist-only       인코더가 만든 latent 분포 q(z|x)=N(mu, sigma^2)를 타원(1sigma, 2sigma)으로만 표시. 샘플 없음.
  reparam-samples z = mu + sigma * eps (eps ~ N(0, I)) 로 실제로 뽑은 샘플 점들을 타원 안에 흩뿌림.

2D latent 공간. mu=(1.0, 0.5), sigma=(1.2, 0.7) 대각 정규분포. 고정 시드로 재현.

렌더 도구: matplotlib (기하 Scene이 아닌 단순 플롯 — math-track.md §5 renderer 허용).
실행: python3 vae-reparam-states.py  → ../frames/vae-reparam-states/{state}.webp
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Ellipse

# SsenbAI math viz 팔레트 (design.md / apple-design-system 정합 — math-track.md §5)
CANVAS = "#ffffff"
INK = "#1d1d1f"
PRIMARY = "#0066cc"
MUTED = "#86868b"

OUT = Path(__file__).resolve().parent.parent / "frames" / "vae-reparam-states"

MU = np.array([1.0, 0.5])       # 인코더가 낸 latent 분포의 평균
SIGMA = np.array([1.2, 0.7])    # 대각 표준편차 (sigma = exp(0.5*logvar))


def draw_common(ax) -> None:
    lim_x = (-3.2, 5.2)
    lim_y = (-3.0, 4.0)
    ax.set_xlim(*lim_x)
    ax.set_ylim(*lim_y)
    ax.set_aspect("equal")

    # z1, z2 축선 (원점 십자)
    ax.axhline(0, color=MUTED, linewidth=1.0, alpha=0.5, zorder=1)
    ax.axvline(0, color=MUTED, linewidth=1.0, alpha=0.5, zorder=1)

    # 1sigma, 2sigma 타원 (분포의 퍼짐)
    for k, alpha in ((2.0, 0.10), (1.0, 0.20)):
        ax.add_patch(
            Ellipse(
                MU, width=2 * k * SIGMA[0], height=2 * k * SIGMA[1],
                facecolor=PRIMARY, edgecolor=PRIMARY, alpha=alpha,
                linewidth=1.6, zorder=2,
            )
        )
    # 평균 점 mu
    ax.plot(MU[0], MU[1], marker="o", markersize=13, color=PRIMARY, zorder=6)
    ax.annotate(
        r"$\mu$", xy=(MU[0], MU[1]), xytext=(MU[0] + 0.25, MU[1] + 0.28),
        fontsize=20, color=INK, fontweight="bold", zorder=7,
    )
    ax.text(MU[0] + SIGMA[0] * 1.02, MU[1] + 0.06, r"$1\sigma$",
            fontsize=13, color=MUTED, zorder=6)

    ax.set_xlabel(r"$z_1$", fontsize=14, color=INK)
    ax.set_ylabel(r"$z_2$", fontsize=14, color=INK)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=10)


def new_fig():
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    return fig, ax


def render_dist_only() -> None:
    fig, ax = new_fig()
    draw_common(ax)
    ax.text(0.03, 0.94, r"$q(z\,|\,x) = \mathcal{N}(\mu,\ \sigma^2)$",
            transform=ax.transAxes, fontsize=19, color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.87, "encoder distribution — no samples yet",
            transform=ax.transAxes, fontsize=13, color=MUTED)
    _save(fig, "dist-only")


def render_reparam_samples() -> None:
    fig, ax = new_fig()
    draw_common(ax)
    rng = np.random.default_rng(0)
    eps = rng.standard_normal((200, 2))     # eps ~ N(0, I)
    z = MU + SIGMA * eps                     # reparameterization: z = mu + sigma * eps
    ax.scatter(z[:, 0], z[:, 1], s=26, color=PRIMARY, alpha=0.55,
               edgecolors="none", zorder=4)
    ax.text(0.03, 0.94, r"$z = \mu + \sigma \odot \epsilon,\quad \epsilon\sim\mathcal{N}(0,I)$",
            transform=ax.transAxes, fontsize=19, color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.87, "reparameterized samples — 200 draws",
            transform=ax.transAxes, fontsize=13, color=MUTED)
    _save(fig, "reparam-samples")


def _save(fig, state: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    render_dist_only()
    render_reparam_samples()

#!/usr/bin/env python3
"""score-field-states — score(=grad log density) 벡터장 2상태 프레임 (content-schema §6.1).

상태: single(단일 가우시안 — 모든 화살표가 중심 한 점으로 모임)
      mixture(두 가우시안 혼합 — 화살표가 가까운 봉우리로 갈라져 향함).
학습 포인트: score는 항상 '데이터가 많은 곳(밀도가 높은 곳)'을 향한다.

실제 해석적 score 계산 기반(가짜 화살표 아님):
  단일 N(mu, s^2 I):  score(x) = -(x - mu)/s^2
  혼합 sum_k w_k N(mu_k, s^2 I):
      r_k(x) = w_k N_k(x) / sum_j w_j N_j(x)   (책임값)
      score(x) = sum_k r_k(x) * ( -(x - mu_k)/s^2 )

렌더 도구: matplotlib (단순 quiver 플롯 — math-track.md §5 renderer 허용, Manim 미설치).
실행: python3 score-field-states.py  → ../frames/score-field-states/{state}.webp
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "score-field-states"

LIM = 4.0
SIGMA = 1.0
S2 = SIGMA ** 2


def gauss(x, y, mu):
    d2 = (x - mu[0]) ** 2 + (y - mu[1]) ** 2
    return np.exp(-d2 / (2 * S2)) / (2 * np.pi * S2)


def score_single(x, y, mu):
    """score = -(x - mu)/s^2 — 항상 중심 mu를 향함."""
    return -(x - mu[0]) / S2, -(y - mu[1]) / S2


def score_mixture(x, y, mus, ws):
    """혼합분포의 score = 책임값 가중 (-(x-mu_k)/s^2) 합."""
    dens = [w * gauss(x, y, mu) for mu, w in zip(mus, ws)]
    total = sum(dens) + 1e-12
    ux = np.zeros_like(x)
    uy = np.zeros_like(y)
    for mu, dk in zip(mus, dens):
        r = dk / total  # 책임값
        ux += r * (-(x - mu[0]) / S2)
        uy += r * (-(y - mu[1]) / S2)
    return ux, uy


def base_ax():
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_xlim(-LIM, LIM)
    ax.set_ylim(-LIM, LIM)
    ax.set_aspect("equal")
    ax.set_xlabel("x1", fontsize=13, color=INK)
    ax.set_ylabel("x2", fontsize=13, color=INK)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=10)
    return fig, ax


def draw(ax, X, Y, U, V, dens, mus):
    # 밀도 등고선(옅은 회색) — 데이터가 많은 곳
    cx = np.linspace(-LIM, LIM, 240)
    CX, CY = np.meshgrid(cx, cx)
    ax.contour(CX, CY, dens, levels=6, colors=MUTED, linewidths=0.8, alpha=0.55)
    # score 벡터장(단일 블루) — 방향만 보이도록 정규화 후 quiver
    mag = np.sqrt(U ** 2 + V ** 2) + 1e-9
    Un, Vn = U / mag, V / mag
    ax.quiver(X, Y, Un, Vn, color=PRIMARY, alpha=0.9,
              scale=26, width=0.004, headwidth=4.5, headlength=5)
    # 봉우리(밀도 최대점) — 진한 블루 점
    for mu in mus:
        ax.plot(mu[0], mu[1], marker="o", markersize=13, color=PRIMARY, zorder=5)


def render_single():
    mu = (0.0, 0.0)
    g = np.linspace(-LIM + 0.5, LIM - 0.5, 15)
    X, Y = np.meshgrid(g, g)
    U, V = score_single(X, Y, mu)
    cx = np.linspace(-LIM, LIM, 240)
    CX, CY = np.meshgrid(cx, cx)
    dens = gauss(CX, CY, mu)

    fig, ax = base_ax()
    draw(ax, X, Y, U, V, dens, [mu])
    ax.text(0.03, 0.95, "single Gaussian",
            transform=ax.transAxes, fontsize=20, color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.89, r"score(x) = $-\,(x-\mu)/\sigma^2$",
            transform=ax.transAxes, fontsize=14, color=MUTED)
    save(fig, "single")


def render_mixture():
    mus = [(-1.8, 0.0), (1.8, 0.0)]
    ws = [0.5, 0.5]
    g = np.linspace(-LIM + 0.5, LIM - 0.5, 15)
    X, Y = np.meshgrid(g, g)
    U, V = score_mixture(X, Y, mus, ws)
    cx = np.linspace(-LIM, LIM, 240)
    CX, CY = np.meshgrid(cx, cx)
    dens = sum(w * gauss(CX, CY, mu) for mu, w in zip(mus, ws))

    fig, ax = base_ax()
    draw(ax, X, Y, U, V, dens, mus)
    ax.text(0.03, 0.95, "mixture of two Gaussians",
            transform=ax.transAxes, fontsize=20, color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.89, "score points to the nearer peak",
            transform=ax.transAxes, fontsize=14, color=MUTED)
    save(fig, "mixture")


def save(fig, state):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    render_single()
    render_mixture()

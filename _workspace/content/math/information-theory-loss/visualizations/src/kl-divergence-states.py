#!/usr/bin/env python3
"""kl-divergence-states — KL divergence 2상태 프레임 렌더 (content-schema §6.1).

상태: similar(q가 p와 비슷 — 겹침 많음, KL 작음) / different(q가 p와 다름 — 겹침 적음, KL 큼).
두 확률분포 p, q를 겹쳐 그리고, 실제 KL divergence 값을 격자 적분으로 계산해 라벨에 표시한다.
학습 포인트: "분포가 벌어질수록 KL이 커진다".

렌더 도구: matplotlib (단순 플롯 — math-track.md §5 renderer 허용).
실행: python3 kl-divergence-states.py  → ../frames/kl-divergence-states/{state}.webp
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "kl-divergence-states"

# 기준 분포 p = N(0, 1). q는 상태별로 p에서 얼마나 떨어졌는지가 다르다.
P_MU, P_SIGMA = 0.0, 1.0
STATES = {
    "similar": {"q_mu": 0.5, "q_sigma": 1.0, "note": "q is close to p"},
    "different": {"q_mu": 2.5, "q_sigma": 1.5, "note": "q is far from p"},
}

XS = np.linspace(-6.0, 8.0, 2000)
DX = XS[1] - XS[0]


def gaussian(x: np.ndarray, mu: float, sigma: float) -> np.ndarray:
    return np.exp(-0.5 * ((x - mu) / sigma) ** 2) / (sigma * np.sqrt(2 * np.pi))


def kl_divergence(p: np.ndarray, q: np.ndarray) -> float:
    # D_KL(p||q) = sum p * log(p/q) * dx  (격자 리만 적분, nats)
    mask = p > 1e-12
    return float(np.sum(p[mask] * np.log(p[mask] / q[mask]) * DX))


def render(state: str, q_mu: float, q_sigma: float, note: str) -> None:
    p = gaussian(XS, P_MU, P_SIGMA)
    q = gaussian(XS, q_mu, q_sigma)
    kl = kl_divergence(p, q)

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    # 겹침 영역(두 곡선 중 낮은 쪽 아래)을 옅게 채워 '겹침이 얼마나 큰지'를 보인다.
    overlap = np.minimum(p, q)
    ax.fill_between(XS, 0, overlap, color=PRIMARY, alpha=0.14, zorder=1)

    ax.plot(XS, p, color=INK, linewidth=2.4, zorder=3)
    ax.plot(XS, q, color=PRIMARY, linewidth=2.4, zorder=3)

    # 각 분포 라벨을 봉우리 근처에 직접 표기(범례 대신).
    ax.text(P_MU - 1.3, gaussian(np.array([P_MU]), P_MU, P_SIGMA)[0] + 0.012,
            "p (fixed)", color=INK, fontsize=15, ha="center", fontweight="bold")
    ax.text(q_mu, gaussian(np.array([q_mu]), q_mu, q_sigma)[0] + 0.012,
            "q", color=PRIMARY, fontsize=15, ha="center", fontweight="bold")

    ax.text(0.62, 0.94, note, transform=ax.transAxes, fontsize=20,
            color=PRIMARY, fontweight="bold")
    ax.text(0.62, 0.86, f"D_KL(p || q) = {kl:.2f} nats", transform=ax.transAxes,
            fontsize=17, color=INK)

    ax.set_xlim(-6.0, 8.0)
    ax.set_ylim(0, 0.47)
    ax.set_xlabel("x", fontsize=13, color=INK)
    ax.set_ylabel("probability density", fontsize=13, color=INK)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=10)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp (q_mu={q_mu}, q_sigma={q_sigma}, KL={kl:.4f} nats)")


if __name__ == "__main__":
    for name, cfg in STATES.items():
        render(name, cfg["q_mu"], cfg["q_sigma"], cfg["note"])

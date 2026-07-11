#!/usr/bin/env python3
"""diffusion-forward-noising-states — forward diffusion 3상태 프레임 렌더 (content-schema §6.1).

깨끗한 원형(ring) 점 구름 x0 에 forward diffusion 공식
    x_t = sqrt(alpha_bar_t) * x0 + sqrt(1 - alpha_bar_t) * eps
를 실제로 적용해, t 가 커질수록 원본 패턴이 무작위 가우시안 구름으로
무너지는 과정을 3상태로 그린다(가짜 데이터 아님, 고정 시드).

상태: clean(t=0, 원본 원형) / mid(원본 절반쯤 남음) / noise(순수 가우시안).

렌더 도구: matplotlib (기하 Scene이 아닌 단순 산점도 — math-track.md §5 renderer 허용).
실행: python3 diffusion-forward-noising-states.py
      → ../frames/diffusion-forward-noising-states/{state}.webp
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "diffusion-forward-noising-states"

# --- forward diffusion 스케줄 (표준 linear beta, DDPM 관례) ---------------
T = 1000
betas = np.linspace(1e-4, 0.02, T)
alphas = 1.0 - betas
alpha_bar = np.cumprod(alphas)  # 각 t의 "원본 보존 비율"

# --- 원본 데이터 x0: 얇은 원형(ring) 점 구름 -----------------------------
rng = np.random.default_rng(0)
N = 500
theta = np.linspace(0.0, 2.0 * np.pi, N, endpoint=False)
radius = 2.3 + rng.normal(0.0, 0.05, N)  # 약간의 두께
x0 = np.stack([radius * np.cos(theta), radius * np.sin(theta)], axis=1)  # (N, 2)

# 모든 상태가 공유하는 고정 노이즈 한 벌(같은 eps로 t만 키움 → 붕괴가 또렷)
eps = rng.standard_normal((N, 2))


def pick_t(target_ab: float) -> int:
    """alpha_bar 가 target 에 가장 가까운 timestep 을 고른다."""
    return int(np.argmin(np.abs(alpha_bar - target_ab)))


# clean 은 t=0(원본 그대로), mid 는 원본이 절반쯤 남는 지점, noise 는 마지막
STATES = [
    ("clean", 0, "t = 0   (clean data)"),
    ("mid", pick_t(0.8), None),
    ("noise", T - 1, None),
]


def x_at(t: int) -> np.ndarray:
    ab = alpha_bar[t]
    return np.sqrt(ab) * x0 + np.sqrt(1.0 - ab) * eps


def render(state: str, t: int, note: str | None) -> None:
    ab = float(alpha_bar[t])
    pts = x0 if state == "clean" else x_at(t)
    if note is None:
        note = f"t = {t}   (alpha_bar = {ab:.2f})"

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    ax.scatter(pts[:, 0], pts[:, 1], s=22, color=PRIMARY, alpha=0.55,
               edgecolors="none", zorder=2)

    ax.text(0.03, 0.95, note, transform=ax.transAxes, fontsize=21,
            color=PRIMARY, fontweight="bold", va="top")
    snr = ab / (1.0 - ab) if ab < 1.0 else float("inf")
    snr_txt = "SNR = inf" if not np.isfinite(snr) else f"SNR = {snr:.2f}"
    ax.text(0.03, 0.88, snr_txt, transform=ax.transAxes, fontsize=14,
            color=MUTED, va="top")

    lim = 3.6
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    ax.set_aspect("equal")
    ax.set_xlabel("dimension 1", fontsize=13, color=INK)
    ax.set_ylabel("dimension 2", fontsize=13, color=INK)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=10)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp (t={t}, alpha_bar={ab:.4f})")


if __name__ == "__main__":
    for name, t, note in STATES:
        render(name, t, note)

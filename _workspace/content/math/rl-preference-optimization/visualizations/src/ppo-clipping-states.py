#!/usr/bin/env python3
"""ppo-clipping-states — PPO 확률비 클리핑 2상태 프레임 렌더 (content-schema §6.1).

상태: no-clip(클리핑 없음 — objective가 확률비에 비례해 무한히 증가, 불안정)
      clip(클리핑 있음 — [1-eps, 1+eps] 밖에서 objective가 평평, 안정)
advantage A_hat > 0 고정(A=1.0), eps=0.2. 실제 PPO clipped objective를 계산해 그린다(가짜 데이터 아님).

  no-clip: L(r) = r * A
  clip:    L^CLIP(r) = min(r*A, clip(r, 1-eps, 1+eps)*A)

렌더 도구: matplotlib (기하 Scene이 아닌 단순 선 플롯 — math-track.md §5 renderer 허용).
한글 미사용(렌더 폰트 안전 — 라벨은 영문/수식만).
실행: python3 ppo-clipping-states.py  → ../frames/ppo-clipping-states/{state}.webp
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "ppo-clipping-states"

A_HAT = 1.0   # advantage (고정, 양수)
EPS = 0.2     # 클리핑 폭 — 관행값
R_LO, R_HI = 0.5, 2.0


def clip(r: np.ndarray, lo: float, hi: float) -> np.ndarray:
    return np.clip(r, lo, hi)


def objective(r: np.ndarray, clipped: bool) -> np.ndarray:
    if not clipped:
        return r * A_HAT
    return np.minimum(r * A_HAT, clip(r, 1 - EPS, 1 + EPS) * A_HAT)


def render(state: str, clipped: bool, note: str) -> None:
    r = np.linspace(R_LO, R_HI, 400)
    y = objective(r, clipped)

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    # 클리핑 허용 구간 [1-eps, 1+eps] 세로 안내선
    for x in (1 - EPS, 1 + EPS):
        ax.axvline(x, color=MUTED, linewidth=1.1, linestyle="--", alpha=0.7, zorder=1)
    ax.axvline(1.0, color=MUTED, linewidth=1.0, linestyle=":", alpha=0.5, zorder=1)

    # 참조선: 클리핑 없는 objective(항상 회색 얇게 깔아 비교 기준 제공)
    ax.plot(r, r * A_HAT, color=MUTED, linewidth=1.6, linestyle="--",
            alpha=0.55, zorder=2)

    # 현재 상태의 objective(블루 강조)
    ax.plot(r, y, color=PRIMARY, linewidth=3.0, zorder=3)

    ax.text(0.03, 0.94, note, transform=ax.transAxes, fontsize=20,
            color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.87, r"$\hat{A} = 1.0,\ \epsilon = 0.2$",
            transform=ax.transAxes, fontsize=15, color=MUTED)
    ax.text(1 - EPS, R_HI * 0.02, r"$1-\epsilon$", fontsize=12, color=MUTED,
            ha="center", va="bottom")
    ax.text(1 + EPS, R_HI * 0.02, r"$1+\epsilon$", fontsize=12, color=MUTED,
            ha="center", va="bottom")

    if clipped:
        ax.text(1.6, 1.2 + 0.06, "clipped: flat", fontsize=14, color=PRIMARY,
                ha="center", va="bottom", fontweight="bold")
    else:
        ax.text(1.42, 1.86, "grows without bound", fontsize=14, color=PRIMARY,
                ha="center", va="bottom", fontweight="bold")

    ax.set_xlim(R_LO, R_HI)
    ax.set_ylim(0.3, 2.1)
    ax.set_xlabel(r"probability ratio  $r_t = \pi_{new}/\pi_{old}$",
                  fontsize=13, color=INK)
    ax.set_ylabel(r"objective  $L(r_t)$", fontsize=13, color=INK)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=10)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp (clipped={clipped})")


if __name__ == "__main__":
    render("no-clip", clipped=False, note="no clipping")
    render("clip", clipped=True, note="with clipping  (eps = 0.2)")

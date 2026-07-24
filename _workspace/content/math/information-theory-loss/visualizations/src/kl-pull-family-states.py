#!/usr/bin/env python3
"""kl-pull-family-states — VAE/distillation/RLHF 속 KL의 공통 역할 3상태 프레임 (content-schema §6.1).

상태: vae / distillation / rlhf.
세 상태 모두 같은 그림(기준 분포 p 고정 + 근사 분포 q + q를 p 쪽으로 당기는 KL 화살표)이고,
라벨만 바뀐다 — "서로 다른 AI 기법 속 KL이 같은 역할(끌어당기는 힘)"이라는 가족 관계를 보여줌.
  vae:          p = N(0,1) fixed prior      / q = encoder latent q(z|x)   / loss += D_KL(q || p)
  distillation: p = teacher distribution    / q = student distribution    / loss = D_KL(p || q)
  rlhf:         p = original model policy   / q = new (tuned) policy      / penalty = beta * D_KL(q || p)

렌더 도구: matplotlib. 다중 상태 → bbox_inches 미사용, 고정 캔버스 1280x720 (스펙 §6.1).
실행: tools/viz/.venv/bin/python kl-pull-family-states.py
  → ../frames/kl-pull-family-states/{state}.webp
프레임 안 텍스트는 전부 영문/수식(한글 금지).
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# SsenbAI math viz 팔레트 (tools/viz/DESIGN.md)
CANVAS = "#ffffff"
INK = "#1d1d1f"
PRIMARY = "#0066cc"
PRIMARY_FILL = "#dbe9fb"
MUTED = "#86868b"

OUT = Path(__file__).resolve().parent.parent / "frames" / "kl-pull-family-states"

STATES = {
    "vae": {
        "title": "VAE",
        "p_label": "p = N(0, 1)  (fixed prior)",
        "q_label": "q = encoder latent  q(z|x)",
        "loss": r"loss  +=  $D_{KL}(q\,\|\,p)$",
    },
    "distillation": {
        "title": "Distillation",
        "p_label": "p = teacher distribution",
        "q_label": "q = student distribution",
        "loss": r"loss  =  $D_{KL}(p\,\|\,q)$",
    },
    "rlhf": {
        "title": "RLHF",
        "p_label": "p = original model (policy)",
        "q_label": "q = new tuned policy",
        "loss": r"penalty  =  $\beta \cdot D_{KL}(q\,\|\,p)$",
    },
}


def gaussian(x: np.ndarray, mu: float, sigma: float) -> np.ndarray:
    return np.exp(-0.5 * ((x - mu) / sigma) ** 2) / (sigma * np.sqrt(2 * np.pi))


def render(state: str, cfg: dict) -> None:
    xs = np.linspace(-4.5, 7.5, 600)
    p = gaussian(xs, 0.0, 1.0)
    q = gaussian(xs, 3.0, 1.3)

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    fig.subplots_adjust(left=0.07, right=0.96, top=0.86, bottom=0.10)

    # 기준 분포 p (고정, 잉크)
    ax.plot(xs, p, color=INK, lw=3.2, zorder=4)
    # 근사 분포 q (블루)
    ax.plot(xs, q, color=PRIMARY, lw=3.2, zorder=4)
    ax.fill_between(xs, 0, q, color=PRIMARY_FILL, alpha=0.6, zorder=2)

    # q를 p 쪽으로 당기는 KL 화살표 (봉우리 사이)
    ax.annotate("", xy=(0.55, 0.34), xytext=(2.85, 0.34),
                arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=4.0,
                                mutation_scale=30), zorder=5)
    ax.text(1.7, 0.365, "KL pulls q toward p", ha="center", va="bottom",
            fontsize=17, color=PRIMARY, fontweight="bold")

    # 분포 라벨
    ax.text(0.0, float(p.max()) + 0.022, cfg["p_label"], ha="center", va="bottom",
            fontsize=16, color=INK, fontweight="bold")
    ax.text(3.4, float(q.max()) + 0.022, cfg["q_label"], ha="left", va="bottom",
            fontsize=16, color=PRIMARY, fontweight="bold")

    # 상태 제목 + 목적함수 표기
    ax.text(0.02, 0.95, cfg["title"], transform=ax.transAxes,
            fontsize=26, color=PRIMARY, fontweight="bold", va="top")
    ax.text(0.02, 0.84, cfg["loss"], transform=ax.transAxes,
            fontsize=18, color=INK, va="top")

    ax.set_xlim(-4.5, 7.5)
    ax.set_ylim(0, 0.50)
    ax.set_xlabel("outcome space", fontsize=13, color=MUTED)
    ax.set_yticks([])
    ax.set_xticks([])
    for spine in ["top", "right", "left"]:
        ax.spines[spine].set_visible(False)
    ax.spines["bottom"].set_color(MUTED)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    for name, cfg in STATES.items():
        render(name, cfg)

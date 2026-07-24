#!/usr/bin/env python3
"""rlhf-kl-anchor-states — RLHF에서 KL penalty가 정책 이탈을 막는 3상태 프레임 (content-schema §6.1).

상태: original(원래 정책 분포만) /
      reward-only(보상만 좇은 새 정책 — 멀리 이동, shift = 3.5) /
      with-kl(KL penalty가 붙은 새 정책 — 근처에 머무름, shift = 1.0).
분포 이동 거리를 화살표+수치로 비교 — RLHF의 KL이 추상 정규화가 아니라
"원래 모델에서 너무 멀어지지 않게 붙잡는" 역할임을 보여줌.

렌더 도구: matplotlib. 다중 상태 → bbox_inches 미사용, 고정 캔버스 1280x720 (스펙 §6.1).
실행: tools/viz/.venv/bin/python rlhf-kl-anchor-states.py
  → ../frames/rlhf-kl-anchor-states/{state}.webp
프레임 안 텍스트는 전부 영문/수식(한글 금지). 경고 강조는 DESIGN.md 보조 accent(ORANGE)만 사용.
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
ORANGE = "#e8730c"
MUTED = "#86868b"

OUT = Path(__file__).resolve().parent.parent / "frames" / "rlhf-kl-anchor-states"

XLIM = (-4.0, 8.0)
YLIM = (0, 0.52)


def gaussian(x, mu, sigma):
    return np.exp(-0.5 * ((x - mu) / sigma) ** 2) / (sigma * np.sqrt(2 * np.pi))


def base(title: str, title_color=INK):
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    fig.subplots_adjust(left=0.06, right=0.96, top=0.86, bottom=0.10)
    ax.text(0.02, 0.95, title, transform=ax.transAxes, fontsize=21,
            color=title_color, fontweight="bold", va="top")
    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_xlabel("policy (answer distribution) space", fontsize=13, color=MUTED)
    for spine in ["top", "right", "left"]:
        ax.spines[spine].set_visible(False)
    ax.spines["bottom"].set_color(MUTED)
    return fig, ax


def draw_p(ax, faint=False):
    xs = np.linspace(*XLIM, 600)
    pp = gaussian(xs, 0.0, 1.0)
    ax.plot(xs, pp, color=INK, lw=3.2 if not faint else 2.0,
            alpha=1.0 if not faint else 0.45, zorder=4)
    ax.text(0.0, float(pp.max()) + 0.02, "original policy p", ha="center",
            va="bottom", fontsize=15, color=INK,
            alpha=1.0 if not faint else 0.55, fontweight="bold")


def draw_q(ax, mu, sigma, label, color=PRIMARY):
    xs = np.linspace(*XLIM, 600)
    qq = gaussian(xs, mu, sigma)
    ax.plot(xs, qq, color=color, lw=3.2, zorder=5)
    ax.fill_between(xs, 0, qq, color=PRIMARY_FILL, alpha=0.6, zorder=2)
    ax.text(mu, float(qq.max()) + 0.02, label, ha="center", va="bottom",
            fontsize=15, color=color, fontweight="bold")
    return qq


def shift_marker(ax, mu, color, text):
    y = 0.055
    ax.annotate("", xy=(mu, y), xytext=(0.0, y),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=3.2,
                                mutation_scale=24), zorder=6)
    ax.text(mu / 2, y + 0.012, text, ha="center", va="bottom", fontsize=15,
            color=color, fontweight="bold")


def save(fig, state: str):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp")


def render_original():
    fig, ax = base("before RLHF: the original policy")
    draw_p(ax)
    ax.text(0.98, 0.84, "fluent language ability lives here", transform=ax.transAxes,
            fontsize=15, color=MUTED, va="top", ha="right")
    save(fig, "original")


def render_reward_only():
    fig, ax = base("reward only: policy drifts far  (reward hacking risk)", ORANGE)
    draw_p(ax, faint=True)
    draw_q(ax, 3.5, 1.4, "new policy q", color=ORANGE)
    shift_marker(ax, 3.5, ORANGE, "shift = 3.5   reward pushes ->")
    ax.text(0.98, 0.90, "no KL penalty: chases reward,\nforgets original abilities",
            transform=ax.transAxes, fontsize=15, color=MUTED, va="top", ha="right")
    save(fig, "reward-only")


def render_with_kl():
    fig, ax = base("reward + KL penalty: stays anchored near p", PRIMARY)
    draw_p(ax)
    draw_q(ax, 1.0, 1.1, "new policy q", color=PRIMARY)
    shift_marker(ax, 1.0, PRIMARY, "shift = 1.0")
    ax.text(0.98, 0.84,
            "objective = reward $-\\ \\beta \\cdot D_{KL}(q\\,\\|\\,p)$\nKL pulls q back toward p",
            transform=ax.transAxes, fontsize=15, color=MUTED, va="top", ha="right")
    save(fig, "with-kl")


if __name__ == "__main__":
    render_original()
    render_reward_only()
    render_with_kl()

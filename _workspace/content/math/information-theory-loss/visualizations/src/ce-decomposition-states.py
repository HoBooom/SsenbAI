#!/usr/bin/env python3
"""ce-decomposition-states — H(p,q) = H(p) + D_KL 누적 막대 분해 3상태 프레임 (content-schema §6.1).

상태: entropy-only(H(p)=0.8018만) / add-kl(H(p) 위에 D_KL=0.0851 쌓기) /
      equals-ce(쌓은 막대와 H(p,q)=0.8869 단일 막대가 같은 높이).
p = [0.7, 0.2, 0.1], q = [0.5, 0.3, 0.2] — 본문 code 블록과 동일한 실제 계산값.
세 공식의 관계를 별도 암기가 아니라 "총 벌점이 두 조각" 분해 구조로 이해하게 함.

렌더 도구: matplotlib. 다중 상태 → bbox_inches 미사용, 고정 캔버스 1280x720 (스펙 §6.1).
실행: tools/viz/.venv/bin/python ce-decomposition-states.py
  → ../frames/ce-decomposition-states/{state}.webp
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
FAINT = "#d3d8e0"

OUT = Path(__file__).resolve().parent.parent / "frames" / "ce-decomposition-states"

p = np.array([0.7, 0.2, 0.1])
q = np.array([0.5, 0.3, 0.2])
H_P = float(-np.sum(p * np.log(p)))     # 0.8018
D_KL = float(np.sum(p * np.log(p / q)))  # 0.0851
H_PQ = float(-np.sum(p * np.log(q)))     # 0.8869

X_STACK, X_CE = 0.0, 1.5
W = 0.8
YLIM = (0, 1.06)
XLIM = (-0.85, 2.6)


def base(title: str):
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    fig.subplots_adjust(left=0.10, right=0.95, top=0.85, bottom=0.17)
    ax.set_title(title + "\n" + r"p = [0.7, 0.2, 0.1],   q = [0.5, 0.3, 0.2]",
                 fontsize=17, color=INK, pad=14)
    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    ax.set_xticks([])
    ax.set_ylabel("nats", fontsize=14, color=INK)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=11)
    return fig, ax


def hp_bar(ax):
    ax.bar([X_STACK], [H_P], width=W, facecolor="#ffffff", edgecolor=INK,
           linewidth=2.6, zorder=3)
    ax.text(X_STACK, H_P / 2, f"H(p)\n{H_P:.4f}", ha="center", va="center",
            fontsize=17, color=INK, fontweight="bold", zorder=4)
    ax.text(X_STACK, -0.09, "unavoidable\nuncertainty (6.1)", ha="center",
            va="top", fontsize=12.5, color=MUTED)


def kl_block(ax, side="right"):
    ax.bar([X_STACK], [D_KL], bottom=[H_P], width=W, facecolor=PRIMARY_FILL,
           edgecolor=PRIMARY, linewidth=2.6, zorder=3)
    if side == "right":
        ax.text(X_STACK + W / 2 + 0.08, H_P + D_KL / 2,
                f"+ D_KL(p||q) = {D_KL:.4f}", ha="left", va="center",
                fontsize=15, color=PRIMARY, fontweight="bold", zorder=4)
    else:  # 스택 막대 위 중앙(우측에 다른 막대가 있을 때)
        ax.text(X_STACK, H_P + D_KL + 0.055, f"D_KL(p||q) = {D_KL:.4f}",
                ha="center", va="bottom", fontsize=15, color=PRIMARY,
                fontweight="bold", zorder=4)


def save(fig, state: str):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp")


def render_entropy_only():
    fig, ax = base("start with the unavoidable part:  H(p)")
    hp_bar(ax)
    save(fig, "entropy-only")


def render_add_kl():
    fig, ax = base("stack the excess penalty:  H(p) + D_KL(p||q)")
    hp_bar(ax)
    kl_block(ax)
    ax.text(X_STACK, H_P + D_KL + 0.03, f"total = {H_P + D_KL:.4f}",
            ha="center", va="bottom", fontsize=15, color=INK, fontweight="bold")
    save(fig, "add-kl")


def render_equals_ce():
    fig, ax = base("the stack equals cross-entropy:  H(p) + D_KL = H(p,q)")
    hp_bar(ax)
    kl_block(ax, side="left")
    # 등호
    ax.text((X_STACK + X_CE) / 2 + 0.12, H_PQ / 2, "=", ha="center", va="center",
            fontsize=30, color=INK, fontweight="bold")
    # H(p,q) 단일 막대
    ax.bar([X_CE], [H_PQ], width=W, color=PRIMARY, zorder=3)
    ax.text(X_CE, H_PQ / 2, f"H(p,q)\n{H_PQ:.4f}", ha="center", va="center",
            fontsize=17, color="#ffffff", fontweight="bold", zorder=4)
    ax.text(X_CE, -0.09, "cross-entropy (6.2)", ha="center", va="top",
            fontsize=12.5, color=MUTED)
    # 같은 높이 안내선
    ax.plot(XLIM, [H_PQ, H_PQ], color=FAINT, lw=1.6, ls="--", zorder=2)
    ax.text(XLIM[1] - 0.05, H_PQ + 0.015, "same height", ha="right", va="bottom",
            fontsize=13, color=MUTED)
    save(fig, "equals-ce")


if __name__ == "__main__":
    render_entropy_only()
    render_add_kl()
    render_equals_ce()

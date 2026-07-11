#!/usr/bin/env python3
"""gd-lr-frames — 경사하강법 학습률 3상태 프레임 렌더 (content-schema §6.1).

상태: converge(적당한 lr) / oscillate(큰 lr — 진동) / diverge(너무 큰 lr — 발산).
손실 L(w)=w^2 위에서 실제 경사하강 경로를 계산해 그린다(가짜 데이터 아님).

렌더 도구: matplotlib (기하 Scene이 아닌 단순 플롯 — math-track.md §5 renderer 허용).
실행: python3 gd-lr-frames.py  → ../frames/gd-lr-frames/{state}.webp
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "gd-lr-frames"

STATES = {
    "converge": {"lr": 0.3, "steps": 8, "note": "lr = 0.3"},
    "oscillate": {"lr": 0.9, "steps": 8, "note": "lr = 0.9"},
    "diverge": {"lr": 1.1, "steps": 5, "note": "lr = 1.1"},
}
W0 = 4.5  # 시작 위치


def gd_path(lr: float, steps: int) -> np.ndarray:
    w = W0
    path = [w]
    for _ in range(steps):
        w = w - lr * 2 * w  # L(w)=w^2, dL/dw = 2w
        path.append(w)
    return np.array(path)


def render(state: str, lr: float, steps: int, note: str) -> None:
    path = gd_path(lr, steps)
    lim = max(6.0, float(np.abs(path).max()) * 1.1)
    xs = np.linspace(-lim, lim, 400)

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    ax.plot(xs, xs**2, color=INK, linewidth=2.2, zorder=1)
    ax.plot(path, path**2, color=PRIMARY, linewidth=1.6, alpha=0.65,
            marker="o", markersize=7, zorder=2)
    ax.plot(path[0], path[0] ** 2, marker="o", markersize=11, color=PRIMARY, zorder=3)
    for i in range(len(path) - 1):
        ax.annotate(
            "", xy=(path[i + 1], path[i + 1] ** 2), xytext=(path[i], path[i] ** 2),
            arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.6, alpha=0.85),
            zorder=4,
        )

    ax.text(0.03, 0.94, note, transform=ax.transAxes, fontsize=20,
            color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.87, r"$L(w) = w^2$", transform=ax.transAxes, fontsize=15, color=MUTED)

    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim**2 * 0.06, lim**2 * 1.05)
    ax.set_xlabel("w", fontsize=13, color=INK)
    ax.set_ylabel("L(w)", fontsize=13, color=INK)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=10)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp (lr={lr}, steps={steps})")


if __name__ == "__main__":
    for name, cfg in STATES.items():
        render(name, cfg["lr"], cfg["steps"], cfg["note"])

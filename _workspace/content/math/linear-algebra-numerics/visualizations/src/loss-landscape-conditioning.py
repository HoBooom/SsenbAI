#!/usr/bin/env python3
"""loss-landscape-conditioning — 손실 지형의 조건수와 경사하강 경로 2상태 3D 프레임.

본문 2.5 "AI 연결" 단락의 직관화: 손실 함수의 골짜기가
  · 둥글면(조건수 ~1)  → 경사하강법이 바닥까지 거의 일직선으로 내려간다.
  · 길쭉하게 찌그러져 있으면(조건수 큼) → 가파른 벽 사이를 지그재그로 튕기느라
    정작 바닥을 향한 긴 방향으로는 조금씩밖에 못 나아간다.

수학(가짜 경로 아님 — 실제 반복 계산):
  f(w) = (h1·w1² + h2·w2²)/2,  ∇f = (h1·w1, h2·w2),  GD: w ← w − η∇f
  round-bowl   : h=(1, 1)    κ=1,  η=0.35 → 등방 수축(일직선 경로)
  narrow-valley: h=(0.08, 2) κ=25, η=0.9  → w2 계수 1−ηh2=−0.8(부호 교대=지그재그),
                 w1 계수 0.928(느린 전진)

두 상태 공통 캔버스(동일 figsize·xyz limits, bbox_inches=None — 전환 시 크기 고정).
렌더: matplotlib 3D (정적 기하 — DESIGN.md 도구 매핑). 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/linear-algebra-numerics/visualizations/src/loss-landscape-conditioning.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from vizstyle import CANVAS, FAINT, INK, MUTED, ORANGE, PRIMARY, PRIMARY_FILL

OUT = Path(__file__).resolve().parent.parent / "frames" / "loss-landscape-conditioning"

LIM = 3.0
ZLIM = 10.0


def loss(w1, w2, h):
    return 0.5 * (h[0] * w1**2 + h[1] * w2**2)


def gd_path(start, h, lr, steps):
    """실제 경사하강 반복 — w ← w − η∇f."""
    w = np.array(start, dtype=float)
    pts = [w.copy()]
    for _ in range(steps):
        w = w - lr * np.array([h[0] * w[0], h[1] * w[1]])
        pts.append(w.copy())
    return np.array(pts)


STATES = {
    "round-bowl": {
        "h": (1.0, 1.0),
        "lr": 0.35,
        "start": (2.6, 1.6),
        "steps": 12,
        "note": r"round bowl ($\kappa=1$): straight descent",
    },
    "narrow-valley": {
        "h": (0.08, 2.0),
        "lr": 0.95,
        "start": (2.6, 1.3),
        "steps": 12,
        "note": r"long narrow valley ($\kappa=25$): zigzag",
    },
}


def render(state, cfg):
    f = plt.figure(figsize=(9.6, 7.2), dpi=110)
    f.patch.set_facecolor(CANVAS)
    ax = f.add_subplot(projection="3d")
    ax.set_facecolor(CANVAS)

    g = np.linspace(-LIM, LIM, 90)
    X, Y = np.meshgrid(g, g)
    Z = loss(X, Y, cfg["h"])

    ax.plot_surface(X, Y, Z, color=PRIMARY_FILL, alpha=0.45, linewidth=0.4,
                    edgecolor=FAINT, rstride=6, cstride=6, shade=False, zorder=1)
    # 바닥 등고선 — 골짜기가 둥근지/길쭉한지(타원의 찌그러짐)를 그림자로 보여줌
    ax.contour(X, Y, Z, levels=[0.3, 1.2, 2.7, 4.8, 7.5], zdir="z", offset=0.0,
               colors=MUTED, linewidths=1.2, alpha=0.7)

    # 경사하강 경로(표면 위에 살짝 띄워 렌더)
    path = gd_path(cfg["start"], cfg["h"], cfg["lr"], cfg["steps"])
    pz = loss(path[:, 0], path[:, 1], cfg["h"]) + 0.18
    ax.plot(path[:, 0], path[:, 1], pz, color=ORANGE, lw=3.2, zorder=10)
    ax.scatter(path[:, 0], path[:, 1], pz, color=ORANGE, edgecolor=INK,
               linewidth=0.8, s=42, zorder=11, depthshade=False)

    # 출발점 · 최저점
    ax.scatter(*cfg["start"], loss(*cfg["start"], cfg["h"]) + 0.18, color=INK,
               s=70, zorder=12, depthshade=False)
    ax.text(cfg["start"][0] + 0.15, cfg["start"][1] + 0.15,
            loss(*cfg["start"], cfg["h"]) + 0.75, "start", fontsize=14,
            color=INK, fontweight="bold", zorder=13)
    ax.scatter(0, 0, 0.06, color=INK, s=70, zorder=12, depthshade=False)
    ax.text(0.15, 0.15, 0.55, "min", fontsize=14, color=INK,
            fontweight="bold", zorder=13)

    ax.set_xlim(-LIM, LIM)
    ax.set_ylim(-LIM, LIM)
    ax.set_zlim(0, ZLIM)
    ax.view_init(elev=48, azim=-60)
    ax.set_axis_off()
    ax.text2D(0.5, 0.96, cfg["note"], transform=ax.transAxes, ha="center",
              fontsize=17, color=INK, fontweight="bold")

    OUT.mkdir(parents=True, exist_ok=True)
    # bbox_inches=None — figsize 그대로 저장(두 상태 픽셀 크기 완전 동일)
    f.savefig(OUT / f"{state}.webp", format="webp", facecolor=CANVAS, dpi=110)
    plt.close(f)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    # 경로 수학 검증 — narrow-valley 의 w2 가 부호 교대(지그재그)하는지 확인
    p = gd_path(STATES["narrow-valley"]["start"], STATES["narrow-valley"]["h"], 0.95, 6)
    signs = np.sign(p[:, 1])
    assert all(signs[i] != signs[i + 1] for i in range(len(signs) - 1)), "지그재그 아님"
    for name, cfg in STATES.items():
        render(name, cfg)

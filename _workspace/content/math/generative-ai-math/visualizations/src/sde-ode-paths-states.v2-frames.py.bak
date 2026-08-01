#!/usr/bin/env python3
"""sde-ode-paths-states — SDE vs ODE 샘플링 경로, 2상태 프레임 (content-schema §6.1).

상태: sde(같은 출발점에서 노이즈를 섞어 걷는 3개의 서로 다른 경로)
      ode(같은 출발점에서 노이즈 없이 미끄러지는 하나의 결정론적 경로)
학습 포인트: SDE 와 ODE 는 같은 score 방향장을 쓰지만 걸음걸이가 다르다 —
SDE 는 매 걸음 무작위성이 섞여 경로가 매번 달라지고, ODE 는 항상 같은 길을 간다. (9.5 memo ③)

실제 계산(고정 시드): 목표 분포 = 비등방 가우시안 N(mu=(1.2, -0.3), diag(1.3^2? -> 아래 상수)).
score(x) = -Sigma^{-1}(x - mu). ODE: x' = score 를 작은 스텝으로 적분(결정론).
SDE: Langevin 스텝 x <- x + eta*score + sqrt(2*eta)*xi (xi ~ N(0, I), 시드 3벌).

렌더 도구: matplotlib(vizstyle). 다중 상태 — 고정 캔버스 1280x720(conversion-spec §6.1),
모든 상태 동일 limits·동일 배경 등고선. 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/generative-ai-math/visualizations/src/sde-ode-paths-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch

from vizstyle import CANVAS, FAINT, INK, MUTED, PRIMARY

OUT = Path(__file__).resolve().parent.parent / "frames" / "sde-ode-paths-states"
OUT.mkdir(parents=True, exist_ok=True)

MU = np.array([1.2, -0.3])
SIGS = np.array([1.15, 0.62])          # 비등방 표준편차 -> 경로가 살짝 휨
START = np.array([-2.6, 2.2])
XLIM = (-3.6, 4.2)
YLIM = (-2.4, 3.0)


def score(x):
    return -(x - MU) / SIGS ** 2


def density(x, y):
    return np.exp(-0.5 * (((x - MU[0]) / SIGS[0]) ** 2 + ((y - MU[1]) / SIGS[1]) ** 2))


def ode_path(steps=260, eta=0.02):
    x = START.copy()
    pts = [x.copy()]
    for _ in range(steps):
        x = x + eta * score(x)
        pts.append(x.copy())
    return np.array(pts)


def sde_path(seed, steps=260, eta=0.02):
    rng = np.random.default_rng(seed)
    x = START.copy()
    pts = [x.copy()]
    for _ in range(steps):
        x = x + eta * score(x) + np.sqrt(2 * eta) * 0.55 * rng.standard_normal(2)
        pts.append(x.copy())
    return np.array(pts)


def base(title, subtitle):
    f = plt.figure(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax = f.add_axes([0.10, 0.08, 0.84, 0.72])
    ax.set_facecolor(CANVAS)
    ax.set_aspect("equal")
    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    ax.axis("off")

    cx, cy = np.meshgrid(np.linspace(XLIM[0], XLIM[1], 260),
                         np.linspace(YLIM[0], YLIM[1], 260))
    ax.contour(cx, cy, density(cx, cy), levels=6, colors=FAINT, linewidths=1.3, zorder=1)

    ax.plot(*START, "s", color=INK, markersize=12, zorder=6)
    ax.text(START[0] - 0.15, START[1] + 0.28, "start (noise)", fontsize=14.5,
            color=INK, fontweight="bold", ha="center")
    ax.plot(*MU, "o", color=INK, markersize=9, zorder=6)
    ax.text(MU[0], MU[1] - 0.5, "high density (data)", fontsize=14.5,
            color=MUTED, fontweight="bold", ha="center")

    f.text(0.5, 0.935, title, ha="center", fontsize=24, color=PRIMARY, fontweight="bold")
    f.text(0.5, 0.875, subtitle, ha="center", fontsize=15.5, color=MUTED)
    return f, ax


def save(f, name):
    f.savefig(OUT / f"{name}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("saved", name)


# 상태 1 — SDE: 흔들리는 세 경로
f, ax = base("SDE — noisy steps, a different path every run",
             "same start, same score field  ->  three runs land near, but not at, the same spot")
for seed, alpha in [(21, 0.85), (22, 0.65), (23, 0.5)]:
    p = sde_path(seed)
    ax.plot(p[:, 0], p[:, 1], color=PRIMARY, linewidth=2.2, alpha=alpha, zorder=3)
    ax.plot(p[-1, 0], p[-1, 1], "o", color=PRIMARY, markersize=9, alpha=alpha,
            zorder=5, markeredgecolor=INK, markeredgewidth=1.0)
save(f, "sde")

# 상태 2 — ODE: 매끄러운 단 하나의 경로
f, ax = base("ODE — one smooth deterministic path",
             "no added noise: the same start always slides to the same end (DDIM-style)")
p = ode_path()
ax.plot(p[:, 0], p[:, 1], color=PRIMARY, linewidth=3.6, zorder=3)
a = FancyArrowPatch(tuple(p[-14]), tuple(p[-1]), arrowstyle="-|>", mutation_scale=26,
                    color=PRIMARY, linewidth=3.6, zorder=5)
ax.add_patch(a)
save(f, "ode")

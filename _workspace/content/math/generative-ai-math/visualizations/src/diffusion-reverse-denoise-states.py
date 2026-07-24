#!/usr/bin/env python3
"""diffusion-reverse-denoise-states — reverse process 4상태 프레임 렌더 (content-schema §6.1).

순수 잡음에서 출발해, "예측한 노이즈를 빼는" 역방향 단계를 지날수록
원형(ring) 데이터 패턴이 나타나는 과정을 4상태로 그린다.

구성(결정론, 고정 시드): 잡음 점 x_T ~ N(0, I)마다 방향을 반지름 2.3의 ring 위
목표점 x0 로 투영(이상적인 denoiser 가정 — 원본 이미지 암기가 아니라 분포 위의 점).
중간 상태는 forward 공식 x_t = sqrt(ab)*x0 + sqrt(1-ab)*eps 를 t를 줄이며 재사용
(eps 는 그 잡음 자신) — reverse 는 이 경로를 거꾸로 걷는 것과 같다.
일부 점에는 다음 상태로의 이동(= 예측 노이즈를 빼는 방향)을 주황 화살표로 표시.

상태: t999(순수 잡음) / t600(구조가 어렴풋이) / t200(거의 ring) / t0(새 샘플 완성).
alpha_bar 는 본문 code 블록과 동일한 linear beta 스케줄. (9.4 memo ③)

렌더 도구: matplotlib(vizstyle). 다중 상태 — 고정 캔버스 1280x720(conversion-spec §6.1),
모든 상태 동일 limits. 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/generative-ai-math/visualizations/src/diffusion-reverse-denoise-states.py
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

from vizstyle import CANVAS, INK, MUTED, ORANGE, PRIMARY

OUT = Path(__file__).resolve().parent.parent / "frames" / "diffusion-reverse-denoise-states"
OUT.mkdir(parents=True, exist_ok=True)

T = 1000
betas = np.linspace(1e-4, 0.02, T)
alpha_bar = np.cumprod(1.0 - betas)

# 출발점: 순수 잡음 (고정 시드 — 본문 forward viz와 다른 새 점들)
rng = np.random.default_rng(11)
N = 500
eps = rng.standard_normal((N, 2))                       # x_T ≈ eps
norm = np.linalg.norm(eps, axis=1, keepdims=True)
norm[norm < 1e-8] = 1e-8
ring_r = 2.3 + 0.12 * rng.standard_normal((N, 1))       # ring 두께(결정론)
x0 = ring_r * eps / norm                                # 이상적 denoiser 의 목표점


def x_at(t):
    if t == 0:
        return x0
    ab = float(alpha_bar[t])
    return np.sqrt(ab) * x0 + np.sqrt(1.0 - ab) * eps


STATES = [
    ("t999", 999, "t = 999 — start from pure noise"),
    ("t600", 600, "t = 600 — structure emerging"),
    ("t200", 200, "t = 200 — the ring takes shape"),
    ("t0", 0, "t = 0 — new samples on the data ring"),
]
NEXT = {999: 600, 600: 200, 200: 0}
ARROW_IDX = np.arange(0, N, 36)   # 이동 방향을 보여줄 대표 점들
LIM = 3.8


def render(state, t, title):
    pts = x_at(t)
    f = plt.figure(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax = f.add_axes([0.30, 0.06, 0.40, 0.76])
    ax.set_facecolor(CANVAS)
    ax.set_aspect("equal")
    ax.set_xlim(-LIM, LIM)
    ax.set_ylim(-LIM, LIM)

    ax.scatter(pts[:, 0], pts[:, 1], s=20, color=PRIMARY, alpha=0.55,
               edgecolors="none", zorder=2)

    subtitle = "reverse process: predict the noise, subtract a little, repeat"
    if t in NEXT:
        nxt = x_at(NEXT[t])
        for i in ARROW_IDX:
            a = FancyArrowPatch(tuple(pts[i]), tuple(nxt[i]), arrowstyle="-|>",
                                mutation_scale=13, color=ORANGE, linewidth=2.2,
                                alpha=0.9, zorder=4)
            ax.add_patch(a)
        subtitle = f"orange arrows: minus predicted noise  (towards t = {NEXT[t]})"

    ax.set_xlabel("dimension 1", fontsize=13, color=MUTED)
    ax.set_ylabel("dimension 2", fontsize=13, color=MUTED)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=10)

    f.text(0.5, 0.945, title, ha="center", fontsize=25, color=PRIMARY, fontweight="bold")
    f.text(0.5, 0.885, subtitle, ha="center", fontsize=15.5, color=MUTED)

    f.savefig(OUT / f"{state}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("saved", state)


if __name__ == "__main__":
    for name, t, title in STATES:
        render(name, t, title)

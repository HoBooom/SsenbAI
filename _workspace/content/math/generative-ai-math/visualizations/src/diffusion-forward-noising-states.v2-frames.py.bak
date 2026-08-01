#!/usr/bin/env python3
"""diffusion-forward-noising-states — forward diffusion 4상태 프레임 렌더 (content-schema §6.1).

깨끗한 원형(ring) 점 구름 x0 에 forward diffusion 공식
    x_t = sqrt(alpha_bar_t) * x0 + sqrt(1 - alpha_bar_t) * eps
를 실제로 적용해, t 가 커질수록 원본 패턴이 무작위 가우시안 구름으로
무너지는 과정을 4상태로 그린다(가짜 데이터 아님, 고정 시드).

상태: t0(t=0, 원본) / t200(일부 흐려짐) / t600(거의 무너짐) / t999(순수 잡음).
t 값·sqrt(alpha_bar) 값은 본문 code 블록(betas = linspace(1e-4, 0.02, 1000))과
동일한 스케줄에서 실측 — t=0: 1.0, t=200: 0.81, t=600: 0.16, t=999: 0.006. (9.4 memo ①)

2026-07-18 재렌더: 상태를 md 설계 메모의 4단계(t=0/200/600/999)로 확장 +
고정 캔버스 1280x720(conversion-spec §6.1 — bbox tight 금지). 본문 코드와 t 결속.

렌더 도구: matplotlib(vizstyle). 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/generative-ai-math/visualizations/src/diffusion-forward-noising-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from vizstyle import CANVAS, INK, MUTED, PRIMARY

OUT = Path(__file__).resolve().parent.parent / "frames" / "diffusion-forward-noising-states"
OUT.mkdir(parents=True, exist_ok=True)

# --- forward diffusion 스케줄 (본문 code 블록과 동일한 linear beta) --------
T = 1000
betas = np.linspace(1e-4, 0.02, T)
alpha_bar = np.cumprod(1.0 - betas)   # 각 t의 "원본 보존 비율"

# --- 원본 데이터 x0: 얇은 원형(ring) 점 구름 -----------------------------
rng = np.random.default_rng(0)
N = 500
theta = np.linspace(0.0, 2.0 * np.pi, N, endpoint=False)
radius = 2.3 + rng.normal(0.0, 0.05, N)   # 약간의 두께
x0 = np.stack([radius * np.cos(theta), radius * np.sin(theta)], axis=1)  # (N, 2)

# 모든 상태가 공유하는 고정 노이즈 한 벌(같은 eps로 t만 키움 → 붕괴가 또렷)
eps = rng.standard_normal((N, 2))

STATES = [
    ("t0", 0, "t = 0 — original data"),
    ("t200", 200, "t = 200 — slightly blurred"),
    ("t600", 600, "t = 600 — almost collapsed"),
    ("t999", 999, "t = 999 — pure Gaussian noise"),
]
LIM = 3.8


def render(state, t, title):
    ab = float(alpha_bar[t])
    pts = x0 if t == 0 else np.sqrt(ab) * x0 + np.sqrt(1.0 - ab) * eps

    f = plt.figure(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax = f.add_axes([0.30, 0.06, 0.40, 0.76])
    ax.set_facecolor(CANVAS)
    ax.set_aspect("equal")
    ax.set_xlim(-LIM, LIM)
    ax.set_ylim(-LIM, LIM)

    ax.scatter(pts[:, 0], pts[:, 1], s=20, color=PRIMARY, alpha=0.55,
               edgecolors="none", zorder=2)

    ax.set_xlabel("dimension 1", fontsize=13, color=MUTED)
    ax.set_ylabel("dimension 2", fontsize=13, color=MUTED)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=10)

    f.text(0.5, 0.945, title, ha="center", fontsize=25, color=PRIMARY,
           fontweight="bold")
    f.text(0.5, 0.885,
           f"$x_t = \\sqrt{{\\bar\\alpha_t}}\\,x_0 + \\sqrt{{1-\\bar\\alpha_t}}\\,\\epsilon$"
           f"      sqrt(alpha_bar) = {round(float(np.sqrt(ab)), 3)}",
           ha="center", fontsize=15.5, color=MUTED)

    f.savefig(OUT / f"{state}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print(f"saved {state} (t={t}, sqrt_ab={np.sqrt(ab):.4f})")


if __name__ == "__main__":
    for name, t, title in STATES:
        render(name, t, title)

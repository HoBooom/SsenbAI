#!/usr/bin/env python3
"""score-noise-levels-states — 노이즈 수준별 score 벡터장, 3상태 프레임 (content-schema §6.1).

상태: low(낮은 노이즈 — 두 봉우리가 또렷, 화살표가 세밀하게 갈라짐)
      mid(중간 노이즈 — 분포가 뭉개져 화살표가 부드러워짐)
      high(높은 노이즈 — 거의 하나의 넓은 골짜기, 화살표가 단순해짐)
학습 포인트: score 는 하나의 고정된 방향장이 아니라 노이즈 시간 t 마다
다른 방향장이다 — 그래서 모델은 x_t 와 함께 t 도 입력받는다. (9.5 memo ②)

실제 해석적 계산: 데이터 분포 = 두 가우시안 혼합(mu = (-1.8, 0), (1.8, 0), sigma 0.7).
노이즈 수준 sigma_t 를 더하면 각 성분의 분산이 sigma^2 + sigma_t^2 이 된 혼합이 되고,
그 혼합의 score 를 책임값 가중합으로 계산한다(가짜 화살표 아님).

렌더 도구: matplotlib(vizstyle). 다중 상태 — 고정 캔버스 1280x720(conversion-spec §6.1),
모든 상태 동일 limits·동일 격자. 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/generative-ai-math/visualizations/src/score-noise-levels-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from vizstyle import CANVAS, FAINT, INK, MUTED, PRIMARY

OUT = Path(__file__).resolve().parent.parent / "frames" / "score-noise-levels-states"
OUT.mkdir(parents=True, exist_ok=True)

MUS = [np.array([-1.8, 0.0]), np.array([1.8, 0.0])]
WS = [0.5, 0.5]
SIG0 = 0.7
LIM = 4.0

gx, gy = np.meshgrid(np.linspace(-LIM + 0.25, LIM - 0.25, 15),
                     np.linspace(-LIM + 0.25, LIM - 0.25, 15))

STATES = [
    ("low", 0.2, "low noise (small t) — sharp, two-peak field"),
    ("mid", 1.0, "medium noise — the field gets smoother"),
    ("high", 2.2, "high noise (large t) — one broad, simple basin"),
]


def mixture_score(x, y, s2):
    dens = []
    for mu, w in zip(MUS, WS):
        d2 = (x - mu[0]) ** 2 + (y - mu[1]) ** 2
        dens.append(w * np.exp(-d2 / (2 * s2)) / (2 * np.pi * s2))
    total = dens[0] + dens[1] + 1e-300
    ux = np.zeros_like(x)
    uy = np.zeros_like(y)
    for mu, dk in zip(MUS, dens):
        r = dk / total
        ux += r * (-(x - mu[0]) / s2)
        uy += r * (-(y - mu[1]) / s2)
    return ux, uy, total


def render(state, sig_t, title):
    s2 = SIG0 ** 2 + sig_t ** 2      # 노이즈가 더해진 분포의 분산
    ux, uy, _ = mixture_score(gx, gy, s2)

    f = plt.figure(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax = f.add_axes([0.30, 0.06, 0.40, 0.76])
    ax.set_facecolor(CANVAS)
    ax.set_aspect("equal")
    ax.set_xlim(-LIM, LIM)
    ax.set_ylim(-LIM, LIM)

    # 노이즈 낀 밀도의 등고선 (연하게)
    cx, cy = np.meshgrid(np.linspace(-LIM, LIM, 220), np.linspace(-LIM, LIM, 220))
    _, _, dens = mixture_score(cx, cy, s2)
    ax.contour(cx, cy, dens, levels=6, colors=FAINT, linewidths=1.2, zorder=1)

    ax.quiver(gx, gy, ux, uy, color=PRIMARY, zorder=3, width=0.006,
              scale=None, pivot="mid")
    for mu in MUS:
        ax.plot(*mu, "o", color=INK, markersize=8, zorder=4)

    ax.set_xlabel("x1", fontsize=13, color=MUTED)
    ax.set_ylabel("x2", fontsize=13, color=MUTED)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=10)

    f.text(0.5, 0.945, title, ha="center", fontsize=24, color=PRIMARY, fontweight="bold")
    f.text(0.5, 0.885,
           f"score of the noised distribution   (sigma_t = {sig_t})",
           ha="center", fontsize=15.5, color=MUTED)

    f.savefig(OUT / f"{state}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("saved", state)


if __name__ == "__main__":
    for name, sig_t, title in STATES:
        render(name, sig_t, title)

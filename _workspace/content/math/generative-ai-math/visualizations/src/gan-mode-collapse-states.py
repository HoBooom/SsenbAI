#!/usr/bin/env python3
"""gan-mode-collapse-states — 정상 학습 vs mode collapse, 2상태 프레임 (content-schema §6.1).

상태: healthy(생성 샘플이 실제 분포의 세 봉우리(mode)를 고르게 덮음)
      collapse(생성 샘플이 한 봉우리 주변에만 몰림 — 나머지 mode 실종)
학습 포인트: "판별자를 속이면 항상 좋은 생성"이 아니다 — 속이기 쉬운
일부 모습만 반복하는 mode collapse 가 일어날 수 있다. (9.3 memo ③)

1D 토이. 실제 데이터 = 세 가우시안 혼합(평균 -3, 0, 3, 표준편차 0.6, 동일 가중치).
생성 샘플은 고정 시드로 재현: healthy 는 같은 혼합에서, collapse 는 평균 0 하나에서만.

렌더 도구: matplotlib(vizstyle). 다중 상태 — 고정 캔버스 1280x720(conversion-spec §6.1),
모든 상태 동일 limits. 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/generative-ai-math/visualizations/src/gan-mode-collapse-states.py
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "gan-mode-collapse-states"
OUT.mkdir(parents=True, exist_ok=True)

MODES = [-3.0, 0.0, 3.0]
SIG = 0.6
X = np.linspace(-5.5, 5.5, 1100)
BINS = np.linspace(-5.5, 5.5, 56)
Y_MAX = 0.95   # collapse 히스토그램 최고 막대(≈0.89)가 잘리지 않는 상한

rng = np.random.default_rng(9)
N = 360
# healthy: 실제 혼합분포에서 고르게 (mode 당 N/3)
healthy = np.concatenate([rng.normal(m, SIG, N // 3) for m in MODES])
# collapse: 가운데 mode 근처만 (조금 더 좁게)
collapse = rng.normal(0.0, 0.45, N)


def real_pdf(x):
    p = np.zeros_like(x)
    for m in MODES:
        p += np.exp(-0.5 * ((x - m) / SIG) ** 2) / (SIG * np.sqrt(2 * np.pi))
    return p / len(MODES)


def render(state, samples, title, subtitle):
    f = plt.figure(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax = f.add_axes([0.08, 0.11, 0.87, 0.68])
    ax.set_facecolor(CANVAS)

    p = real_pdf(X)
    ax.fill_between(X, p, color=MUTED, alpha=0.28, zorder=2)
    ax.plot(X, p, color=MUTED, linewidth=3.0, zorder=3, label="real data density")
    ax.hist(samples, bins=BINS, density=True, color=PRIMARY, alpha=0.55,
            edgecolor=PRIMARY, linewidth=0.8, zorder=4, label="generated samples")

    for i, m in enumerate(MODES, start=1):
        ax.text(m, real_pdf(np.array([m]))[0] + 0.035, f"mode {i}",
                ha="center", fontsize=13.5, color=INK, fontweight="bold")

    ax.set_xlim(-5.5, 5.5)
    ax.set_ylim(0, Y_MAX)
    ax.set_xlabel("x  (data value)", fontsize=13, color=INK)
    ax.set_ylabel("density", fontsize=13, color=INK)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=10)
    leg = ax.legend(loc="upper right", frameon=False, fontsize=13)
    for txt in leg.get_texts():
        txt.set_color(INK)

    f.text(0.5, 0.935, title, ha="center", fontsize=23, color=PRIMARY, fontweight="bold")
    f.text(0.5, 0.875, subtitle, ha="center", fontsize=15, color=MUTED)

    f.savefig(OUT / f"{state}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("saved", state)


if __name__ == "__main__":
    render("healthy", healthy,
           "healthy training: samples cover all modes",
           "the generator reproduces every peak of the real distribution")
    render("collapse", collapse,
           "mode collapse: one mode only",
           "modes 1 and 3 are lost — the generator repeats one easy pattern")

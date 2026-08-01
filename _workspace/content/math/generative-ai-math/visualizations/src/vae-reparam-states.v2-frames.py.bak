#!/usr/bin/env python3
"""vae-reparam-states — VAE reparameterization trick 2상태 프레임 렌더 (content-schema §6.1).

상태:
  dist-only       인코더가 만든 latent 분포 q(z|x)=N(mu, sigma^2)를 타원(1sigma, 2sigma)과
                  평균 mu, 표준편차 방향(sigma_1, sigma_2 화살표)으로 표시. 샘플 없음.
  reparam-samples 원점의 표준정규 노이즈 eps ~ N(0, I)(회색)를 z = mu + sigma * eps 로
                  옮긴 샘플(파랑)을 타원 안에 표시 — 대표 3점은 화살표로 이동 대응을 보여줌.

학습 포인트: "분포에서 직접 뽑기"와 "표준 노이즈를 뽑아 옮기기"가 같은 표본을 만든다.
무작위성은 eps에만 남고, mu·sigma는 곱셈·덧셈으로만 관여하므로 미분이 흐른다. (9.2 memo ②)

2D latent 공간. mu=(2.4, 1.0), sigma=(1.2, 0.6) 대각 정규분포. 고정 시드로 재현.
2026-07-18 재렌더: memo ②에 맞춰 eps 원점 구름 상태 추가 + 고정 캔버스 1280x720
(conversion-spec §6.1 — bbox tight 금지).

렌더 도구: matplotlib(vizstyle). 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/generative-ai-math/visualizations/src/vae-reparam-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Ellipse, FancyArrowPatch

from vizstyle import CANVAS, FAINT, INK, MUTED, PRIMARY

OUT = Path(__file__).resolve().parent.parent / "frames" / "vae-reparam-states"
OUT.mkdir(parents=True, exist_ok=True)

MU = np.array([2.4, 1.0])       # 인코더가 낸 latent 분포의 평균
SIGMA = np.array([1.2, 0.6])    # 대각 표준편차 (sigma = exp(0.5*logvar))

rng = np.random.default_rng(0)
EPS = rng.standard_normal((160, 2))   # eps ~ N(0, I) — 원점의 표준 노이즈
Z = MU + SIGMA * EPS                  # reparameterization: z = mu + sigma * eps
# 이동 대응을 보여줄 대표 3점 — 방향이 서로 다른 eps 를 골라 화살표가 겹치지 않게
_cand = np.arange(len(EPS))
ARROW_IDX = [
    int(_cand[np.argmax(EPS[:, 1])]),                       # 위쪽 방향
    int(_cand[np.argmin(EPS[:, 1] + EPS[:, 0])]),           # 왼쪽 아래 방향
    int(_cand[np.argmax(EPS[:, 0] - np.abs(EPS[:, 1]))]),   # 오른쪽 수평 방향
]


def base(title, subtitle):
    f = plt.figure(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax = f.add_axes([0.10, 0.10, 0.84, 0.70])
    ax.set_facecolor(CANVAS)
    ax.set_xlim(-3.6, 5.6)
    ax.set_ylim(-2.9, 3.3)
    ax.set_aspect("equal")
    ax.axhline(0, color=MUTED, linewidth=1.0, alpha=0.5, zorder=1)
    ax.axvline(0, color=MUTED, linewidth=1.0, alpha=0.5, zorder=1)
    for k, alpha in ((2.0, 0.10), (1.0, 0.20)):
        ax.add_patch(Ellipse(MU, width=2 * k * SIGMA[0], height=2 * k * SIGMA[1],
                             facecolor=PRIMARY, edgecolor=PRIMARY, alpha=alpha,
                             linewidth=1.6, zorder=2))
    ax.plot(MU[0], MU[1], marker="o", markersize=12, color=PRIMARY, zorder=6)
    ax.annotate(r"$\mu$", xy=tuple(MU), xytext=(MU[0] - 0.62, MU[1] - 0.62),
                fontsize=19, color=INK, fontweight="bold", zorder=7)
    ax.text(MU[0] + SIGMA[0] * 1.05, MU[1] + 0.08, r"$1\sigma$",
            fontsize=13, color=MUTED, zorder=6)
    ax.set_xlabel(r"$z_1$", fontsize=14, color=INK)
    ax.set_ylabel(r"$z_2$", fontsize=14, color=INK)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=10)
    f.text(0.5, 0.935, title, ha="center", fontsize=23, color=PRIMARY, fontweight="bold")
    f.text(0.5, 0.875, subtitle, ha="center", fontsize=15, color=MUTED)
    return f, ax


def save(f, name):
    f.savefig(OUT / f"{name}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("saved", name)


# 상태 1 — 분포만: 평균과 표준편차 방향
f, ax = base(r"$q(z\,|\,x) = \mathcal{N}(\mu,\ \sigma^2)$",
             "encoder output: a distribution with mean and spread — no samples yet")
for d, lab in [((SIGMA[0], 0.0), r"$\sigma_1$"), ((0.0, SIGMA[1]), r"$\sigma_2$")]:
    a = FancyArrowPatch(tuple(MU), (MU[0] + d[0], MU[1] + d[1]), arrowstyle="-|>",
                        mutation_scale=20, color=INK, linewidth=2.6, zorder=6)
    ax.add_patch(a)
    ax.text(MU[0] + d[0] * 0.6 + 0.12, MU[1] + d[1] * 0.6 + 0.16, lab,
            fontsize=15, color=INK, fontweight="bold")
save(f, "dist-only")

# 상태 2 — 원점의 eps 구름을 mu + sigma*eps 로 옮긴 샘플
f, ax = base(r"$z = \mu + \sigma \odot \epsilon,\quad \epsilon\sim\mathcal{N}(0,I)$",
             "gray: standard noise at the origin   ->   blue: shifted and scaled samples")
ax.scatter(EPS[:, 0], EPS[:, 1], s=22, color=MUTED, alpha=0.5, linewidths=0, zorder=3)
ax.scatter(Z[:, 0], Z[:, 1], s=26, color=PRIMARY, alpha=0.6, linewidths=0, zorder=4)
ax.text(-0.15, -2.35, r"$\epsilon \sim \mathcal{N}(0, I)$", fontsize=15,
        color=MUTED, ha="center", fontweight="bold")
for i in ARROW_IDX:
    a = FancyArrowPatch(tuple(EPS[i]), tuple(Z[i]), arrowstyle="-|>",
                        mutation_scale=16, color=INK, linewidth=1.8,
                        alpha=0.75, zorder=5, linestyle="-")
    ax.add_patch(a)
save(f, "reparam-samples")

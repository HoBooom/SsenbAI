#!/usr/bin/env python3
"""data-manifold-states — 데이터는 얇은 띠(manifold) 위에 산다, 3상태 프레임 (content-schema §6.1).

상태: random(무작위 픽셀 조합 — 공간 전체에 흩어짐)
      manifold(실제 데이터 — 얇은 띠 모양 영역에 모임)
      sample(모델이 그 띠 위에서 새 점을 하나 뽑음)
학습 포인트: "생성 = 픽셀을 아무렇게나 조합"이 아니라, 데이터가 나올 법한
얇은 영역(분포)을 배우고 그 위에서 새 표본을 뽑는 일이다. (9.1 memo ①)

렌더 도구: matplotlib(vizstyle). 다중 상태 — bbox tight 금지, 고정 캔버스 1280x720
(conversion-spec §6.1). 모든 상태 동일 limits. 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/generative-ai-math/visualizations/src/data-manifold-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from vizstyle import CANVAS, FAINT, INK, MUTED, ORANGE, PRIMARY

OUT = Path(__file__).resolve().parent.parent / "frames" / "data-manifold-states"
OUT.mkdir(parents=True, exist_ok=True)

LIM = 3.4
N = 380
rng = np.random.default_rng(1)

# 무작위 픽셀 조합 — 공간 전체 균일
rand_pts = rng.uniform(-3.0, 3.0, size=(N, 2))

# 실제 데이터 — 얇은 곡선 띠(포물선 모양 manifold)
t = rng.uniform(-2.5, 2.5, size=N)
band_x = t + rng.normal(0, 0.05, size=N)
band_y = 0.42 * t**2 - 1.7 + rng.normal(0, 0.11, size=N)

# 모델이 뽑은 새 점 — 띠의 중심 곡선 위(t=0.9)
NEW_T = 0.9
new_pt = (NEW_T, 0.42 * NEW_T**2 - 1.7)


def base(title, subtitle):
    f = plt.figure(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax = f.add_axes([0.30, 0.06, 0.40, 0.76])  # 정사각 영역(가운데)
    ax.set_facecolor(CANVAS)
    ax.set_aspect("equal")
    ax.set_xlim(-LIM, LIM)
    ax.set_ylim(-LIM, LIM)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    for s in ["left", "bottom"]:
        ax.spines[s].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=10)
    ax.set_xlabel("pixel-space sketch (dim 1)", fontsize=13, color=MUTED)
    ax.set_ylabel("dim 2", fontsize=13, color=MUTED)
    f.text(0.5, 0.945, title, color=PRIMARY, fontsize=26, fontweight="bold", ha="center")
    f.text(0.5, 0.885, subtitle, color=MUTED, fontsize=16, ha="center")
    return f, ax


def save(f, name):
    f.savefig(OUT / f"{name}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("saved", name)


# 상태 1 — random: 무작위 조합은 공간 전체에 흩어진다
f, ax = base("random pixel combinations", "spread everywhere  ->  almost never looks like real data")
ax.scatter(rand_pts[:, 0], rand_pts[:, 1], s=16, color=MUTED, alpha=0.65, linewidths=0)
save(f, "random")

# 상태 2 — manifold: 실제 데이터는 얇은 띠에 모인다
f, ax = base("real data on a thin band", "handwritten digits gather on a narrow region")
ax.scatter(rand_pts[:, 0], rand_pts[:, 1], s=10, color=FAINT, alpha=0.45, linewidths=0)
ax.scatter(band_x, band_y, s=18, color=PRIMARY, alpha=0.8, linewidths=0)
save(f, "manifold")

# 상태 3 — sample: 모델이 띠 위에서 새 점을 뽑는다
f, ax = base("model samples a new point", "learn the band  ->  draw a new sample on it")
ax.scatter(band_x, band_y, s=16, color=PRIMARY, alpha=0.35, linewidths=0)
ax.scatter([new_pt[0]], [new_pt[1]], s=380, marker="*", color=ORANGE, zorder=5,
           edgecolors=INK, linewidths=1.6)
ax.annotate("new sample", xy=new_pt, xytext=(new_pt[0] + 0.75, new_pt[1] + 1.25),
            fontsize=15, color=INK, fontweight="bold",
            arrowprops=dict(arrowstyle="-|>", color=INK, lw=2.2))
save(f, "sample")

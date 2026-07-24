#!/usr/bin/env python3
"""bias-variance-dartboard-states — 과녁 위 예측 점 구름 3상태 (content-schema §6.1).

본문 11.2 비유 문단 직후: 과녁 중심(참값)과 여러 번 학습된 모델의 예측(화살)들을
세 상태로 비교 — 편향(치우침)과 분산(흩어짐)이 서로 다른 축의 틀림임을 분리.
상태:
  low-low   : 중심 근처에 촘촘히 몰림 — low bias, low variance (좋은 모델)
  high-bias : 중심에서 벗어난 곳에 촘촘히 몰림 — high bias, low variance
  high-var  : 중심 주변에 넓게 흩어짐 — low bias, high variance
점 구름은 고정 시드 난수(재현 가능), 세 상태 모두 같은 12발.
3상태 공통 캔버스(동일 limits, bbox_inches 미사용). 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/generalization-high-dim/visualizations/src/bias-variance-dartboard-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]  # SsenbAI/
sys.path.insert(0, str(ROOT / "tools" / "viz"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle

from vizstyle import CANVAS, FAINT, INK, MUTED, ORANGE, PRIMARY

OUT = Path(__file__).resolve().parent.parent / "frames" / "bias-variance-dartboard-states"
OUT.mkdir(parents=True, exist_ok=True)

rng = np.random.default_rng(11)
BASE_PTS = rng.normal(0, 1.0, (12, 2))          # 표준 구름 — 상태별로 스케일·이동
STATES = {
    "low-low": {"center": (0.0, 0.0), "scale": 0.38,
                "tag": "bias: low   variance: low",
                "title": "good model", "sub": "shots cluster on the target center"},
    "high-bias": {"center": (1.9, 1.3), "scale": 0.38,
                  "tag": "bias: high   variance: low",
                  "title": "systematic miss", "sub": "tight cluster, but off-center"},
    "high-var": {"center": (0.0, 0.0), "scale": 1.25,
                 "tag": "bias: low   variance: high",
                 "title": "unstable shots", "sub": "centered on average, but scattered"},
}


def render(name, cfg):
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.subplots_adjust(left=0.02, right=0.98, top=0.92, bottom=0.04)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_xlim(-5.9, 5.9)
    ax.set_ylim(-3.35, 3.35)

    # 과녁: 동심원 3개 + 중심 십자
    for r, lw in ((1.0, 2.2), (2.0, 2.2), (3.0, 2.6)):
        ax.add_patch(Circle((0, 0), r, facecolor="none", edgecolor=FAINT
                            if r < 3 else MUTED, linewidth=lw, zorder=1))
    ax.plot([-0.28, 0.28], [0, 0], color=INK, lw=2.6, zorder=2)
    ax.plot([0, 0], [-0.28, 0.28], color=INK, lw=2.6, zorder=2)
    ax.annotate("truth", xy=(-0.12, -0.12), xytext=(-2.15, -2.55),
                fontsize=14, color=INK, fontweight="bold", ha="center",
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.8))

    cx, cy = cfg["center"]
    pts = BASE_PTS * cfg["scale"] + np.array([cx, cy])
    ax.plot(pts[:, 0], pts[:, 1], "o", ms=12, color=PRIMARY, zorder=4,
            markeredgecolor=CANVAS, markeredgewidth=1.6, alpha=0.95)
    mx, my = pts.mean(axis=0)
    ax.plot([mx], [my], "X", ms=17, color=ORANGE, zorder=5,
            markeredgecolor=INK, markeredgewidth=1.6)
    ax.annotate("mean of shots", xy=(mx + 0.10, my + 0.10),
                xytext=(4.15, 2.75), fontsize=14, color=ORANGE,
                fontweight="bold", ha="center",
                arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.8))

    ax.text(0, -3.15, cfg["tag"], fontsize=17, color=INK, ha="center",
            fontweight="bold")
    f.text(0.05, 0.945, cfg["title"], fontsize=21, color=PRIMARY,
           fontweight="bold")
    f.text(0.30, 0.948, cfg["sub"], fontsize=13.5, color=MUTED)

    f.savefig(OUT / f"{name}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print(f"rendered {name}.webp (mean=({mx:+.2f},{my:+.2f}))")


if __name__ == "__main__":
    for n, c in STATES.items():
        render(n, c)

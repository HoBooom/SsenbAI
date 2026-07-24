#!/usr/bin/env python3
"""weight-decay-fit-states — 벌점 유무로 갈리는 9차 다항식 fit 2상태.

본문 11.3 "손으로 계산하는 weight decay" 직후: 같은 데이터 점에 대해 벌점 없는
9차 다항식은 구불거리고, weight decay(릿지, lam=1.0)를 걸면 완만해진다.
각 상태에 train MSE / val MSE 작은 표 표기 — 벌점이 훈련 성능을 약간 포기하고
검증 안정성을 얻는 거래임을 수치로 보인다.
실측: true f(x)=sin(1.5x), train 14점(노이즈 0.25, 시드 5), val 30점(같은 추세,
같은 rng 이어서), 정규방정식 (X^T X + lam I)^{-1} X^T y 로 실제 적합.
2상태 공통 캔버스(동일 limits, bbox_inches 미사용). 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/generalization-high-dim/visualizations/src/weight-decay-fit-states.py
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "weight-decay-fit-states"
OUT.mkdir(parents=True, exist_ok=True)

DEG = 9
rng = np.random.default_rng(5)
XT = np.sort(rng.uniform(-1, 1, 14))
YT = np.sin(1.5 * XT) + rng.normal(0, 0.25, 14)
XV = np.sort(rng.uniform(-1, 1, 30))
YV = np.sin(1.5 * XV) + rng.normal(0, 0.25, 30)
XS = np.linspace(-1, 1, 400)


def ridge_fit(lam):
    X = np.vander(XT, DEG + 1, increasing=True)
    w = np.linalg.solve(X.T @ X + lam * np.eye(DEG + 1), X.T @ YT)
    pred = lambda x: np.vander(x, DEG + 1, increasing=True) @ w
    tr = float(np.mean((pred(XT) - YT) ** 2))
    va = float(np.mean((pred(XV) - YV) ** 2))
    return pred(XS), tr, va


CURVE0, TR0, VA0 = ridge_fit(0.0)
CURVE1, TR1, VA1 = ridge_fit(1.0)

STATES = {
    "no-penalty": (CURVE0, TR0, VA0, "no penalty  (lam = 0)",
                   "the degree-9 fit wiggles to hit every point"),
    "with-decay": (CURVE1, TR1, VA1, "with weight decay  (lam = 1.0)",
                   "same data, same degree - the penalty smooths the fit"),
}


def render(name, curve, tr, va, title, sub):
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.subplots_adjust(left=0.09, right=0.96, top=0.90, bottom=0.11)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_xlim(-1.05, 1.05)
    ax.set_ylim(-1.9, 1.9)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(INK)
        ax.spines[side].set_linewidth(2.0)
    ax.tick_params(colors=MUTED, labelsize=12, width=1.4)
    ax.set_xlabel("x", fontsize=15, color=INK)
    ax.set_ylabel("y", fontsize=15, color=INK)
    ax.grid(True, color=FAINT, lw=0.8, alpha=0.6)

    ax.plot(XS, np.sin(1.5 * XS), color=MUTED, lw=2.6, linestyle="--",
            zorder=2)
    ax.plot(XS, np.clip(curve, -1.85, 1.85), color=PRIMARY, lw=3.4, zorder=3)
    ax.plot(XT, YT, "o", ms=11, color=INK, zorder=4,
            markeredgecolor=CANVAS, markeredgewidth=1.6)
    ax.text(-0.98, 1.52, "true trend (dashed)", fontsize=13, color=MUTED,
            fontweight="bold")

    # train/val MSE 작은 표 (우하단)
    ax.text(0.985, -1.38, "train MSE", fontsize=13.5, color=MUTED,
            ha="right")
    ax.text(0.985, -1.60, f"{tr:.3f}", fontsize=16, color=INK, ha="right",
            fontweight="bold")
    ax.text(0.70, -1.38, "val MSE", fontsize=13.5, color=MUTED, ha="right")
    ax.text(0.70, -1.60, f"{va:.3f}", fontsize=16, color=ORANGE, ha="right",
            fontweight="bold")

    f.text(0.09, 0.955, title, fontsize=20, color=PRIMARY, fontweight="bold")
    f.text(0.09, 0.915, sub, fontsize=13.5, color=MUTED)
    f.savefig(OUT / f"{name}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print(f"rendered {name}.webp (train={tr:.3f}, val={va:.3f})")


if __name__ == "__main__":
    for n, (c, tr, va, t, s) in STATES.items():
        render(n, c, tr, va, t, s)

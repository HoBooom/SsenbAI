#!/usr/bin/env python3
"""gan-convergence-states — 생성자 분포의 수렴 + 판별 경계, 3상태 프레임 (content-schema §6.1).

상태(생성자 학습 진행도):
  early  학습 초반 — 생성자 분포(파랑)가 실제 데이터 분포(회색)와 멀리 떨어짐.
  mid    학습 중반 — 두 분포가 일부 겹치기 시작함.
  late   학습 후반 — 거의 포개져 최적 판별자도 D(x) ≈ 0.5 로 찍을 수밖에 없음.

1D 토이. 실제 데이터 p_r = N(4, 1). 생성자 p_g = N(mu_g, sigma_g).
각 프레임에 최적 판별자 곡선 D*(x) = p_r / (p_r + p_g) (주황 점선, 0~1 스케일)과
D = 0.5 수평선, 두 밀도가 만나는 판별 경계(수직 점선)를 함께 표시. (9.3 memo ②)

2026-07-18 재렌더: memo ②의 "판별 경계와 D≈0.5 영역 표시" 반영 +
고정 캔버스 1280x720(conversion-spec §6.1 — bbox tight 금지). 밀도는 해석적 곡선.

렌더 도구: matplotlib(vizstyle). 프레임 안 한글 없음.
실행(레포 루트에서):
  tools/viz/.venv/bin/python _workspace/content/math/generative-ai-math/visualizations/src/gan-convergence-states.py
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "gan-convergence-states"
OUT.mkdir(parents=True, exist_ok=True)

MU_R, SIG_R = 4.0, 1.0            # 실제 데이터 분포(고정 목표)
X = np.linspace(-6.0, 10.0, 1200)
Y_MAX = 0.46                       # 밀도 축 상한 (D* 곡선은 이 높이로 스케일)

STATES = {
    "early": (0.0, 1.8, "early: easy to tell real from fake"),
    "mid":   (2.5, 1.3, "mid: the two distributions start to overlap"),
    "late":  (3.95, 1.02, "late: almost identical  ->  D(x) = 0.5 everywhere"),
}


def norm_pdf(x, mu, sig):
    return np.exp(-0.5 * ((x - mu) / sig) ** 2) / (sig * np.sqrt(2 * np.pi))


def render(state, mu_g, sig_g, title):
    p_r = norm_pdf(X, MU_R, SIG_R)
    p_g = norm_pdf(X, mu_g, sig_g)
    d_star = p_r / (p_r + p_g)                 # 최적 판별자

    f = plt.figure(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax = f.add_axes([0.08, 0.11, 0.87, 0.68])
    ax.set_facecolor(CANVAS)

    ax.fill_between(X, p_r, color=MUTED, alpha=0.30, zorder=2)
    ax.plot(X, p_r, color=MUTED, linewidth=3.0, zorder=3, label="real data  p_r(x)")
    ax.fill_between(X, p_g, color=PRIMARY, alpha=0.22, zorder=2)
    ax.plot(X, p_g, color=PRIMARY, linewidth=3.2, zorder=4, label="generator  p_g(x)")

    # 최적 판별자 D*(x) — 0~1 을 밀도 축 높이로 스케일해 겹쳐 그림
    ax.plot(X, d_star * Y_MAX, color=ORANGE, linewidth=2.8, linestyle="--",
            zorder=5, label="optimal D(x)   (0..1 scale)")
    ax.axhline(0.5 * Y_MAX, color=ORANGE, linewidth=1.4, linestyle=":",
               alpha=0.8, zorder=1)
    ax.text(-5.7, 0.5 * Y_MAX + 0.008, "D = 0.5", fontsize=13, color=ORANGE,
            fontweight="bold")

    # 판별 경계: 두 평균 사이에서 p_r = p_g 가 되는 지점 (D* = 0.5)
    lo, hi = sorted([mu_g, MU_R])
    mask = (X >= lo) & (X <= hi)
    if mask.any():
        i = np.argmin(np.abs(p_r[mask] - p_g[mask]))
        xb = X[mask][i]
        ax.axvline(xb, color=INK, linewidth=2.0, linestyle="--", zorder=5)
        ax.text(xb - 0.18, Y_MAX * 0.965, "decision boundary", fontsize=13,
                color=INK, fontweight="bold", ha="right")

    ax.set_xlim(X[0], X[-1])
    ax.set_ylim(0, Y_MAX)
    ax.set_xlabel("x  (data value)", fontsize=13, color=INK)
    ax.set_ylabel("density", fontsize=13, color=INK)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=10)
    leg = ax.legend(loc="upper right", frameon=False, fontsize=12.5)
    for txt in leg.get_texts():
        txt.set_color(INK)

    f.text(0.5, 0.935, title, ha="center", fontsize=23, color=PRIMARY, fontweight="bold")
    f.text(0.5, 0.875,
           f"generator mean = {mu_g:.2f}   (real mean = {MU_R:.2f},  gap = {abs(MU_R - mu_g):.2f})",
           ha="center", fontsize=15, color=MUTED)

    f.savefig(OUT / f"{state}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("saved", state)


if __name__ == "__main__":
    for name, (mu_g, sig_g, title) in STATES.items():
        render(name, mu_g, sig_g, title)

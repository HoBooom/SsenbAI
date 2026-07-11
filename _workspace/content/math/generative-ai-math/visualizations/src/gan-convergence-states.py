#!/usr/bin/env python3
"""gan-convergence-states — 생성자 분포가 실제 데이터 분포로 수렴 (content-schema §6.1).

상태(생성자 학습 진행도):
  early  학습 초반 — 생성자 분포(파랑)가 실제 데이터 분포(회색)와 많이 다름.
  mid    학습 중반 — 두 분포가 서로 다가가며 겹치기 시작함.
  late   학습 후반 — 생성자 분포가 실제 데이터 분포와 거의 겹침.

1D 토이. 실제 데이터 ~ N(4.0, 1.0). 생성자는 파라미터 (mu_g, sigma_g)로
고정 노이즈 z를 x = mu_g + sigma_g * z 로 변환(생성자 원리 그대로).
매 라운드 실제 데이터의 평균/표준편차 쪽으로 조금씩 갱신(간단한 반복 시뮬레이션).
고정 시드로 완전 재현.

렌더 도구: matplotlib (기하 Scene이 아닌 단순 분포 플롯 — math-track.md §5 renderer 허용).
실행: python3 gan-convergence-states.py  → ../frames/gan-convergence-states/{state}.webp
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# SsenbAI math viz 팔레트 (design.md / apple-design-system 정합 — math-track.md §5)
CANVAS = "#ffffff"
INK = "#1d1d1f"
PRIMARY = "#0066cc"   # 생성자(학습하며 움직이는 쪽) — 단일 블루 액센트
MUTED = "#86868b"     # 실제 데이터(고정된 목표)

OUT = Path(__file__).resolve().parent.parent / "frames" / "gan-convergence-states"

N = 6000
X_LO, X_HI = -6.0, 10.0
BINS = np.linspace(X_LO, X_HI, 46)

# 실제 데이터 분포(목표) — 고정
real = np.random.default_rng(0).normal(4.0, 1.0, N)
REAL_MEAN, REAL_STD = float(real.mean()), float(real.std())

# 생성자 고정 노이즈 z (생성자는 z를 x = mu_g + sigma_g*z 로 변환)
z = np.random.default_rng(1).standard_normal(N)


def train_snapshots():
    """간단한 반복 갱신으로 (mu_g, sigma_g) 궤적을 만들고 3개 스냅샷을 돌려준다."""
    mu_g, sig_g = 0.0, 2.5      # 학습 시작 — 목표와 멀리 떨어짐
    lr = 0.15
    snaps = {}
    capture = {1: "early", 6: "mid", 40: "late"}
    for r in range(1, 41):
        mu_g += lr * (REAL_MEAN - mu_g)     # 평균을 실제 쪽으로
        sig_g += lr * (REAL_STD - sig_g)    # 퍼짐을 실제 쪽으로
        if r in capture:
            snaps[capture[r]] = (mu_g, sig_g)
    return snaps


def render(state: str, mu_g: float, sig_g: float) -> None:
    gen = mu_g + sig_g * z       # 생성자가 만든 샘플

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    ax.hist(real, bins=BINS, density=True, color=MUTED, alpha=0.55,
            edgecolor=MUTED, linewidth=0.6, zorder=2, label="real data")
    ax.hist(gen, bins=BINS, density=True, color=PRIMARY, alpha=0.50,
            edgecolor=PRIMARY, linewidth=0.9, zorder=3, label="generator")

    ax.axvline(REAL_MEAN, color=MUTED, linewidth=1.6, linestyle="--", zorder=4)
    ax.axvline(mu_g, color=PRIMARY, linewidth=1.8, linestyle="--", zorder=5)

    gap = abs(REAL_MEAN - mu_g)
    ax.text(0.03, 0.94, f"generator mean = {mu_g:.2f}   (target = {REAL_MEAN:.2f})",
            transform=ax.transAxes, fontsize=19, color=PRIMARY, fontweight="bold")
    ax.text(0.03, 0.87, f"gap to real = {gap:.2f}",
            transform=ax.transAxes, fontsize=14, color=MUTED)

    ax.set_xlim(X_LO, X_HI)
    ax.set_ylim(0, 0.46)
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

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp  (mu_g={mu_g:.3f}, sigma_g={sig_g:.3f}, gap={gap:.3f})")


if __name__ == "__main__":
    print(f"real: mean={REAL_MEAN:.4f}, std={REAL_STD:.4f}")
    snaps = train_snapshots()
    for name in ("early", "mid", "late"):
        mu_g, sig_g = snaps[name]
        render(name, mu_g, sig_g)

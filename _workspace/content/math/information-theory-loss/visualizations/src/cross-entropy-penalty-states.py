#!/usr/bin/env python3
"""cross-entropy-penalty-states — 예측 분포와 정답(one-hot) 분포 사이 벌점 3상태 (content-schema §6.1).

상태: good(정답 클래스에 확률 몰림 — CE 낮음) / mixed(애매 — CE 중간) / bad(정답 클래스 확률 낮음 — CE 높음).
정답 p는 one-hot(정답 클래스=1.0), 예측 q는 확률 분포. cross-entropy H(p,q) = -sum p*log q 를
실제로 계산해 라벨에 표시. one-hot이므로 실제로 살아남는 항은 정답 클래스의 -log(q_correct) 하나뿐임을 그림으로 보인다.

렌더 도구: matplotlib (기하 Scene이 아닌 단순 막대 플롯 — math-track.md §5 renderer 허용).
한글 금지(프레임 텍스트는 전부 ASCII). 실행: python3 cross-entropy-penalty-states.py
  → ../frames/cross-entropy-penalty-states/{state}.webp
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# SsenbAI math viz 팔레트 (design.md / apple-design-system 정합 — math-track.md §5)
CANVAS = "#ffffff"
INK = "#1d1d1f"
PRIMARY = "#0066cc"
MUTED = "#86868b"

OUT = Path(__file__).resolve().parent.parent / "frames" / "cross-entropy-penalty-states"

CORRECT = 2  # 정답 클래스 인덱스
P = np.array([0.0, 0.0, 1.0, 0.0])  # 정답 분포 (one-hot)

# 각 상태의 예측 분포 q (합 = 1). 코드 시연 블록과 같은 good/bad 값을 공유한다.
STATES = {
    "good": {"q": np.array([0.05, 0.10, 0.80, 0.05]), "note": "good prediction"},
    "mixed": {"q": np.array([0.20, 0.25, 0.40, 0.15]), "note": "unsure prediction"},
    "bad": {"q": np.array([0.35, 0.35, 0.10, 0.20]), "note": "bad prediction"},
}


def cross_entropy(p: np.ndarray, q: np.ndarray) -> float:
    return float(-np.sum(p * np.log(q)))


def render(state: str, q: np.ndarray, note: str) -> None:
    ce = cross_entropy(P, q)
    q_correct = float(q[CORRECT])
    n = len(q)
    x = np.arange(n)
    width = 0.38

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    # 정답 분포 p (one-hot) — 회색 윤곽 막대("여기에 확률이 몰려야 한다")
    ax.bar(x - width / 2, P, width=width, facecolor="none", edgecolor=MUTED,
           linewidth=2.0, hatch="//", zorder=2, label="ground truth p (one-hot)")
    # 예측 분포 q — 파란 채움 막대
    ax.bar(x + width / 2, q, width=width, color=PRIMARY, alpha=0.9,
           zorder=3, label="prediction q")

    # 각 예측 막대 위 확률값
    for xi, qi in zip(x + width / 2, q):
        ax.text(xi, qi + 0.02, f"{qi:.2f}", ha="center", va="bottom",
                fontsize=12, color=INK)

    # 정답 클래스에서 살아남는 유일한 항 강조
    ax.annotate(
        f"only this term survives:  -log({q_correct:.2f}) = {-np.log(q_correct):.4f}",
        xy=(CORRECT + width / 2, q_correct), xytext=(0.5, 0.80),
        textcoords="axes fraction", ha="center", fontsize=14, color=PRIMARY,
        arrowprops=dict(arrowstyle="-|>", color=PRIMARY, lw=1.6), zorder=5,
    )

    # 상태 + cross-entropy 값 (핵심 라벨)
    ax.text(0.02, 0.96, note, transform=ax.transAxes, fontsize=20,
            color=PRIMARY, fontweight="bold", va="top")
    ax.text(0.02, 0.895, r"cross-entropy  $H(p,q) = -\sum_x p(x)\log q(x)$",
            transform=ax.transAxes, fontsize=14, color=MUTED, va="top")
    ax.text(0.02, 0.835, f"H(p, q) = {ce:.4f}", transform=ax.transAxes,
            fontsize=18, color=INK, fontweight="bold", va="top")

    ax.set_xticks(x)
    ax.set_xticklabels([f"class {i}" + ("  (correct)" if i == CORRECT else "")
                        for i in range(n)], fontsize=12, color=INK)
    ax.set_ylim(0, 1.15)
    ax.set_ylabel("probability", fontsize=13, color=INK)
    ax.legend(loc="upper right", frameon=False, fontsize=13)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=11)
    ax.set_axisbelow(True)
    ax.yaxis.grid(True, color=MUTED, alpha=0.15, linewidth=0.8)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp  (CE={ce:.4f}, q_correct={q_correct:.2f})")


if __name__ == "__main__":
    for name, cfg in STATES.items():
        render(name, cfg["q"], cfg["note"])

#!/usr/bin/env python3
"""policy-shift-states — REINFORCE 학습 전/후 정책 분포 2상태 프레임 렌더 (content-schema §6.1).

상태: before(학습 전 — 두 행동 확률이 거의 균등) / after(학습 후 — 보상이 컸던 행동 쪽으로 확률 이동).
2-행동 밴딧(A=+1, B=-1)에서 softmax 정책에 실제 REINFORCE 업데이트를 돌려
학습 전(균등)과 학습 후의 행동 확률 분포를 막대그래프로 그린다(가짜 데이터 아님).

렌더 도구: matplotlib (기하 Scene이 아닌 단순 막대 플롯 — math-track.md §5 renderer 허용).
실행: python3 policy-shift-states.py  → ../frames/policy-shift-states/{state}.webp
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "policy-shift-states"

REWARD = {0: +1.0, 1: -1.0}  # 행동 A는 +1, 행동 B는 -1을 주는 1-스텝 밴딧
LR = 0.1
STEPS = 30
SEED = 0


def policy(theta: np.ndarray) -> np.ndarray:
    """softmax 정책 π_θ(a)."""
    e = np.exp(theta - theta.max())
    return e / e.sum()


def reinforce() -> tuple[np.ndarray, np.ndarray]:
    """학습 전(균등)과 학습 후의 행동 확률 분포를 실제 REINFORCE로 계산해 돌려준다."""
    rng = np.random.default_rng(SEED)
    theta = np.array([0.0, 0.0])
    p_before = policy(theta)
    for _ in range(STEPS):
        p = policy(theta)
        a = rng.choice(2, p=p)  # 정책대로 행동을 뽑아 환경에 넣는다
        r = REWARD[a]  # 환경이 돌려준 보상(미분 불가)
        grad_logp = (np.arange(2) == a) - p  # ∇θ log π_θ(a)
        theta = theta + LR * r * grad_logp  # REINFORCE gradient ascent 한 걸음
    p_after = policy(theta)
    return p_before, p_after


def render(state: str, probs: np.ndarray, note: str) -> None:
    labels = ["action A  (reward +1)", "action B  (reward -1)"]
    x = np.arange(2)

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    bars = ax.bar(x, probs, width=0.55, color=PRIMARY, zorder=3)
    for xi, pv in zip(x, probs):
        ax.text(xi, pv + 0.02, f"{pv:.2f}", ha="center", va="bottom",
                fontsize=22, color=INK, fontweight="bold")

    # 균등 분포(0.5) 기준선 — 학습 전후 비교의 앵커
    ax.axhline(0.5, color=MUTED, linewidth=1.4, linestyle=(0, (5, 4)), zorder=1)
    ax.text(1.46, 0.5, "uniform (0.50)", ha="right", va="bottom",
            fontsize=13, color=MUTED)

    # 상태 제목은 축 위쪽 여백에 둔다(막대 값 라벨과 겹치지 않도록)
    ax.set_title(note, fontsize=21, color=PRIMARY, fontweight="bold",
                 loc="left", pad=16)
    ax.text(0.985, 0.96, r"policy  $\pi_\theta(a)$", transform=ax.transAxes,
            fontsize=15, color=MUTED, va="top", ha="right")

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=15, color=INK)
    ax.set_ylim(0.0, 1.05)
    ax.set_ylabel("probability  P(a)", fontsize=14, color=INK)
    ax.set_yticks([0.0, 0.25, 0.5, 0.75, 1.0])
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=11)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp  probs={probs.round(3)}")


if __name__ == "__main__":
    before, after = reinforce()
    render("before", before, "before training  (step 0)")
    render("after", after, "after training  (step 30)")

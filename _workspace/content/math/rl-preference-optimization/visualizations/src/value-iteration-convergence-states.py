#!/usr/bin/env python3
"""value-iteration-convergence-states — value iteration 수렴 3상태 프레임 렌더 (content-schema §6.1).

상태: iter0(모든 V=0) / iter-mid(일부 수렴) / iter-converged(안정된 V값).
5상태 체인 MDP(0.8 우측 이동·0.2 정지, s4=goal 흡수·보상 1)에서
Bellman expectation 갱신 V <- R + gamma * (P @ V)를 실제로 반복해
각 상태 V값을 막대그래프로 그린다(가짜 데이터 아님).

렌더 도구: matplotlib (기하 Scene이 아닌 단순 플롯 — math-track.md §5 renderer 허용).
실행: python3 value-iteration-convergence-states.py
  → ../frames/value-iteration-convergence-states/{state}.webp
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "value-iteration-convergence-states"

GAMMA = 0.9
R = np.array([0.0, 0.0, 0.0, 0.0, 1.0])  # 보상: goal(s4)=1
P = np.array([
    [0.2, 0.8, 0.0, 0.0, 0.0],
    [0.0, 0.2, 0.8, 0.0, 0.0],
    [0.0, 0.0, 0.2, 0.8, 0.0],
    [0.0, 0.0, 0.0, 0.2, 0.8],
    [0.0, 0.0, 0.0, 0.0, 1.0],  # goal 흡수
])
LABELS = ["s0", "s1", "s2", "s3", "s4(goal)"]

# 각 iteration에서의 V값을 저장(iteration 0 = 모두 0 포함)
HISTORY = [np.zeros(5)]
V = np.zeros(5)
for _ in range(80):
    V = R + GAMMA * (P @ V)
    HISTORY.append(V.copy())

# 상태 정의: 반복 0(모두 0) / 반복 중간 8(절반쯤 자람) / 반복 80(수렴·안정)
STATES = {
    "iter0": {"k": 0, "note": "iteration 0"},
    "iter-mid": {"k": 8, "note": "iteration 8"},
    "iter-converged": {"k": 80, "note": "iteration 80"},
}

# y축은 세 상태에서 동일하게 고정(수렴값 기준) — 막대가 자라나는 것을 비교
Y_MAX = float(HISTORY[-1].max()) * 1.12  # ~= 11.2


def render(state: str, k: int, note: str) -> None:
    vals = HISTORY[k]
    x = np.arange(len(LABELS))

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    # 수렴값(옅은 회색)을 배경 참조로 먼저 깐다
    ax.bar(x, HISTORY[-1], width=0.62, color=MUTED, alpha=0.18, zorder=1)
    # 현재 iteration의 V값(블루)
    bars = ax.bar(x, vals, width=0.62, color=PRIMARY, alpha=0.9, zorder=2)

    for xi, v in zip(x, vals):
        ax.text(xi, v + Y_MAX * 0.015, f"{v:.2f}", ha="center", va="bottom",
                fontsize=15, color=INK, fontweight="bold", zorder=3)

    ax.text(0.02, 0.95, note, transform=ax.transAxes, fontsize=22,
            color=PRIMARY, fontweight="bold")
    ax.text(0.02, 0.885, r"$V \leftarrow R + \gamma\,(P\,V)$",
            transform=ax.transAxes, fontsize=15, color=MUTED)

    ax.set_xticks(x)
    ax.set_xticklabels(LABELS, fontsize=13, color=INK)
    ax.set_ylim(0, Y_MAX)
    ax.set_ylabel("V(s)  —  expected discounted return", fontsize=13, color=INK)
    ax.set_xlabel("state", fontsize=13, color=INK)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=10)
    ax.grid(axis="y", color=MUTED, alpha=0.15, zorder=0)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp (iter={k}, V={np.round(vals, 2)})")


if __name__ == "__main__":
    for name, cfg in STATES.items():
        render(name, cfg["k"], cfg["note"])

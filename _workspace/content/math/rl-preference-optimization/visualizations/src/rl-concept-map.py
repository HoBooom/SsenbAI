#!/usr/bin/env python3
"""rl-concept-map — 10장 전체 개념 지도, 정적 1상태 (content-schema §6.1).

MDP → Value/Bellman → Policy Gradient → Actor-Critic/PPO → Reward Model/RLHF/DPO
다섯 정거장이 하나의 학습 경로로 이어짐을 한눈에 보여 준다.
단일 상태 → recenter + tight 저장 허용 (conversion-spec §3).

렌더: tools/viz/.venv/bin/python rl-concept-map.py → ../frames/rl-concept-map/main.webp
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
from vizstyle import *  # noqa: E402,F403

OUT = HERE.parent.parent / "frames" / "rl-concept-map"
OUT.mkdir(parents=True, exist_ok=True)

W, H, GAP = 4.4, 1.7, 0.8
NODES = [
    ("10.1  MDP", r"$\mathcal{M}=(S,A,P,R,\gamma)$", "write the problem"),
    ("10.2  Value", r"$V(s)$,  Bellman", "score the states"),
    ("10.3  Policy Grad", r"$\nabla_\theta \log \pi_\theta$", "push the policy"),
    ("10.4  AC / PPO", r"$\hat{A}$,  clip", "stabilize updates"),
    ("10.5  RLHF / DPO", r"$P(A \succ B)$", "preference as reward"),
]


def node(ax, x, y, spec, last=False):
    title, formula, sub = spec
    ax.add_patch(Rectangle((x, y), W, H,
                           facecolor=PRIMARY_FILL if last else "#ffffff",
                           edgecolor=PRIMARY if last else INK,
                           linewidth=2.8 if last else 2.4, zorder=2, joinstyle="miter"))
    cy = y + H / 2
    ax.text(x + W / 2, cy + 0.5, title, ha="center", va="center", fontsize=13.5,
            color=PRIMARY, fontweight="bold", zorder=3)
    ax.text(x + W / 2, cy, formula, ha="center", va="center", fontsize=12.5,
            color=INK, zorder=3)
    ax.text(x + W / 2, cy - 0.5, sub, ha="center", va="center", fontsize=11,
            color=MUTED, zorder=3)


def flow_arrow(ax, p0, p1):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=22,
                                 color=INK, linewidth=2.6, zorder=1))


if __name__ == "__main__":
    f, ax = fig(12.8, 7.2)

    # 2행 스네이크: 위 3개(→), 아래로 꺾여 2개(←)
    Y1, Y2 = 1.2, -1.7
    xs1 = [-7.8, -2.6, 2.6]
    for i, x in enumerate(xs1):
        node(ax, x, Y1, NODES[i])
        if i < 2:
            flow_arrow(ax, (x + W + 0.08, Y1 + H / 2), (x + W + GAP - 0.08, Y1 + H / 2))
    node(ax, 2.6, Y2, NODES[3])
    node(ax, -2.6, Y2, NODES[4], last=True)
    flow_arrow(ax, (2.6 + W / 2, Y1 - 0.08), (2.6 + W / 2, Y2 + H + 0.08))
    flow_arrow(ax, (2.6 - 0.08, Y2 + H / 2), (-2.6 + W + 0.08, Y2 + H / 2))

    ax.text(-0.4, Y1 + H + 0.85, "one reinforcement-learning path", ha="center",
            va="center", fontsize=16, color=MUTED, fontweight="bold", zorder=3)
    ax.text(-0.4, Y2 - 0.8,
            "game AI  ·  robot control  ·  LLM alignment — same engine, different rewards",
            ha="center", va="center", fontsize=13, color=MUTED, zorder=3)

    recenter(f, ax, pad=0.12)
    save(f, str(OUT / "main.webp"))

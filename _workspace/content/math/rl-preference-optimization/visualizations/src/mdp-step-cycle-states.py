#!/usr/bin/env python3
"""mdp-step-cycle-states — MDP 한 스텝 순환(s → a → r → s') 4상태 프레임 렌더 (content-schema §6.1).

상태: observe(상태 s 관측) / act(행동 a 선택) / reward(이동 + 보상 r 수령) / repeat(s'가 새 s가 되어 반복).
왼쪽: 4x3 격자 미로(벽 2칸, 목표 G 칸 +1). 에이전트가 (1,1)에서 오른쪽 행동으로 (2,1)로 이동.
오른쪽: state s → action a → reward r, next s' 순환 도식 — 각 상태에서 해당 단계만 블루 강조.

다중 상태 → 고정 캔버스 1280x720 (bbox_inches 미사용 — 상태 간 픽셀 크기 고정, conversion-spec §6.1).
렌더: tools/viz/.venv/bin/python mdp-step-cycle-states.py → ../frames/mdp-step-cycle-states/{state}.webp
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[6]  # src -> visualizations -> lesson -> math -> content -> _workspace -> SsenbAI
sys.path.insert(0, str(ROOT / "tools" / "viz"))
from vizstyle import *  # noqa: E402,F403 — 팔레트·fig·sq (DESIGN.md 정본)

OUT = HERE.parent.parent / "frames" / "mdp-step-cycle-states"
OUT.mkdir(parents=True, exist_ok=True)

WALLS = {(1, 2), (2, 0)}   # 벽 칸
GOAL = (3, 1)              # 목표 칸 (+1)
AGENT_FROM = (1, 1)        # 전이 전 에이전트 칸
AGENT_TO = (2, 1)          # 전이 후 에이전트 칸

# 오른쪽 순환 도식 박스 (x, y, w, h)
BOX_W, BOX_H = 3.0, 0.62
BOX_X = 5.6
CYCLE = [
    ("state",  (BOX_X, 2.55), "state  s"),
    ("action", (BOX_X, 1.55), "action  a"),
    ("reward", (BOX_X, 0.55), "reward  r,  next  s'"),
]


def box(ax, x, y, text, active, w=BOX_W, h=BOX_H):
    edge = PRIMARY if active else FAINT
    face = PRIMARY_FILL if active else "#ffffff"
    tcol = PRIMARY if active else MUTED
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=2.8 if active else 1.6, zorder=2, joinstyle="miter"))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=17,
            color=tcol, fontweight="bold", zorder=3)


def arrow(ax, p0, p1, active, style="-|>", rad=0.0):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=22,
                                 color=PRIMARY if active else FAINT,
                                 linewidth=3.0 if active else 1.4,
                                 connectionstyle=f"arc3,rad={rad}", zorder=5))


def draw_grid(ax, agent, show_actions=False, show_move=False, relabel=False):
    for gx in range(4):
        for gy in range(3):
            if (gx, gy) in WALLS:
                sq(ax, gx, gy, "", face="#e5e7eb", edge=FAINT, lw=1.6)
            elif (gx, gy) == GOAL:
                sq(ax, gx, gy, "G", face="#ffffff", edge=INK, tcol=INK, lw=2.4, fs=22)
                ax.text(gx + 0.5, gy + 0.24, "+1", ha="center", va="center",
                        fontsize=13, color=MUTED, fontweight="bold", zorder=3)
            else:
                sq(ax, gx, gy, "", face="#ffffff", edge=INK, lw=2.4)
    # 에이전트: 각진 파란 사각형
    axp, ayp = agent
    pad = 0.16
    ax.add_patch(Rectangle((axp + pad, ayp + pad), 1 - 2 * pad, 1 - 2 * pad,
                           facecolor=PRIMARY, edgecolor=INK, linewidth=2.0, zorder=4,
                           joinstyle="miter"))
    label = "s'" if relabel else "s"
    ax.text(axp + 0.5, ayp + 0.5, label, ha="center", va="center", fontsize=20,
            color="#ffffff", fontweight="bold", zorder=5)
    if show_actions:
        cx, cy = AGENT_FROM[0] + 0.5, AGENT_FROM[1] + 0.5
        for dx, dy, chosen in [(1, 0, True), (-1, 0, False), (0, 1, False), (0, -1, False)]:
            arrow(ax, (cx + dx * 0.42, cy + dy * 0.42), (cx + dx * 0.92, cy + dy * 0.92), chosen)
        ax.text(cx + 0.95, cy + 0.3, "a", fontsize=18, color=PRIMARY,
                fontweight="bold", ha="center", zorder=6)
    if show_move:
        arrow(ax, (AGENT_FROM[0] + 0.55, AGENT_FROM[1] + 0.5),
              (AGENT_TO[0] + 0.26, AGENT_TO[1] + 0.5), True)
        ax.text(AGENT_TO[0] + 0.5, -0.42, "r = 0", fontsize=16, color=PRIMARY,
                fontweight="bold", ha="center", zorder=6)


def render(state, title, agent, active_boxes, show_actions=False, show_move=False,
           relabel=False, loop_active=False):
    f, ax = fig(12.8, 7.2)
    draw_grid(ax, agent, show_actions=show_actions, show_move=show_move, relabel=relabel)
    for key, (bx, by), text in CYCLE:
        box(ax, bx, by, text, key in active_boxes)
    # 순환 화살표: state→action→reward, reward→state 루프(오른쪽 바깥)
    arrow(ax, (BOX_X + BOX_W / 2, 2.55), (BOX_X + BOX_W / 2, 1.55 + BOX_H),
          "action" in active_boxes)
    arrow(ax, (BOX_X + BOX_W / 2, 1.55), (BOX_X + BOX_W / 2, 0.55 + BOX_H),
          "reward" in active_boxes)
    arrow(ax, (BOX_X + BOX_W + 0.04, 0.55 + BOX_H / 2), (BOX_X + BOX_W + 0.04, 2.55 + BOX_H / 2),
          loop_active, rad=0.55)
    ax.text(BOX_X + BOX_W + 1.28, 1.86, "repeat", fontsize=14,
            color=PRIMARY if loop_active else MUTED,
            fontweight="bold", ha="center", zorder=5)
    ax.text(-0.5, 3.62, title, fontsize=22, color=PRIMARY, fontweight="bold",
            ha="left", va="center", zorder=5)
    # 고정 캔버스: 모든 상태 동일 limits
    ax.set_xlim(-0.9, 10.6)
    ax.set_ylim(-0.55, 4.05)
    f.savefig(OUT / f"{state}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("saved", state + ".webp")


if __name__ == "__main__":
    render("observe", "1. observe state s", AGENT_FROM, {"state"})
    render("act", "2. choose action a", AGENT_FROM, {"action"}, show_actions=True)
    render("reward", "3. move, receive reward r", AGENT_TO, {"reward"}, show_move=True)
    render("repeat", "4. s' becomes the new s — repeat", AGENT_TO, {"state"},
           relabel=True, loop_active=True)

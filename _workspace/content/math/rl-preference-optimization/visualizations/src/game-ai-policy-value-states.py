#!/usr/bin/env python3
"""game-ai-policy-value-states — 게임 AI의 정책망·가치망 역할 3상태 프레임 렌더 (content-schema §6.1).

바둑판 상태 → 정책망이 후보 수 확률 출력 → 가치망이 현재 국면 점수 출력 → 승패 보상으로 업데이트.
상태: policy(정책망 강조 — 후보 수 확률 막대) / value(가치망 강조 — 국면 점수) /
      learn(승패 보상이 두 망을 업데이트하는 피드백 강조).

다중 상태 → 고정 캔버스 1280x720, 모든 상태 동일 limits (conversion-spec §6.1).
렌더: tools/viz/.venv/bin/python game-ai-policy-value-states.py → ../frames/game-ai-policy-value-states/{state}.webp
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
from vizstyle import *  # noqa: E402,F403

OUT = HERE.parent.parent / "frames" / "game-ai-policy-value-states"
OUT.mkdir(parents=True, exist_ok=True)

# 9x9 바둑판 (좌측), 돌 몇 점
BOARD_X, BOARD_Y, BOARD_S = -7.6, -2.0, 4.0
STONES = [(2, 6, "b"), (3, 5, "w"), (4, 6, "b"), (5, 4, "w"), (3, 3, "b"), (6, 6, "w")]

PROBS = [("d5", 0.52), ("c3", 0.31), ("g7", 0.17)]   # 정책망 후보 수 확률
V_SCORE = 0.72                                        # 가치망 승률 추정


def net_box(ax, x, y, w, h, lines, active):
    edge = PRIMARY if active else FAINT
    face = PRIMARY_FILL if active else "#ffffff"
    tcol = PRIMARY if active else MUTED
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=2.8 if active else 1.6, zorder=2, joinstyle="miter"))
    n = len(lines)
    for i, t in enumerate(lines):
        ax.text(x + w / 2, y + h * (n - i - 0.5) / n, t, ha="center", va="center",
                fontsize=13.5 if n == 1 and w > 4 else 14.5, color=tcol,
                fontweight="bold", zorder=3)


def arr(ax, p0, p1, active, rad=0.0):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=22,
                                 color=PRIMARY if active else FAINT,
                                 linewidth=3.0 if active else 1.4,
                                 connectionstyle=f"arc3,rad={rad}", zorder=1))


def draw_board(ax):
    step = BOARD_S / 8
    for i in range(9):
        c = FAINT
        ax.plot([BOARD_X, BOARD_X + BOARD_S],
                [BOARD_Y + i * step, BOARD_Y + i * step], color=c, linewidth=1.2, zorder=1)
        ax.plot([BOARD_X + i * step, BOARD_X + i * step],
                [BOARD_Y, BOARD_Y + BOARD_S], color=c, linewidth=1.2, zorder=1)
    ax.add_patch(Rectangle((BOARD_X, BOARD_Y), BOARD_S, BOARD_S, facecolor="none",
                           edgecolor=INK, linewidth=2.4, zorder=2, joinstyle="miter"))
    for gx, gy, col in STONES:
        ax.plot([BOARD_X + gx * step], [BOARD_Y + gy * step], marker="o",
                markersize=15, color=INK if col == "b" else "#ffffff",
                markeredgecolor=INK, markeredgewidth=2.0, zorder=3)
    ax.text(BOARD_X + BOARD_S / 2, BOARD_Y - 0.55, "board state  s", ha="center",
            va="center", fontsize=14, color=INK, fontweight="bold", zorder=3)


def render(state_id, title, policy_on, value_on, learn_on):
    f, ax = fig(12.8, 7.2)
    ax.set_aspect("auto")
    draw_board(ax)

    # 정책망(위) — 후보 수 확률 막대
    net_box(ax, -1.6, 1.35, 3.3, 1.05, ["policy net", r"$\pi_\theta(a\mid s)$"], policy_on)
    arr(ax, (BOARD_X + BOARD_S, 1.0), (-1.65, 1.85), policy_on, rad=-0.15)
    bx, bw = 2.7, 0.62
    for i, (mv, p) in enumerate(PROBS):
        y = 2.25 - i * 0.78
        color = PRIMARY if policy_on else FAINT
        ax.add_patch(Rectangle((bx, y), 3.6 * p, bw, facecolor=color, edgecolor=INK,
                               linewidth=1.6, zorder=2, joinstyle="miter"))
        ax.text(bx + 3.6 * p + 0.15, y + bw / 2, f"{mv}  {p:.2f}", ha="left",
                va="center", fontsize=13,
                color=INK if policy_on else MUTED, fontweight="bold", zorder=3)
    ax.text(bx, 2.25 + bw + 0.32, "candidate moves", ha="left", va="center",
            fontsize=12, color=PRIMARY if policy_on else MUTED,
            fontweight="bold", zorder=3)

    # 가치망(아래) — 국면 점수
    net_box(ax, -1.6, -2.0, 3.3, 1.05, ["value net", r"$V_\phi(s)$"], value_on)
    arr(ax, (BOARD_X + BOARD_S, -0.7), (-1.65, -1.5), value_on, rad=0.15)
    ax.text(2.7, -1.15, f"win prob = {V_SCORE:.2f}", ha="left", va="center",
            fontsize=16, color=PRIMARY if value_on else MUTED,
            fontweight="bold", zorder=3)
    ax.text(2.7, -1.75, "how good is this board?", ha="left", va="center",
            fontsize=12, color=MUTED, zorder=3)

    # 승패 보상 피드백
    net_box(ax, 2.3, -3.6, 5.1, 1.0, ["game result:  win  ->  r = +1"], learn_on)
    arr(ax, (4.6, -2.6), (0.9, -2.0), learn_on, rad=-0.2)
    arr(ax, (4.6, -2.6), (1.7, 1.32), learn_on, rad=-0.32)
    ax.text(4.85, -3.95, "update both nets", ha="center", va="center", fontsize=12.5,
            color=PRIMARY if learn_on else FAINT, fontweight="bold", zorder=3)

    ax.text(-7.6, 3.6, title, fontsize=21, color=PRIMARY, fontweight="bold",
            ha="left", va="top", zorder=5)
    ax.set_xlim(-8.0, 7.6)
    ax.set_ylim(-4.15, 3.85)
    f.savefig(OUT / f"{state_id}.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("saved", state_id + ".webp")


if __name__ == "__main__":
    render("policy", "1. policy net proposes moves", True, False, False)
    render("value", "2. value net scores the board", False, True, False)
    render("learn", "3. win/lose reward updates both", False, False, True)

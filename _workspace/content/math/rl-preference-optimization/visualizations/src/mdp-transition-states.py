#!/usr/bin/env python3
"""mdp-transition-states — MDP 한 스텝 전이 2상태 프레임 렌더 (content-schema §6.1).

상태: before(전이 전 — 상태 s에서 가능한 행동 표시) / after(전이 후 — 행동을 취해 s'로 이동, 보상 획득).
작은 격자세계(grid world)에서 에이전트가 한 칸 이동하는 것을 실제 좌표로 그린다.
학습 포인트: "상태 s → 행동 a → 보상 r → 다음 상태 s'"의 순환 루프를 눈에 보이게.

렌더 도구: matplotlib (기하 Scene이 아닌 도식 플롯 — math-track.md §5 renderer 허용).
실행: python3 mdp-transition-states.py  → ../frames/mdp-transition-states/{state}.webp
한글 금지(렌더 폰트 안전) — 라벨은 모두 영문/수식.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle, Circle, FancyBboxPatch

# SsenbAI math viz 팔레트 (design.md / apple-design-system 정합 — math-track.md §5)
CANVAS = "#ffffff"
INK = "#1d1d1f"
PRIMARY = "#0066cc"
MUTED = "#86868b"

OUT = Path(__file__).resolve().parent.parent / "frames" / "mdp-transition-states"

# --- 격자세계 기하 ---------------------------------------------------------
# 4열 x 3행 grid world. 각 칸은 1.2 단위 정사각형. 좌하단 칸 좌표계 원점 근처.
COLS, ROWS = 4, 3
CELL = 1.2
GX0, GY0 = 0.8, 1.4        # grid 좌하단 코너 (data 좌표)

# 셀 인덱스(col,row) -> 셀 중심 좌표
def center(col: int, row: int):
    return (GX0 + (col + 0.5) * CELL, GY0 + (row + 0.5) * CELL)


S_CELL = (1, 1)            # 상태 s: 에이전트 시작 칸
SPRIME_CELL = (2, 1)       # 상태 s': 행동(오른쪽)을 취한 뒤 도착 칸
GOAL_CELL = (2, 1)         # 보상 칸(+1)이 s'에 있음 — 도착 시 r=+1 획득


def draw_grid(ax):
    """격자세계 칸·목표칸 배경을 그린다(두 상태 공통)."""
    for c in range(COLS):
        for r in range(ROWS):
            x = GX0 + c * CELL
            y = GY0 + r * CELL
            ax.add_patch(Rectangle((x, y), CELL, CELL, facecolor=CANVAS,
                                    edgecolor=MUTED, linewidth=1.4, zorder=1))
    # 목표(보상) 칸을 옅은 블루로 강조
    gx = GX0 + GOAL_CELL[0] * CELL
    gy = GY0 + GOAL_CELL[1] * CELL
    ax.add_patch(Rectangle((gx, gy), CELL, CELL, facecolor=PRIMARY,
                            edgecolor=PRIMARY, linewidth=1.4, alpha=0.10, zorder=1))
    ax.text(gx + CELL * 0.5, gy + CELL * 0.15, "goal", ha="center", va="center",
            fontsize=11, color=MUTED, zorder=2)


def draw_agent(ax, cell, label):
    """에이전트(블루 원)와 상태 라벨."""
    cx, cy = center(*cell)
    ax.add_patch(Circle((cx, cy - CELL * 0.05), CELL * 0.24, facecolor=PRIMARY,
                        edgecolor="none", zorder=5))
    ax.text(cx, cy - CELL * 0.05, "A", ha="center", va="center",
            fontsize=15, color="#ffffff", fontweight="bold", zorder=6)
    ax.text(cx, cy + CELL * 0.34, label, ha="center", va="center",
            fontsize=17, color=INK, fontweight="bold", zorder=6)


def draw_action_options(ax, cell):
    """상태 s에서 가능한 4방향 행동을 옅은 화살표로(선택 전)."""
    cx, cy = center(*cell)
    off = CELL * 0.30
    reach = CELL * 0.44
    dirs = {
        "up": (0, 1), "down": (0, -1), "left": (-1, 0), "right": (1, 0),
    }
    for name, (dx, dy) in dirs.items():
        start = (cx + dx * off, cy + dy * off - CELL * 0.05)
        end = (cx + dx * (off + reach), cy + dy * (off + reach) - CELL * 0.05)
        ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>",
                                    mutation_scale=16, color=MUTED,
                                    lw=1.6, linestyle=(0, (4, 2)), alpha=0.9, zorder=4))
    ax.text(GX0 + COLS * CELL / 2, GY0 - 0.35, "actions: up / down / left / right",
            ha="center", va="center", fontsize=11.5, color=MUTED, zorder=4)


def draw_chosen_action(ax):
    """s -> s' 로 선택된 행동(오른쪽) + 보상 획득 표시(전이 후)."""
    sx, sy = center(*S_CELL)
    px, py = center(*SPRIME_CELL)
    # 시작 잔상(회색 링) — 원래 s 위치
    ax.add_patch(Circle((sx, sy - CELL * 0.05), CELL * 0.24, facecolor="none",
                        edgecolor=MUTED, linewidth=1.6, linestyle=(0, (2, 2)), zorder=3))
    ax.text(sx, sy - CELL * 0.05, "s", ha="center", va="center",
            fontsize=12, color=MUTED, zorder=3)
    # 선택된 행동 화살표(진한 블루)
    ax.add_patch(FancyArrowPatch((sx + CELL * 0.26, sy - CELL * 0.05),
                                (px - CELL * 0.30, py - CELL * 0.05),
                                arrowstyle="-|>", mutation_scale=22,
                                color=PRIMARY, lw=2.6, zorder=4))
    mid_x = (sx + px) / 2
    ax.text(mid_x, sy + CELL * 0.20, "a = right", ha="center", va="center",
            fontsize=13, color=PRIMARY, fontweight="bold", zorder=5)
    # 보상 배지 +1 (s' 칸 위)
    ax.text(px, py + CELL * 0.60, "r = +1", ha="center", va="center",
            fontsize=15, color=PRIMARY, fontweight="bold", zorder=6)


# --- 순환 루프 스트립 (오른쪽) ---------------------------------------------
LOOP_X = 8.0               # 루프 도식 좌측 시작 x
LOOP_LABELS = ["s", "a", "r", "s'"]
LOOP_SUB = ["state", "action", "reward", "next state"]


def draw_loop(ax, active_stage):
    """s -> a -> r -> s' 순환 루프. active_stage 인덱스 노드를 강조."""
    n = len(LOOP_LABELS)
    box_w, box_h = 1.05, 0.95
    gap = 1.5
    ys = 4.35
    xs = [LOOP_X + i * gap for i in range(n)]
    for i, (lab, sub) in enumerate(zip(LOOP_LABELS, LOOP_SUB)):
        active = (i <= active_stage)
        edge = PRIMARY if active else MUTED
        txt = PRIMARY if active else MUTED
        lw = 2.4 if i == active_stage else 1.6
        box = FancyBboxPatch((xs[i] - box_w / 2, ys - box_h / 2), box_w, box_h,
                            boxstyle="round,pad=0.02,rounding_size=0.14",
                            facecolor=CANVAS, edgecolor=edge, linewidth=lw, zorder=3)
        ax.add_patch(box)
        ax.text(xs[i], ys + 0.10, lab, ha="center", va="center", fontsize=18,
                color=txt, fontweight="bold", zorder=4)
        ax.text(xs[i], ys - 0.32, sub, ha="center", va="center", fontsize=8.5,
                color=MUTED, zorder=4)
        if i < n - 1:
            a_edge = PRIMARY if (i < active_stage) else MUTED
            ax.add_patch(FancyArrowPatch((xs[i] + box_w / 2, ys),
                                        (xs[i + 1] - box_w / 2, ys),
                                        arrowstyle="-|>", mutation_scale=15,
                                        color=a_edge, lw=1.8, zorder=3))
    # s' -> s 되돌아가는 곡선 화살표("repeat")
    loop_color = PRIMARY if active_stage >= n - 1 else MUTED
    ax.add_patch(FancyArrowPatch((xs[-1], ys - box_h / 2),
                                (xs[0], ys - box_h / 2),
                                connectionstyle="arc3,rad=-0.55",
                                arrowstyle="-|>", mutation_scale=15,
                                color=loop_color, lw=1.8, linestyle=(0, (5, 3)),
                                zorder=2))
    ax.text((xs[0] + xs[-1]) / 2, ys - 1.55, "repeat",
            ha="center", va="center", fontsize=11, color=loop_color, zorder=3)
    ax.text((xs[0] + xs[-1]) / 2, ys + 1.35,
            r"MDP tuple:  $(S,\ A,\ P,\ R,\ \gamma)$",
            ha="center", va="center", fontsize=13.5, color=INK, zorder=3)


def render(state: str, title: str, active_stage: int) -> None:
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)

    draw_grid(ax)
    if state == "before":
        draw_agent(ax, S_CELL, "s")
        draw_action_options(ax, S_CELL)
    else:  # after
        draw_chosen_action(ax)
        draw_agent(ax, SPRIME_CELL, "s'")

    draw_loop(ax, active_stage)

    # 상단 상태 제목
    ax.text(0.8, 6.55, title, ha="left", va="center", fontsize=17,
            color=INK, fontweight="bold")

    ax.set_xlim(0, 13.6)
    ax.set_ylim(0, 7.2)
    ax.set_aspect("equal")
    ax.axis("off")

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", bbox_inches="tight",
                facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    # before: 상태 s에서 행동 선택 직전 — 루프의 's' 노드만 활성
    render("before", "Before: at state s, choose an action", active_stage=0)
    # after: 행동을 취해 보상 받고 s'로 이동 — 루프 전체(s->a->r->s') 활성
    render("after", "After: took action a, got reward r, moved to s'", active_stage=3)

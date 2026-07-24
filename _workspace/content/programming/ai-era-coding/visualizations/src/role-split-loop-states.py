#!/usr/bin/env python3
"""1.1 역할 분담과 왕복 흐름 — AI가 맡기 좋은 일 / 사람이 쥘 판단 / 둘을 잇는 루프.

md 메모(1.1): 왼쪽 `규칙을 코드로 옮기기`·`반복 수정`·`테스트 초안`,
오른쪽 `목적`·`데이터 의미`·`권한`·`승인`, 가운데 요구사항 → AI 초안 → diff·출력
→ 사람 검토 → 수정 요청 왕복 흐름. 3D 불필요.
"""
from pathlib import Path

from textframe import (CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                       PRIMARY_FILL, canvas, note, save, title)
from matplotlib.patches import FancyArrowPatch, Rectangle

OUT = Path(__file__).resolve().parent.parent / "frames" / "role-split-loop-states"

AI_ITEMS = ["RULE -> CODE", "REPEATED EDITS", "TEST DRAFT"]
HUMAN_ITEMS = ["PURPOSE", "DATA MEANING", "PERMISSION", "APPROVAL"]
LOOP = ["REQUIREMENTS", "AI DRAFT", "DIFF / OUTPUT", "HUMAN REVIEW", "NEXT REQUEST"]


def box(ax, x, y, w, h, label, edge, face, tcolor, lw=2.4, size=13.0):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=lw, zorder=2, joinstyle="miter"))
    ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", fontsize=size,
            color=tcolor, fontfamily="DejaVu Sans", fontweight="bold", zorder=3)


def draw(state):
    fig, ax = canvas()

    on_ai = state in ("ai", "loop")
    on_hu = state in ("human", "loop")

    ai_edge = PRIMARY if on_ai else FAINT
    ai_face = PRIMARY_FILL if on_ai else CANVAS
    ai_text = PRIMARY if on_ai else FAINT
    hu_edge = ORANGE if on_hu else FAINT
    hu_face = ORANGE_FILL if on_hu else CANVAS
    hu_text = ORANGE if on_hu else FAINT

    titles = {
        "ai": "AI is good at rules that are already decided",
        "human": "You keep the judgments that live outside the code",
        "loop": "One loop:  you decide, it drafts, you approve",
    }
    title(ax, titles[state], y=93.0)

    note(ax, 24.0, 83.0, "GIVE TO AI", color=ai_text, size=15, ha="center")
    note(ax, 76.0, 83.0, "KEEP AS HUMAN", color=hu_text, size=15, ha="center")

    for i, label in enumerate(AI_ITEMS):
        box(ax, 6.0, 66.0 - i * 9.6, 36.0, 7.4, label, ai_edge, ai_face, ai_text)
    for i, label in enumerate(HUMAN_ITEMS):
        box(ax, 58.0, 66.0 - i * 9.6, 36.0, 7.4, label, hu_edge, hu_face, hu_text)

    if state == "loop":
        # 아래쪽 가로 왕복 사슬 — 5단계 + 되돌아가는 화살표
        w, gap, h, y = 16.0, 3.0, 8.0, 19.0
        xs = [4.0 + i * (w + gap) for i in range(len(LOOP))]
        for x, label in zip(xs, LOOP):
            box(ax, x, y, w, h, label, INK, CANVAS, INK, lw=2.4, size=10.5)
        for i in range(len(LOOP) - 1):
            ax.add_patch(FancyArrowPatch(
                (xs[i] + w, y + h / 2), (xs[i + 1], y + h / 2),
                arrowstyle="-|>", mutation_scale=15, linewidth=2.2, color=INK, zorder=4))
        # 마지막 단계 → 첫 단계 (아래로 우회)
        y_back = 9.5
        ax.plot([xs[-1] + w / 2, xs[-1] + w / 2], [y, y_back], color=ORANGE,
                linewidth=2.4, zorder=4, solid_capstyle="butt")
        ax.plot([xs[-1] + w / 2, xs[0] + w / 2], [y_back, y_back], color=ORANGE,
                linewidth=2.4, zorder=4, solid_capstyle="butt")
        ax.add_patch(FancyArrowPatch(
            (xs[0] + w / 2, y_back), (xs[0] + w / 2, y),
            arrowstyle="-|>", mutation_scale=15, linewidth=2.4, color=ORANGE, zorder=4))
        note(ax, 50.0, 4.5, "not one shot  --  repeat until the checks pass",
             color=ORANGE, size=13.0, ha="center")
        note(ax, 50.0, 32.0, "speed from the left, direction from the right",
             color=MUTED, size=13.5, ha="center", weight="normal")
    else:
        hint = {
            "ai": "decided rules  ->  code and tests",
            "human": "goal, meaning, permission, approval",
        }[state]
        note(ax, 50.0, 22.0, hint, color=MUTED, size=14.5, ha="center", weight="normal")

    save(fig, OUT, state)


for s in ("ai", "human", "loop"):
    draw(s)

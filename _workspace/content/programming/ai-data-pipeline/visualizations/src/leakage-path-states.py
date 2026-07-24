#!/usr/bin/env python3
"""leakage-path-states — 미래 취소가 피처와 라벨에 동시에 흐르는 경로 2상태 (섹션 reviewing-ai-pipeline).

난점: AI 제안이 정상 실행되고 행 수도 맞아서 "무엇이 잘못됐는가"가 코드만 봐서는 안 잡힌다.
결함은 문법이 아니라 같은 두 줄이 두 방향으로 흐른다는 경로에 있다.
표현: 박스-화살표 데이터 흐름 대비(programming-data-track §6 — 파이프라인·흐름).

상태: contaminated(GROUP ALL — line_id 5,6이 피처와 라벨로 동시 복제) /
      separated(as_of로 갈라 교차 화살표 소멸).

주: 팔레트에 적색이 없으므로 오염 경로는 ORANGE(대비강조)로 렌더한다(tools/viz/DESIGN.md).

실행: tools/viz/.venv/bin/python leakage-path-states.py
"""
from pathlib import Path

from matplotlib.patches import FancyArrowPatch, Rectangle

from textframe import (FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                       PRIMARY_FILL, canvas, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "leakage-path-states"

ROW_Y, CW, CH = 72.0, 9.0, 9.0


def cellrow(ax, x0, labels, colors):
    xs = []
    for i, (lab, col) in enumerate(zip(labels, colors)):
        x = x0 + i * CW
        fill = "#ffffff"
        if col == PRIMARY:
            fill = PRIMARY_FILL
        elif col == ORANGE:
            fill = ORANGE_FILL
        ax.add_patch(Rectangle((x, ROW_Y), CW, CH, facecolor=fill,
                               edgecolor=col, linewidth=2.6, zorder=4,
                               joinstyle="miter"))
        ax.text(x + CW / 2, ROW_Y + CH / 2, lab, ha="center", va="center",
                fontsize=14, color=col, fontfamily=MONO, fontweight="bold",
                zorder=5)
        xs.append(x + CW / 2)
    return xs


def box(ax, x, y, w, h, top, bottom, edge, face, fs=14.5):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=2.8, zorder=4, joinstyle="miter"))
    ax.text(x + w / 2, y + h * 0.66, top, ha="center", va="center", fontsize=fs,
            color=edge, fontweight="bold", zorder=5)
    ax.text(x + w / 2, y + h * 0.28, bottom, ha="center", va="center",
            fontsize=fs - 1.5, color=edge, fontfamily=MONO, fontweight="bold",
            zorder=5)


def arrow(ax, p0, p1, color, lw=2.8, dashed=False, z=3):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=19,
                                 linewidth=lw, color=color, zorder=z,
                                 shrinkA=0, shrinkB=0,
                                 linestyle=(0, (5, 3)) if dashed else "solid"))


def draw(state):
    fig, ax = canvas()

    if state == "contaminated":
        title(ax, "One bucket: the same two lines feed both sides")
        xs = cellrow(ax, 27.0, ["1", "2", "3", "4", "5", "6"],
                     [INK, INK, INK, INK, ORANGE, ORANGE])
        ax.text(50.0, 84.0, "clean_events  (6 lines)", ha="center",
                va="center", fontsize=14, color=INK, fontfamily=MONO,
                fontweight="bold", zorder=5)
        box(ax, 34.0, 48.0, 32.0, 12.0, "GROUP ALL", "no time filter", INK,
            "#ffffff")
        arrow(ax, (50.0, ROW_Y - 0.5), (50.0, 60.5), INK)
        box(ax, 8.0, 22.0, 34.0, 13.0, "spend_all", "-45.3 for 16321", ORANGE,
            ORANGE_FILL)
        box(ax, 58.0, 22.0, 34.0, 13.0, "cancel_next_1h", "1 for 16321",
            ORANGE, ORANGE_FILL)
        arrow(ax, (44.0, 47.5), (28.0, 35.5), INK, lw=2.4)
        arrow(ax, (56.0, 47.5), (72.0, 35.5), INK, lw=2.4)
        # 5,6이 양쪽으로 복제되는 경로
        ax.plot([xs[4], xs[4]], [ROW_Y - 0.5, 42.0], color=ORANGE,
                linewidth=2.6, linestyle=(0, (5, 3)), zorder=6)
        ax.plot([xs[4], 25.0], [42.0, 42.0], color=ORANGE, linewidth=2.6,
                linestyle=(0, (5, 3)), zorder=6)
        arrow(ax, (25.0, 42.0), (25.0, 35.5), ORANGE, lw=2.6, z=6)
        arrow(ax, (xs[5], ROW_Y - 0.5), (84.0, 35.5), ORANGE, lw=2.6,
              dashed=True, z=6)
        note(ax, 50, 14.0,
             "line_id 5 and 6 happen at 10:33 - after as_of, in both columns",
             color=ORANGE, size=15.5, ha="center")
        note(ax, 50, 8.0,
             "the model would read a future cancellation to predict that cancellation",
             color=MUTED, size=13.5, ha="center", weight="normal")

    else:
        title(ax, "Split by as_of: each line flows to exactly one side")
        xs_l = cellrow(ax, 10.0, ["1", "2", "3", "4"],
                       [PRIMARY, PRIMARY, PRIMARY, PRIMARY])
        xs_r = cellrow(ax, 62.0, ["5", "6"], [ORANGE, ORANGE])
        ax.plot([53.5, 53.5], [21.0, 86.0], color=INK, linewidth=2.6,
                linestyle=(0, (5, 3)), zorder=5)
        ax.text(53.5, 17.0, "as_of = 10:00", ha="center", va="center",
                fontsize=14, color=INK, fontfamily=MONO, fontweight="bold",
                zorder=6)
        ax.text(28.0, 84.0, "before  (07:45)", ha="center", va="center",
                fontsize=13.5, color=PRIMARY, fontfamily=MONO,
                fontweight="bold", zorder=5)
        ax.text(71.0, 84.0, "after  (10:33)", ha="center", va="center",
                fontsize=13.5, color=ORANGE, fontfamily=MONO,
                fontweight="bold", zorder=5)
        box(ax, 8.0, 48.0, 38.0, 12.0, "history  ->  features", "4 lines",
            PRIMARY, PRIMARY_FILL, fs=14)
        box(ax, 58.0, 48.0, 34.0, 12.0, "label_events  ->  label", "2 lines",
            ORANGE, ORANGE_FILL, fs=14)
        arrow(ax, (27.0, ROW_Y - 0.5), (27.0, 60.5), PRIMARY)
        arrow(ax, (71.0, ROW_Y - 0.5), (71.0, 60.5), ORANGE)
        box(ax, 8.0, 26.0, 38.0, 13.0, "spend_3h", "0.0 for 16321", PRIMARY,
            PRIMARY_FILL)
        box(ax, 58.0, 26.0, 34.0, 13.0, "cancel_next_1h", "1 for 16321",
            ORANGE, ORANGE_FILL)
        arrow(ax, (27.0, 47.5), (27.0, 39.5), PRIMARY)
        arrow(ax, (75.0, 47.5), (75.0, 39.5), ORANGE)
        note(ax, 50, 12.0,
             "only one cell changed:  spend_all -45.3  ->  spend_3h 0.0",
             color=INK, size=15.5, ha="center")
        note(ax, 50, 6.0,
             "the label stays 1 - the future row was removed from the input, not from the truth",
             color=MUTED, size=13.5, ha="center", weight="normal")

    ax.add_patch(Rectangle((2.0, 2.0), 96.0, 90.0, facecolor="none",
                           edgecolor=FAINT, linewidth=2.0, zorder=0))
    save(fig, OUT, state)


for s in ("contaminated", "separated"):
    draw(s)

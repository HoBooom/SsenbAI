#!/usr/bin/env python3
"""1.6 막연한 한 줄이 다섯 조각으로 구체화되는 단계.

md 메모(1.6): 첫 상태에 `이 데이터 코드를 개선해줘` 한 줄, 다음 상태에서
`목표·현재 상태·규칙·제약·검증` 다섯 칸으로 분해, 마지막 상태에서 각 칸이 코드 diff의
해당 줄과 테스트 출력에 연결. 프롬프트가 길어지는 모습보다 추측할 빈칸이 줄어드는
모습을 강조한다.
"""
from pathlib import Path

from textframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL,
                       PRIMARY, PRIMARY_FILL, canvas, note, save, title)
from matplotlib.patches import FancyArrowPatch, Rectangle

OUT = Path(__file__).resolve().parent.parent / "frames" / "prompt-specify-states"

SLOTS = [
    ("GOAL", "monthly net sales, correctness first"),
    ("CURRENT STATE", "7 rows: dup 1, missing 1, bad date 1"),
    ("RULES", "paid +, refunded -, cancelled out"),
    ("LIMITS", "stdlib only, never edit the input"),
    ("CHECK", "03=5000, 04=15000, total=20000"),
]

OPEN_QUESTIONS = [
    "what does 'improve' mean?",
    "which results must stay?",
    "dup / refund / cancel / missing?",
    "may I edit the input?",
    "which files may change?",
    "new libraries allowed?",
    "what counts as done?",
]

DIFF = [
    ('- month = row["ordered_at"][:7]', ORANGE),
    ('+ parsed = strptime(v, "%Y-%m-%d")', PRIMARY),
    ('+ if status == "cancelled": continue', PRIMARY),
    ('+ signed = -amount if refunded', PRIMARY),
]

OUTPUT = [
    "2026-03 5000",
    "2026-04 15000",
    "total: 20000",
    "6 acceptance checks passed",
]

SX, SW, SH = 4.0, 42.0, 9.4
SYS = [68.0, 57.0, 46.0, 35.0, 24.0]


def draw(state):
    fig, ax = canvas()

    titles = {
        "one-line": "One line, and seven decisions left to the model",
        "five-parts": "Same job, split into five things you already know",
        "wired": "Every part lands on a diff line or a printed check",
    }
    title(ax, titles[state], y=94.0)

    # 왼쪽 다섯 칸
    for i, (label, value) in enumerate(SLOTS):
        y = SYS[i]
        if state == "one-line":
            if i == 0:
                rect = Rectangle((SX, y), SW, SH, facecolor=ORANGE_FILL,
                                 edgecolor=ORANGE, linewidth=2.6, zorder=3,
                                 joinstyle="miter")
                ax.add_patch(rect)
                ax.text(SX + SW / 2, y + SH / 2, '"improve this data code"',
                        ha="center", va="center", fontsize=13.5, color=ORANGE,
                        fontfamily=MONO, fontweight="bold", zorder=4)
            else:
                rect = Rectangle((SX, y), SW, SH, facecolor=CANVAS, edgecolor=FAINT,
                                 linewidth=2.2, zorder=3, joinstyle="miter")
                rect.set_linestyle((0, (5, 3)))
                ax.add_patch(rect)
                ax.text(SX + SW / 2, y + SH / 2, "?", ha="center", va="center",
                        fontsize=13.0, color=FAINT, fontfamily=MONO,
                        fontweight="bold", zorder=4)
            continue

        ax.add_patch(Rectangle((SX, y), SW, SH, facecolor=PRIMARY_FILL,
                               edgecolor=PRIMARY, linewidth=2.6, zorder=3,
                               joinstyle="miter"))
        ax.text(SX + 2.0, y + SH - 3.0, label, ha="left", va="center", fontsize=11.5,
                color=PRIMARY, fontfamily="DejaVu Sans", fontweight="bold", zorder=4)
        ax.text(SX + 2.0, y + 3.0, value, ha="left", va="center", fontsize=10.5,
                color=INK, fontfamily=MONO, fontweight="normal", zorder=4)

    if state == "one-line":
        note(ax, 52.0, 78.0, "SO THE MODEL DECIDES", color=ORANGE, size=13.5)
        for i, q in enumerate(OPEN_QUESTIONS):
            ax.text(52.0, 70.5 - i * 6.2, "?  " + q, ha="left", va="center",
                    fontsize=12.0, color=MUTED, fontfamily=MONO,
                    fontweight="normal", zorder=3)
        note(ax, 50.0, 12.0, "GUESSES LEFT:  7", color=ORANGE, size=16.0,
             ha="center")

    elif state == "five-parts":
        note(ax, 52.0, 78.0, "WHAT CHANGED", color=PRIMARY, size=13.5)
        for i, line in enumerate([
            "not a longer prompt --",
            "the same facts you already",
            "checked, written down once.",
            "",
            "nothing here tells the model",
            "how to write the loop.",
            "it fixes what the result means",
            "and how you will accept it.",
        ]):
            ax.text(52.0, 70.5 - i * 6.2, line, ha="left", va="center", fontsize=12.0,
                    color=MUTED, fontfamily=MONO, fontweight="normal", zorder=3)
        note(ax, 50.0, 12.0, "GUESSES LEFT:  0", color=PRIMARY, size=16.0,
             ha="center")

    else:
        # 오른쪽 — diff 와 실행 출력
        ax.add_patch(Rectangle((52.0, 44.0), 45.0, 34.0, facecolor=CANVAS,
                               edgecolor=FAINT, linewidth=2.0, zorder=1,
                               joinstyle="miter"))
        note(ax, 54.0, 74.5, "DIFF", color=INK, size=12.5)
        for i, (line, color) in enumerate(DIFF):
            ax.text(54.0, 67.5 - i * 6.0, line, ha="left", va="center", fontsize=10.5,
                    color=color, fontfamily=MONO, fontweight="bold", zorder=3)

        ax.add_patch(Rectangle((52.0, 12.0), 45.0, 28.0, facecolor=CANVAS,
                               edgecolor=FAINT, linewidth=2.0, zorder=1,
                               joinstyle="miter"))
        note(ax, 54.0, 36.5, "OUTPUT", color=INK, size=12.5)
        for i, line in enumerate(OUTPUT):
            ax.text(54.0, 29.5 - i * 4.8, line, ha="left", va="center", fontsize=10.5,
                    color=INK, fontfamily=MONO, fontweight="normal", zorder=3)

        # 규칙 -> diff, 검증 -> 출력
        ax.add_patch(FancyArrowPatch((SX + SW, SYS[2] + SH / 2), (52.0, 61.0),
                                     arrowstyle="-|>", mutation_scale=15,
                                     linewidth=2.4, color=PRIMARY, zorder=4))
        ax.add_patch(FancyArrowPatch((SX + SW, SYS[4] + SH / 2), (52.0, 27.0),
                                     arrowstyle="-|>", mutation_scale=15,
                                     linewidth=2.4, color=PRIMARY, zorder=4))
        note(ax, 50.0, 7.0, "the request ends in a comparison, not in new code",
             color=MUTED, size=13.0, ha="center", weight="normal")

    save(fig, OUT, state)


for s in ("one-line", "five-parts", "wired"):
    draw(s)

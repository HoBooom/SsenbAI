#!/usr/bin/env python3
"""venv-isolation-states — 환경이 섞일 때와 나눌 때 3상태 (섹션 venv-and-packages).

난점: "패키지는 컴퓨터에 깔린다"는 심상 때문에 프로젝트마다 다른 버전이 필요하다는
사실과, 그래서 환경 오류가 생긴다는 인과가 연결되지 않는다.
표현: 박스-화살표 다이어그램(트랙 표준 §6 "환경 구조").

상태: shared(하나의 환경을 공유 — 충돌) / isolated(프로젝트별 venv) / pinned(고정 후 재현).

실행: tools/viz/.venv/bin/python venv-isolation-states.py
"""
from pathlib import Path

from diagram import (CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                     PRIMARY_FILL, arrow, box, canvas, cross, frame_border,
                     note, panel, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "venv-isolation-states"


def draw(state):
    fig, ax = canvas()
    frame_border(ax)

    if state == "shared":
        title(ax, "One shared environment: the last install wins")
        box(ax, 8, 62, 30, 13, "project A", "needs pandas 1.5", edge=MUTED)
        box(ax, 62, 62, 30, 13, "project B", "needs pandas 2.2", edge=MUTED)
        panel(ax, 30, 26, 40, 20, "system python",
              ["site-packages/", "  pandas 2.2  <- installed last"],
              edge=ORANGE, face=ORANGE_FILL, header_color=ORANGE)
        arrow(ax, 23, 61, 38, 47, color=MUTED)
        arrow(ax, 77, 61, 62, 47, color=MUTED)
        cross(ax, 30.5, 54)
        note(ax, 50, 19, "project A now runs on a version it was never tested with",
             color=ORANGE, size=15, ha="center")
        note(ax, 50, 13, "ModuleNotFoundError  /  AttributeError  /  silent behaviour change",
             color=MUTED, size=14, ha="center", weight="normal")

    elif state == "isolated":
        title(ax, "One environment per project")
        panel(ax, 8, 48, 36, 27, "project A",
              [".venv/", "  pandas 1.5", "  scikit-learn 1.4"], edge=PRIMARY)
        panel(ax, 56, 48, 36, 27, "project B",
              [".venv/", "  pandas 2.2", "  scikit-learn 1.6"], edge=PRIMARY)
        box(ax, 30, 24, 40, 13, "system python", "shared interpreter only",
            edge=FAINT, text_color=MUTED)
        arrow(ax, 26, 47, 40, 38, color=FAINT)
        arrow(ax, 74, 47, 60, 38, color=FAINT)
        note(ax, 50, 15, "the two versions never meet: no conflict to resolve",
             color=INK, size=15, ha="center")

    else:
        title(ax, "Pin it, then rebuild it anywhere")
        panel(ax, 5, 48, 32, 27, "project A",
              [".venv/", "  pandas 1.5", "  scikit-learn 1.4"], edge=PRIMARY)
        box(ax, 40, 54, 20, 15, "requirements", "exact versions",
            face=PRIMARY_FILL, edge=PRIMARY)
        panel(ax, 63, 48, 32, 27, "other machine",
              [".venv/", "  pandas 1.5", "  scikit-learn 1.4"], edge=PRIMARY)
        arrow(ax, 37.5, 61.5, 39.5, 61.5, color=PRIMARY)
        arrow(ax, 60.5, 61.5, 62.5, 61.5, color=PRIMARY)
        note(ax, 38.5, 45, "freeze", color=MUTED, size=13.5, ha="center", weight="normal")
        note(ax, 61.5, 45, "install", color=MUTED, size=13.5, ha="center", weight="normal")
        note(ax, 50, 38, "same versions = same behaviour = a reproducible experiment",
             color=INK, size=15, ha="center")
        note(ax, 50, 30, "without the pinned file, 'it worked yesterday' has no evidence",
             color=MUTED, size=14, ha="center", weight="normal")

    save(fig, OUT, state)


for s in ("shared", "isolated", "pinned"):
    draw(s)

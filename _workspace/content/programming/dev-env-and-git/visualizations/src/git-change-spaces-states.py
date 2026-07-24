#!/usr/bin/env python3
"""git-change-spaces-states — 마지막 커밋·작업 트리·스테이징·새 커밋의 흐름도
(섹션 git-basics, 3.3 시각자료 메모).

난점: git 명령을 절차로 외우면 "지금 변경이 어디에 있는지"를 놓친다. 네 공간을 자리로
고정해 두고, AI 수정이 작업 트리에만 도착한다는 것과 되돌리기가 어느 방향인지를 보여야 한다.
표현: 박스-화살표 다이어그램(트랙 표준 §6 "git 커밋 그래프는 vizstyle 렌더").

상태: spaces(네 공간) / ai-edits(작업 트리에만 도착) / review(검토 통과분만 커밋, 나머지는 복귀).

실행: tools/viz/.venv/bin/python git-change-spaces-states.py
"""
from pathlib import Path

from diagram import (FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                     PRIMARY_FILL, arrow, box, canvas, cross, frame_border,
                     note, panel, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "git-change-spaces-states"

BOX_W, BOX_H, BOX_Y = 21.0, 20.0, 46.0
XS = [4.0, 28.0, 52.0, 76.0]
LABELS = [
    ("last commit", "git show HEAD"),
    ("working tree", "git status"),
    ("staging area", "git diff --staged"),
    ("new commit", "git log --oneline"),
]


def draw(state):
    fig, ax = canvas()
    frame_border(ax)

    if state == "spaces":
        title(ax, "Four places a change can be")
        active = []
    elif state == "ai-edits":
        title(ax, "An agent edits only the working tree")
        active = [1]
    else:
        title(ax, "Reviewed changes move right, the rest move back")
        active = [2, 3]

    for i, (x, (label, cmd)) in enumerate(zip(XS, LABELS)):
        hot = i in active
        edge = ORANGE if (state == "ai-edits" and i == 1) else (PRIMARY if hot else INK)
        face = ORANGE_FILL if (state == "ai-edits" and i == 1) else (
            PRIMARY_FILL if hot else "#ffffff")
        box(ax, x, BOX_Y, BOX_W, BOX_H, label, cmd, edge=edge, face=face, size=15)

    for i in range(3):
        x0 = XS[i] + BOX_W + 0.6
        x1 = XS[i + 1] - 0.6
        lit = state == "review" and i >= 1
        arrow(ax, x0, BOX_Y + BOX_H / 2, x1, BOX_Y + BOX_H / 2,
              color=PRIMARY if lit else FAINT, lw=2.6 if lit else 2.0)

    if state == "spaces":
        note(ax, 50, 36, "a change lives in exactly one of these at a time",
             color=INK, size=16, ha="center")
        note(ax, 50, 29, "git add moves it right, it does not upload anything",
             color=MUTED, size=14.5, ha="center", weight="normal")
        note(ax, 50, 20, "git commit is still local: git push is a separate step",
             color=MUTED, size=14.5, ha="center", weight="normal")

    elif state == "ai-edits":
        panel(ax, 22, 16, 33, 22, "edited files", ["src/clean.py", "src/train.py",
                                                   "debug_scores.csv"],
              edge=ORANGE, size=13)
        arrow(ax, 38.5, 38.5, 38.5, 45, color=ORANGE)
        note(ax, 60, 32, "the last commit is untouched", color=INK, size=15)
        note(ax, 60, 26, "the gap between the two is git diff", color=PRIMARY, size=15)
        note(ax, 60, 20, "nothing is decided until you read it", color=MUTED, size=14.5,
             weight="normal")

    else:
        arrow(ax, 30.0, 44.5, 14.0, 44.5, color=ORANGE)
        note(ax, 6, 39, "git restore  -  discard, back to the snapshot",
             color=ORANGE, size=14)
        note(ax, 52, 39, "git add -> git commit  -  keep it as a new snapshot",
             color=PRIMARY, size=14)
        note(ax, 50, 25, "the decision is per file, not per request",
             color=INK, size=16, ha="center")
        note(ax, 50, 18, "so a failed attempt costs one command, not a day",
             color=MUTED, size=14.5, ha="center", weight="normal")

    save(fig, OUT, state)


for s in ("spaces", "ai-edits", "review"):
    draw(s)

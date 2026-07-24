#!/usr/bin/env python3
"""git-safety-net-states — 커밋은 스냅샷, 되돌리기는 그 스냅샷으로 돌아가는 일 3상태
(섹션 git-basics).

난점: "커밋"이 변경 사항의 목록이 아니라 그 시점의 프로젝트 전체 상태라는 점,
그리고 되돌리기가 마법이 아니라 "저장된 스냅샷으로 파일을 덮어쓰는 것"이라는 점이
글로는 잡히지 않는다.
표현: 커밋 그래프 박스-화살표(트랙 표준 §6 — 실제 셸 출력 캡처가 아니라 vizstyle 렌더).

상태: commits(스냅샷 사슬) / dirty(AI가 고친 작업본과 마지막 커밋의 차이) /
      choose(버리기 vs 새 커밋으로 남기기).

실행: tools/viz/.venv/bin/python git-safety-net-states.py
"""
from pathlib import Path

from diagram import (FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                     PRIMARY_FILL, arrow, box, canvas, frame_border, note,
                     save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "git-safety-net-states"

CY, CW, CH = 58.0, 17.0, 12.0
CX = [10.0, 33.0, 56.0]
COMMITS = [("abc1234", "load data"), ("def5678", "clean scores"), ("9a1b2c3", "add report")]


def commit_chain(ax, edge=PRIMARY, face="#ffffff", head=True):
    for (x, (sha, msg)) in zip(CX, COMMITS):
        box(ax, x, CY, CW, CH, sha, msg, edge=edge, face=face, mono=True, size=15)
    for i in range(len(CX) - 1):
        arrow(ax, CX[i] + CW, CY + CH / 2, CX[i + 1] - 0.5, CY + CH / 2, color=edge)
    if head:
        note(ax, CX[-1] + CW / 2, CY - 5.0, "HEAD", color=PRIMARY, size=14, ha="center")


def draw(state):
    fig, ax = canvas()
    frame_border(ax)

    if state == "commits":
        title(ax, "A commit is a full snapshot, not a list of edits")
        commit_chain(ax)
        note(ax, 10, 42, "each box = every file as it was at that moment",
             color=INK, size=15)
        note(ax, 10, 35, "the arrows record the order, so any box can be reopened later",
             color=MUTED, size=14, weight="normal")
        note(ax, 10, 22, "nothing is saved to git until you commit:", color=INK, size=15)
        note(ax, 10, 16, "an uncommitted folder has no earlier version to return to",
             color=ORANGE, size=15)

    elif state == "dirty":
        title(ax, "The AI edits the working copy, not the history")
        commit_chain(ax, edge=FAINT, head=False)
        note(ax, CX[-1] + CW / 2, CY - 5.0, "last commit", color=MUTED, size=14, ha="center")
        box(ax, 78, CY, 17, CH, "working", "edited files", edge=ORANGE,
            face=ORANGE_FILL, size=15)
        arrow(ax, CX[-1] + CW, CY + CH / 2, 77.5, CY + CH / 2, color=ORANGE)
        note(ax, 86.5, CY + CH + 4.0, "not saved yet", color=ORANGE, size=13.5, ha="center")
        note(ax, 10, 42, "the difference between the last box and the working copy",
             color=INK, size=15)
        note(ax, 10, 35, "is exactly what a diff shows: removed lines and added lines",
             color=MUTED, size=14, weight="normal")
        note(ax, 10, 22, "review that difference before it becomes history",
             color=INK, size=15)

    else:
        title(ax, "Two safe exits, both cheap")
        commit_chain(ax, edge=FAINT, head=False)
        box(ax, 78, CY, 17, CH, "working", "edited files", edge=MUTED, face="#ffffff",
            size=15)
        arrow(ax, 82, CY - 1.0, 66, 42.0, color=ORANGE)
        arrow(ax, 90, CY - 1.0, 90, 42.0, color=PRIMARY)
        box(ax, 46, 28, 26, 13, "discard", "back to 9a1b2c3", edge=ORANGE,
            face=ORANGE_FILL, size=15)
        box(ax, 77, 28, 20, 13, "commit", "new snapshot", edge=PRIMARY,
            face=PRIMARY_FILL, size=15)
        note(ax, 10, 48, "committing first is what makes both exits possible",
             color=MUTED, size=14, weight="normal")
        note(ax, 10, 20, "keep it: it becomes one more box you can return to",
             color=INK, size=15)
        note(ax, 10, 14, "drop it: the folder matches the last snapshot again",
             color=INK, size=15)

    save(fig, OUT, state)


for s in ("commits", "dirty", "choose"):
    draw(s)

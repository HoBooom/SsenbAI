#!/usr/bin/env python3
"""secret-flow-states — 키가 저장소로 흘러가는 구조와 막는 구조 2상태
(섹션 env-and-secrets).

난점: "키를 코드에 쓰지 마라"는 규칙은 외웠는데, 왜 위험한지가 구조로 보이지 않는다.
키가 코드 파일 안에 있으면 커밋·푸시·복제라는 정상 동작만으로 퍼진다는 점이 핵심이다.
표현: 박스-화살표 다이어그램(트랙 표준 §6 "분리 설계").

상태: hardcoded(코드 안에 키 — 커밋을 타고 퍼짐) / injected(환경변수로 주입 — 저장소엔 예시만).

실행: tools/viz/.venv/bin/python secret-flow-states.py
"""
from pathlib import Path

from diagram import (FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                     PRIMARY_FILL, arrow, box, canvas, cross, frame_border,
                     note, panel, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "secret-flow-states"


def draw(state):
    fig, ax = canvas()
    frame_border(ax)

    if state == "hardcoded":
        title(ax, "A key inside the code travels with the code")
        panel(ax, 6, 50, 34, 25, "train.py",
              ["API_KEY = 'sk-live-3f9a...'", "client = Client(API_KEY)"],
              edge=ORANGE, face=ORANGE_FILL, header_color=ORANGE, size=13)
        box(ax, 46, 54, 20, 16, "commit", "snapshot of the file", edge=ORANGE)
        box(ax, 72, 54, 23, 16, "shared repo", "and every clone of it",
            edge=ORANGE, face=ORANGE_FILL)
        arrow(ax, 40.5, 62, 45.5, 62, color=ORANGE)
        arrow(ax, 66.5, 62, 71.5, 62, color=ORANGE)
        note(ax, 8, 40, "nothing here is a mistake: commit and push did their job",
             color=INK, size=15)
        note(ax, 8, 33, "deleting the line later does not help, because history keeps it",
             color=ORANGE, size=15)
        note(ax, 8, 20, "a leaked key is not undone by an edit: it is undone by revoking it",
             color=INK, size=15)
        note(ax, 8, 14, "and issuing a new one", color=MUTED, size=14, weight="normal")

    else:
        title(ax, "Keep the key beside the code, never inside it")
        panel(ax, 6, 50, 34, 25, "train.py",
              ["key = os.environ['API_KEY']", "client = Client(key)"],
              edge=PRIMARY, size=13)
        box(ax, 6, 28, 34, 14, ".env  (ignored by git)", "the real value lives here",
            edge=PRIMARY, face=PRIMARY_FILL, mono=False, size=14)
        arrow(ax, 23, 43, 23, 49, color=PRIMARY)
        box(ax, 50, 54, 20, 16, "commit", "code only", edge=PRIMARY)
        panel(ax, 76, 50, 20, 25, "shared repo",
              [".env.example", "API_KEY=", "(no value)"], edge=PRIMARY, size=13)
        arrow(ax, 40.5, 62, 49.5, 62, color=PRIMARY)
        arrow(ax, 70.5, 62, 75.5, 62, color=PRIMARY)
        cross(ax, 45, 35, size=2.2)
        note(ax, 49, 35, "the value never enters a commit", color=ORANGE, size=14)
        note(ax, 8, 20, "same code runs on a laptop, in CI, and in production",
             color=INK, size=15)
        note(ax, 8, 14, "only the environment around it changes", color=MUTED, size=14,
             weight="normal")

    save(fig, OUT, state)


for s in ("hardcoded", "injected"):
    draw(s)

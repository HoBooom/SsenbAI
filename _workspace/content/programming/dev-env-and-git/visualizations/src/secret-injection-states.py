#!/usr/bin/env python3
"""secret-injection-states — 비밀값이 퍼지는 경로와 주입으로 끊는 경로 비교
(섹션 env-and-secrets, 3.5 시각자료 메모).

난점: "키를 코드에 쓰지 마라"는 규칙만 외우면, 왜 정상 동작만으로 값이 퍼지는지 안 보인다.
커밋·원격 저장소·로그라는 세 복제 경로와, 이름만 남기고 값을 실행 시점에 넣는 설계를
나란히 놓아야 한다.
표현: 박스-화살표 다이어그램(트랙 표준 §6 "환경 구조").

상태: leak(코드 안의 실제 키) / inject(코드엔 이름만, 값은 .env·비밀 저장소에서).

실행: tools/viz/.venv/bin/python secret-injection-states.py
"""
from pathlib import Path

from diagram import (FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                     PRIMARY_FILL, arrow, box, canvas, cross, frame_border,
                     note, panel, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "secret-injection-states"


def draw(state):
    fig, ax = canvas()
    frame_border(ax)

    if state == "leak":
        title(ax, "A real key in the code rides along every normal step")
        panel(ax, 5, 52, 32, 23, "app.py",
              ['MODEL_API_KEY = "sk-live-...."', "client = Client(MODEL_API_KEY)"],
              edge=ORANGE, face=ORANGE_FILL, header_color=ORANGE, size=12.5)
        box(ax, 43, 56, 17, 15, "commit", "the file, as is", edge=ORANGE)
        box(ax, 66, 56, 29, 15, "shared repo", "and every clone", edge=ORANGE,
            face=ORANGE_FILL)
        arrow(ax, 37.5, 63.5, 42.5, 63.5, color=ORANGE)
        arrow(ax, 60.5, 63.5, 65.5, 63.5, color=ORANGE)

        box(ax, 43, 30, 52, 14, "logs, notebook output, screenshots",
            "print(headers) copies it once more", edge=ORANGE, face=ORANGE_FILL,
            mono=False, size=14)
        arrow(ax, 21, 51.5, 21, 45, color=ORANGE)
        arrow(ax, 21.5, 37, 42.5, 37, color=ORANGE)

        note(ax, 5, 22, "no step here was a mistake: commit, push and print all worked",
             color=INK, size=15)
        note(ax, 5, 15, "deleting the line later does not remove it from history or clones",
             color=ORANGE, size=15)
        note(ax, 5, 10, "the fix is to revoke the key and issue a new one",
             color=MUTED, size=14, weight="normal")

    else:
        title(ax, "Keep the name in the code, keep the value beside it")
        panel(ax, 5, 52, 32, 23, "app.py",
              ['key = os.environ[', '    "MODEL_API_KEY"]'],
              edge=PRIMARY, size=12.5)
        box(ax, 43, 56, 17, 15, "commit", "names only", edge=PRIMARY)
        panel(ax, 66, 52, 29, 23, "shared repo",
              [".env.example", "MODEL_API_KEY=", "(no value)"], edge=PRIMARY, size=12.5)
        arrow(ax, 37.5, 63.5, 42.5, 63.5, color=PRIMARY)
        arrow(ax, 60.5, 63.5, 65.5, 63.5, color=PRIMARY)

        box(ax, 5, 30, 32, 14, ".env  (local only)", "the real value stays here",
            edge=PRIMARY, face=PRIMARY_FILL, mono=False, size=14)
        box(ax, 63, 30, 32, 14, "deployment secret store", "injected at run time",
            edge=PRIMARY, face=PRIMARY_FILL, mono=False, size=14)
        arrow(ax, 21, 44.5, 21, 51.5, color=PRIMARY)
        arrow(ax, 82, 44.5, 82, 50.5, color=PRIMARY)
        note(ax, 84.5, 47.5, "same name", color=MUTED, size=13,
             weight="normal")

        arrow(ax, 33, 45.5, 44, 54.5, color=FAINT, lw=2.0)
        cross(ax, 38.5, 50, size=2.2)
        note(ax, 42, 47.5, ".gitignore cuts this path", color=ORANGE, size=13.5)

        note(ax, 5, 22, "the value never enters a commit, a clone, or a log line",
             color=INK, size=15)
        note(ax, 5, 15, "the same code runs on a laptop, in CI and in production",
             color=PRIMARY, size=15)
        note(ax, 5, 10, "only the environment around it changes",
             color=MUTED, size=14, weight="normal")

    save(fig, OUT, state)


for s in ("leak", "inject"):
    draw(s)

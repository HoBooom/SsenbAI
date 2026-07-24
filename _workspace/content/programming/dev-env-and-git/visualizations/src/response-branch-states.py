#!/usr/bin/env python3
"""response-branch-states — 저장된 응답을 상태·헤더·본문 세 층으로 읽고 상태 코드로 분기
(섹션 http-and-api-response, 3.6 시각자료 메모).

난점: 응답을 "본문 한 덩어리"로만 보면 상태 코드가 정한 다음 행동이 사라지고, 실패
응답에서 성공 키를 바로 읽어 원래 오류를 KeyError로 가린다. 응답 상자를 상태·헤더·
본문 세 층으로 나누고, 200/401/429/500이 서로 다른 상자로 끝난다는 것을 보여야 한다.
표현: 박스-화살표 층·분기도(트랙 표준 §6 "파이프라인·흐름").

상태: layers(상태 코드·헤더·본문 세 층) / branches(200/401/429/500 네 갈래).
v4 md 3.6에 맞춰 재렌더 — 중간 층은 headers, 분기에 500 추가.

실행: tools/viz/.venv/bin/python response-branch-states.py
"""
from pathlib import Path

from diagram import (FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                     PRIMARY_FILL, arrow, box, canvas, frame_border, note,
                     panel, rows_in_box, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "response-branch-states"

BRANCHES = [
    ("200", "validate\ndata.label / score", PRIMARY, PRIMARY_FILL),
    ("401", "check the key\nnot a retry", INK, "#ffffff"),
    ("429", "read Retry-After\nthen slow down", ORANGE, ORANGE_FILL),
    ("500", "log it\nretry by policy", INK, "#ffffff"),
]


def draw(state):
    fig, ax = canvas()
    frame_border(ax)

    if state == "layers":
        title(ax, "One response, three parts to read")
        panel(ax, 16, 57, 54, 17, "status code",
              ["200        -> read the body", "401 / 429 / 500  -> handle error"],
              edge=PRIMARY, face=PRIMARY_FILL, size=12.5)
        panel(ax, 16, 36, 54, 17, "headers",
              ["X-Request-Id   trace id", "Retry-After    only on 429"],
              edge=INK, size=12.5)
        panel(ax, 16, 12, 54, 22, "body",
              ['success: {"data": {...}}', 'failure: {"error": {...}}',
               "check label / score types"],
              edge=INK, size=12.5, dy=3.9)
        arrow(ax, 43, 56.5, 43, 53.5, color=FAINT, lw=2.0)
        arrow(ax, 43, 35.5, 43, 34.5, color=FAINT, lw=2.0)
        note(ax, 5, 68, "read", color=MUTED, size=14, weight="normal")
        note(ax, 5, 63, "top", color=MUTED, size=14, weight="normal")
        note(ax, 5, 58, "down", color=MUTED, size=14, weight="normal")
        note(ax, 74, 64, "the status", color=INK, size=14)
        note(ax, 74, 58, "decides whether", color=INK, size=14)
        note(ax, 74, 52, "the body is", color=INK, size=14)
        note(ax, 74, 46, "worth reading", color=INK, size=14)
        note(ax, 74, 38, "a 200 alone", color=ORANGE, size=13.5)
        note(ax, 74, 33, "is not a result", color=ORANGE, size=13.5)

    else:
        title(ax, "The status code picks the next step")
        box(ax, 39, 66, 22, 11, "status code", None, edge=INK, size=16)
        xs = [4.0, 27.0, 50.0, 73.0]
        bw = 19.0
        for (code, action, color, face), x in zip(BRANCHES, xs):
            box(ax, x, 40, bw, 11, code, None, edge=color, face=face, mono=True, size=17)
            arrow(ax, 50, 65.5, x + bw / 2, 52, color=color, lw=2.2)
            box(ax, x, 18, bw, 16, None, None, edge=color)
            for k, line in enumerate(action.split("\n")):
                ax.text(x + bw / 2, 28.5 - k * 5.0, line, ha="center", va="center",
                        fontsize=11.5, color=INK, zorder=4)
            arrow(ax, x + bw / 2, 39.5, x + bw / 2, 35, color=color)
        note(ax, 50, 11, "four codes, four next steps  -  200 is not automatically OK",
             color=INK, size=15, ha="center")

    save(fig, OUT, state)


for s in ("layers", "branches"):
    draw(s)

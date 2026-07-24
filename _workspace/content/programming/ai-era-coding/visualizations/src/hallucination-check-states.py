#!/usr/bin/env python3
"""hallucination-check-states — 자신 있는 오답에서 의심할 자리 3상태
(섹션 confident-wrong-answers).

난점: AI 답변 코드는 매끄러워 보여 어디를 봐야 할지 감이 안 온다. 특히 "실행하면 잡히는 실수"와
      "실행돼 버려서 사람만 잡을 수 있는 실수"의 차이가 글로는 잘 안 잡힌다.
표현: 고정폭 코드 프레임 + 의심 지점을 상태로 분해(programming-data-track §6 텍스트 프레임 계보).

상태: answer(답변 전문 — 아무 경고 없음) / api(없는 메서드 — 실행이 잡아 줌)
      / data(내 데이터 가정 — 에러 없이 통과).

실행: tools/viz/.venv/bin/python hallucination-check-states.py
"""
from pathlib import Path

from matplotlib.patches import Rectangle

from textframe import (FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                       PRIMARY_FILL, band, canvas, lines, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "hallucination-check-states"

CODE = [
    "import pandas as pd",
    "",
    "df = pd.read_csv(\"sales.csv\")",
    "df[\"ratio\"] = df[\"profit\"] / df[\"revenue\"]",
    "scores = df[\"ratio\"].tolist()",
    "print(f\"mean = {scores.average():.2f}\")",
]

X, Y_TOP, DY = 8.0, 66.0, 7.2
BAND_X, BAND_W = 5.5, 78.0


def draw(state):
    fig, ax = canvas()

    if state == "answer":
        title(ax, "A confident answer  —  nothing here is verified yet")
    elif state == "api":
        title(ax, "Suspect 1:  does this name exist?")
    else:
        title(ax, "Suspect 2:  does my data allow this?")

    note(ax, X, 76.0, "AI ANSWER  (illustrative)", color=MUTED, size=15,
         weight="normal")

    if state == "api":
        y = Y_TOP - 5 * DY
        band(ax, BAND_X, y - 3.2, BAND_W, 6.4, ORANGE_FILL, ORANGE)
    elif state == "data":
        y = Y_TOP - 3 * DY
        band(ax, BAND_X, y - 3.2, BAND_W, 6.4, PRIMARY_FILL, PRIMARY)

    rows = []
    for i, text in enumerate(CODE):
        if state == "api":
            color = ORANGE if i == 5 else (MUTED if i != 5 else INK)
        elif state == "data":
            color = PRIMARY if i == 3 else MUTED
        else:
            color = INK
        rows.append((text, color, "bold"))
    lines(ax, rows, x=X, y_top=Y_TOP, dy=DY, size=14.5)

    if state == "answer":
        note(ax, 50.0, 16.0, "smooth, no warning, no hedging",
             color=MUTED, size=16, ha="center", weight="normal")
        note(ax, 50.0, 10.0, "two different kinds of mistakes are hiding here",
             color=INK, size=16, ha="center")
    elif state == "api":
        note(ax, X, 18.0, "list has no method .average()", color=ORANGE, size=16)
        note(ax, X, 11.5, "caught by Python:  AttributeError on first run",
             color=MUTED, size=15, weight="normal")
    else:
        note(ax, X, 18.0, "assumes columns profit / revenue exist",
             color=PRIMARY, size=16)
        note(ax, X, 11.5, "revenue == 0  ->  inf, no error, wrong mean",
             color=MUTED, size=15, weight="normal")

    ax.add_patch(Rectangle((2.0, 5.0), 96.0, 79.0, facecolor="none",
                           edgecolor=FAINT, linewidth=2.0, zorder=0))
    save(fig, OUT, state)


for s in ("answer", "api", "data"):
    draw(s)

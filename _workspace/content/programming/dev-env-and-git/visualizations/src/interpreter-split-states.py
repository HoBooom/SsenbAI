#!/usr/bin/env python3
"""interpreter-split-states — 한 파일이 두 인터프리터로 갈라지는 실행 환경 연결도
(섹션 venv-and-packages, 3.1 시각자료 메모).

난점: 파일 내용이 같은데 결과가 다르다는 사실이 직관에 어긋난다. 실행 주체(인터프리터)와
그 인터프리터가 보는 패키지 폴더가 코드 바깥의 좌표라는 점을 구조로 보여야 한다.
표현: 박스-화살표 다이어그램(트랙 표준 §6 "환경 구조").

상태: file(같은 코드 한 벌) / split(두 인터프리터와 각자의 site-packages) / break(없는 패키지에서 멈춤).

실행: tools/viz/.venv/bin/python interpreter-split-states.py
"""
from pathlib import Path

from diagram import (FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                     PRIMARY_FILL, arrow, box, canvas, cross, frame_border,
                     note, panel, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "interpreter-split-states"

CODE = ["import pandas as pd", "from sklearn import metrics"]
LEFT_PKGS = ["pandas    2.2.2", "scikit-learn 1.5.1"]
RIGHT_PKGS = ["pandas    1.5.3", "scikit-learn  --"]


def draw(state):
    fig, ax = canvas()
    frame_border(ax)

    active = state != "file"
    hot = state == "break"

    if state == "file":
        title(ax, "One file, no result yet")
    elif state == "split":
        title(ax, "The same file, two interpreters")
    else:
        title(ax, "Only one of them can import scikit-learn")

    # 코드 파일 (가운데 위)
    panel(ax, 33, 58, 34, 20, "train.py", CODE,
          edge=PRIMARY if not hot else INK, size=13)

    if not active:
        note(ax, 50, 47, "identical bytes on both machines", color=MUTED, size=15,
             ha="center", weight="normal")
        note(ax, 50, 38, "so the difference cannot be inside this file",
             color=INK, size=16, ha="center")
        save(fig, OUT, state)
        return

    # 갈라지는 화살표
    arrow(ax, 43, 57, 25, 50, color=PRIMARY)
    arrow(ax, 57, 57, 75, 50, color=ORANGE if hot else INK)

    # 좌: 프로젝트 가상환경
    box(ax, 6, 40, 36, 9, "/project/.venv/bin/python", None,
        edge=PRIMARY, face=PRIMARY_FILL, mono=True, size=13)
    panel(ax, 6, 16, 36, 21, "its own site-packages", LEFT_PKGS,
          edge=PRIMARY, size=13)

    # 우: 시스템 파이썬
    right_edge = ORANGE if hot else INK
    box(ax, 58, 40, 36, 9, "/usr/bin/python3", None,
        edge=right_edge, face=ORANGE_FILL if hot else "#ffffff", mono=True, size=13)
    panel(ax, 58, 16, 36, 21, "a different site-packages", RIGHT_PKGS,
          edge=right_edge, size=13)

    if hot:
        cross(ax, 88, 23, size=2.2)
        note(ax, 50, 10.5, "ModuleNotFoundError: No module named 'sklearn'",
             color=ORANGE, size=16, ha="center")
    else:
        note(ax, 50, 10.5, "same import, two package folders, two answers",
             color=MUTED, size=15, ha="center", weight="normal")

    save(fig, OUT, state)


for s in ("file", "split", "break"):
    draw(s)

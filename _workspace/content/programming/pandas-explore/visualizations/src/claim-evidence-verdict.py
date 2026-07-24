#!/usr/bin/env python3
"""claim-evidence-verdict — AI 요약 문장을 주장 단위로 쪼개 원본에서 다시 센다
(섹션 ai-link-verify-summary).

난점: 요약은 한 문단으로 오기 때문에 맞는 숫자와 틀린 해석이 섞인 채 통째로 믿거나 통째로
      버리게 된다. 문장 -> 검산 코드 -> 판정의 대응이 보이면 수정 범위가 정확히 좁혀진다.
표현: 왼쪽 주장 카드 5개 -> 가운데 검산 코드 한 줄 -> 오른쪽 판정 3종의 연결도.
      MATCH는 PRIMARY, MISMATCH는 ORANGE, NEEDS CONTEXT는 윤곽만으로 구분한다.

상태: claims(주장만) / evidence(검산 코드와 실제 값) / verdict(판정과 교정된 문장).

원본 값: 노트북 셀 nb-s6-recount / nb-s6-claims 실측 출력.
실행: tools/viz/.venv/bin/python claim-evidence-verdict.py
"""
from textframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL,
                       PRIMARY, PRIMARY_FILL, Path, Rectangle, canvas, note,
                       save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "claim-evidence-verdict"

# (주장, 검산 코드, 실제 값, 판정)
ITEMS = [
    ("8 transactions", "len(df)", "8", "MATCH"),
    ("each row = one invoice", 'df["Invoice"].nunique()', "4", "MISMATCH"),
    ("no missing customer id", 'df["Customer ID"].isna().sum()', "2", "MISMATCH"),
    ("2 cancellations", 'startswith("C").sum()', "2", "MATCH"),
    ("mean quantity -33.75", 'df["Quantity"].median()', "3.0", "CONTEXT"),
]
COLOR = {"MATCH": PRIMARY, "MISMATCH": ORANGE, "CONTEXT": INK}
FILL = {"MATCH": PRIMARY_FILL, "MISMATCH": ORANGE_FILL, "CONTEXT": CANVAS}
LABEL = {"MATCH": "MATCH", "MISMATCH": "MISMATCH", "CONTEXT": "NEEDS CONTEXT"}

CX, CW, CH, GAP = 5.0, 30.0, 8.4, 2.6
EX, EW = 38.0, 28.0
VX, VW = 76.0, 21.0
YTOP = 70.0


def cell(ax, x, y, w, h, text, *, color=INK, fill=CANVAS, size=12.5, lw=2.2,
         bold=False, mono=True):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fill, edgecolor=color,
                           linewidth=lw, zorder=2, joinstyle="miter"))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=size,
            color=color, fontfamily=MONO if mono else "DejaVu Sans",
            fontweight="bold" if bold else "normal", zorder=4)


def draw(state):
    fig, ax = canvas()
    show_evidence = state in ("evidence", "verdict")
    show_verdict = state == "verdict"

    title(ax, {"claims": "an AI summary, read as five separate claims",
               "evidence": "each claim gets one line of pandas evidence",
               "verdict": "three verdicts, not two"}[state])

    note(ax, CX, YTOP + CH + 3.0, "AI claim", color=MUTED, size=13.5)
    if show_evidence:
        note(ax, EX, YTOP + CH + 3.0, "recount in the source table",
             color=MUTED, size=13.5)
    if show_verdict:
        note(ax, VX, YTOP + CH + 3.0, "verdict", color=MUTED, size=13.5)

    for i, (claim, code, actual, verdict) in enumerate(ITEMS):
        y = YTOP - i * (CH + GAP)
        col = COLOR[verdict] if show_verdict else INK
        cell(ax, CX, y, CW, CH, claim, color=col if show_verdict else INK,
             fill=FILL[verdict] if show_verdict else CANVAS, size=12.5)

        if show_evidence:
            ax.plot([CX + CW, EX], [y + CH / 2, y + CH / 2], color=FAINT,
                    linewidth=2.0, zorder=1)
            cell(ax, EX, y, EW, CH, code, color=MUTED, size=12.0)
            ax.text(EX + EW + 1.5, y + CH / 2, f"-> {actual}", ha="left",
                    va="center", fontsize=13, color=INK, fontfamily=MONO,
                    fontweight="bold", zorder=4)

        if show_verdict:
            ax.plot([EX + EW + 8.5, VX], [y + CH / 2, y + CH / 2], color=FAINT,
                    linewidth=2.0, zorder=1)
            cell(ax, VX, y, VW, CH, LABEL[verdict], color=COLOR[verdict],
                 fill=FILL[verdict], lw=2.6, bold=True, size=12.0)

    foot = {
        "claims": "five short sentences  ->  each one is a claim, not a fact",
        "evidence": "row count 8, but unique invoices 4  ->  the unit was wrong",
        "verdict": "fix two numbers, rewrite one sentence, hold one judgement",
    }[state]
    note(ax, CX, 16.0, foot, color=INK, size=14.5)
    note(ax, CX, 10.0,
         "a correct number can still carry a wrong reading  ->  check the unit too",
         color=MUTED, size=13.5)
    save(fig, OUT, state)


for s in ("claims", "evidence", "verdict"):
    draw(s)

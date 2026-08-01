#!/usr/bin/env python3
"""numeric-missing-cause-branches — 결측 원인 분기 플로차트.

난점: 같은 NaN이라도 발생 원인이 다르면 올바른 처리가 완전히 달라진다는 점을
      학습자가 놓치기 쉽다(무조건 대치하려는 습관).
표현: 가운데 NaN 상자에서 3개 원인 갈래로 분기하고, 각 원인마다 대응 처리 상자와
      담당/주의 노트를 붙인다. 상태마다 한 갈래만 PRIMARY로 켜고 나머지는 FAINT.
출처: feature-engineering-pipeline 레슨 numeric-transforms-missing 섹션 고정 예시.
자산 텍스트는 한국어 기본(tools/viz/DESIGN.md §3-1) — 영어 원문은 L(ko, en)에 보존.
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
from tableframe import (CANVAS, FAINT, INK, MUTED, PRIMARY, PRIMARY_FILL, arrow,
                        box, canvas, note, save, title)

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L  # noqa: E402

VIZ_ID = "numeric-missing-cause-branches"
OUT = Path(__file__).resolve().parent.parent / "frames" / VIZ_ID

# (branch_id, cause, treatment, note, row_yc)
BRANCHES = [
    ("not-collected", L("수집되지 않음", "not collected"),
     L("대치 + missing_indicator", "impute + missing_indicator"),
     L("담당: 데이터 오너", "owner: data owner"), 76.0),
    ("not-applicable", L("해당 없음", "not applicable"),
     L("별도 범주", "own category"),
     L("대치하지 않습니다", "do NOT impute"), 50.0),
    ("collection-failed", L("수집 실패", "collection failed"),
     L("원천 복구", "recover source"),
     L("채널별 결측률 점검", "check channel missing-rate"), 24.0),
]


def draw(active):
    fig, ax = canvas()
    title(ax, L("같은 NaN, 다른 원인  ->  다른 처리",
                "Same NaN, different cause  ->  different fix"))

    # center NaN box (always prominent)
    box(ax, 6, 42, 15, 16, "NaN", face=CANVAS, edge=INK, tcol=INK, fs=22, lw=3.0)

    for bid, cause, treat, notetxt, yc in BRANCHES:
        on = (bid == active)
        edge = PRIMARY if on else FAINT
        face = PRIMARY_FILL if on else CANVAS
        tcol = INK if on else MUTED
        ncol = PRIMARY if on else FAINT
        lw = 3.0 if on else 1.8
        alw = 3.2 if on else 1.6

        by = yc - 6.0
        # NaN -> cause
        arrow(ax, (21, 50), (30, yc), color=ncol, lw=alw)
        # cause box
        box(ax, 30, by, 22, 12, cause, face=face, edge=edge, tcol=tcol, fs=13.5, lw=lw)
        # cause -> treatment
        arrow(ax, (52, yc), (62, yc), color=ncol, lw=alw)
        # treatment box
        tfs = 11.5 if len(treat) > 16 else 13.5
        box(ax, 62, by, 33, 12, treat, face=face, edge=edge, tcol=tcol, fs=tfs, lw=lw)
        # note line below treatment
        note(ax, 62.5, by - 4.0, notetxt, color=ncol if on else MUTED,
             size=12.5, ha="left", weight="bold" if on else "normal")

    save(fig, OUT, active)


for b in BRANCHES:
    draw(b[0])

#!/usr/bin/env python3
"""pipeline-column-rails
난점: ColumnTransformer가 원본 컬럼을 num/cat 레일로 나눠 서로 다른 변환·출력명으로
      흘려보내는 경로가 눈에 안 보인다.
표현: 원본 컬럼 3개 -> num/cat 레일 -> 출력 feature 이름 DAG. 한 컬럼 경로만 PRIMARY,
      나머지는 FAINT로 죽여 "이 컬럼이 어디로 가는가"를 한 상태에 하나씩 보여준다.
출처: sklearn ColumnTransformer(num: SimpleImputer->StandardScaler / cat: OneHotEncoder).
자산 텍스트는 한국어 기본(tools/viz/DESIGN.md §3-1) — 영어 원문은 L(ko, en)에 보존.
"""
from pathlib import Path

import sys

from tableframe import (canvas, title, note, box, arrow, save,
                        CANVAS, INK, PRIMARY, PRIMARY_FILL, MUTED, FAINT)

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L  # noqa: E402

BASE = Path(__file__).resolve().parent.parent
VIZ = "pipeline-column-rails"


def st(lit):
    if lit:
        return dict(face=PRIMARY_FILL, edge=PRIMARY, tcol=INK)
    return dict(face=CANVAS, edge=FAINT, tcol=MUTED)


def acol(lit):
    return PRIMARY if lit else FAINT


# 상태별 활성 집합
LIT = {
    "age":   {"src": {"age"},   "rail": {"num"}, "out": {"num__age"}},
    "hours": {"src": {"hours"}, "rail": {"num"}, "out": {"num__hours"}},
    "job":   {"src": {"job"},   "rail": {"cat"},
              "out": {"cat__job_admin", "cat__job_service", "cat__job_tech"}},
}


def draw(state):
    lit = LIT[state]
    fig, ax = canvas()
    title(ax, L("ColumnTransformer: 원본 열 -> 레일 -> feature 이름",
                "ColumnTransformer: source column -> rail -> feature name"))

    note(ax, 11, 74, L("원본 열", "sources"), color=MUTED, size=13, ha="center")
    note(ax, 47, 74, L("레일", "rails"), color=MUTED, size=13, ha="center")
    note(ax, 85, 74, L("feature 이름", "feature names"), color=MUTED, size=13, ha="center")

    # sources
    box(ax, 4, 62, 14, 9, "age",   fs=15, **st("age" in lit["src"]))
    box(ax, 4, 47, 14, 9, "hours", fs=15, **st("hours" in lit["src"]))
    box(ax, 4, 18, 14, 9, "job",   fs=15, **st("job" in lit["src"]))

    # rails
    box(ax, 34, 49, 26, 13, L("num 레일\nSimpleImputer\n-> StandardScaler",
                              "num rail\nSimpleImputer\n-> StandardScaler"),
        fs=12.5, **st("num" in lit["rail"]))
    box(ax, 34, 14, 26, 11, L("cat 레일\nOneHotEncoder", "cat rail\nOneHotEncoder"),
        fs=12.5, **st("cat" in lit["rail"]))

    # outputs
    box(ax, 74, 63, 22, 8, "num__age",  fs=13, **st("num__age" in lit["out"]))
    box(ax, 74, 50, 22, 8, "num__hours", fs=13, **st("num__hours" in lit["out"]))
    box(ax, 74, 33, 22, 6.5, "cat__job_admin",   fs=12, **st("cat__job_admin" in lit["out"]))
    box(ax, 74, 24, 22, 6.5, "cat__job_service", fs=12, **st("cat__job_service" in lit["out"]))
    box(ax, 74, 15, 22, 6.5, "cat__job_tech",    fs=12, **st("cat__job_tech" in lit["out"]))

    # source -> rail arrows
    arrow(ax, (18, 66.5), (34, 58), color=acol("age" in lit["src"]))
    arrow(ax, (18, 51.5), (34, 53), color=acol("hours" in lit["src"]))
    arrow(ax, (18, 22.5), (34, 20), color=acol("job" in lit["src"]))

    # rail -> output arrows
    arrow(ax, (60, 57), (74, 67), color=acol("num__age" in lit["out"]))
    arrow(ax, (60, 54), (74, 54), color=acol("num__hours" in lit["out"]))
    arrow(ax, (60, 21), (74, 36.25), color=acol("cat__job_admin" in lit["out"]))
    arrow(ax, (60, 20), (74, 27.25), color=acol("cat__job_service" in lit["out"]))
    arrow(ax, (60, 18), (74, 18.25), color=acol("cat__job_tech" in lit["out"]))

    note(ax, 50, 6, L("범주형 열 하나가 범주마다 한 열로 펼쳐집니다",
                      "one categorical column fans out to one column per category"),
         color=MUTED, size=12.5, ha="center", weight="normal")

    save(fig, BASE / "frames" / VIZ, state)


for s in ("age", "hours", "job"):
    draw(s)

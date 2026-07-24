#!/usr/bin/env python3
"""pipeline-feature-name-tree
난점: 학습이 끝난 뒤 계수·중요도를 원본 컬럼으로 되짚으려면 출력 feature 이름이 어떤
      원본에서 왔는지 lineage(cat__job_admin = cat rail의 job 컬럼, admin 범주)가 필요하다.
표현: 원본 컬럼 트리. collapsed 상태는 prefix만 보여주고, expanded는 job이 3개 범주
      leaf로 펼쳐지며 각 leaf에 prefix가 보존된 full name을 PRIMARY로 붙인다.
출처: sklearn ColumnTransformer.get_feature_names_out() 명명 규칙.
"""
from pathlib import Path

from tableframe import (canvas, title, note, box, arrow, save,
                        CANVAS, INK, PRIMARY, PRIMARY_FILL, MUTED, FAINT)

BASE = Path(__file__).resolve().parent.parent
VIZ = "pipeline-feature-name-tree"


def draw_source(fig=None):
    fig, ax = canvas()
    title(ax, "Feature names: source columns before expansion")

    rows = [("age", "num__", 66), ("hours", "num__", 51), ("job", "cat__", 30)]
    for name, prefix, y in rows:
        box(ax, 20, y, 22, 9, name, face=CANVAS, edge=INK, tcol=INK, fs=15)
        note(ax, 8, y + 4.5, prefix, color=MUTED, size=13, ha="left")
        # collapsed marker
        box(ax, 46, y + 1, 7, 7, "[+]", face=CANVAS, edge=FAINT, tcol=MUTED, fs=13)
    note(ax, 57, 34.5, "3 categories (admin / service / tech)",
         color=MUTED, size=12.5, ha="left", weight="normal")

    note(ax, 50, 14, "prefixes (num__ / cat__) shown; category branches collapsed",
         color=MUTED, size=12.5, ha="center", weight="normal")
    save(fig, BASE / "frames" / VIZ, "source")


def draw_expanded():
    fig, ax = canvas()
    title(ax, "Feature names: job expands, prefix preserved in each leaf")

    # collapsed numeric columns (faint)
    box(ax, 8, 72, 22, 8, "age",   face=CANVAS, edge=FAINT, tcol=MUTED, fs=14)
    note(ax, 8, 82.5, "num__", color=FAINT, size=12, ha="left")
    box(ax, 8, 61, 22, 8, "hours", face=CANVAS, edge=FAINT, tcol=MUTED, fs=14)

    # job node (PRIMARY)
    box(ax, 8, 38, 22, 9, "job", face=PRIMARY_FILL, edge=PRIMARY, tcol=INK, fs=15)
    note(ax, 8, 49, "cat__", color=PRIMARY, size=12.5, ha="left")

    leaves = [
        ("cat__job_admin",   "job = admin",   60),
        ("cat__job_service", "job = service", 45),
        ("cat__job_tech",    "job = tech",    30),
    ]
    for full, cat, y in leaves:
        arrow(ax, (30, 42.5), (56, y + 4.5), color=PRIMARY)
        box(ax, 56, y, 34, 9, full, face=PRIMARY_FILL, edge=PRIMARY, tcol=INK, fs=13.5)
        note(ax, 73, y - 3, cat, color=MUTED, size=11, ha="center", weight="normal")

    note(ax, 50, 16, "lineage prefix cat__ is kept: cat__ + job + _<category>",
         color=INK, size=12.5, ha="center", weight="normal")
    save(fig, BASE / "frames" / VIZ, "expanded")


draw_source()
draw_expanded()

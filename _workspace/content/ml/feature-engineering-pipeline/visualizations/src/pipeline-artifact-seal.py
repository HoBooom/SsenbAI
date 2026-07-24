#!/usr/bin/env python3
"""pipeline-artifact-seal
난점: 배포된 전처리 파이프라인이 학습 시점과 동일한지 확인하려면 구성요소 전체를
      하나의 seal hash로 봉인해 대조해야 한다 — 어느 요소 하나만 바뀌어도 hash가 달라진다.
표현: 봉인 아티팩트 상자 안에 구성요소 6개 + 단일 seal hash. v1은 일치(PASS/PRIMARY),
      v2는 scaler stats 한 요소만 ORANGE로 바뀌어 hash가 달라지고 parity=MISMATCH.
출처: 파이프라인 직렬화 + 콘텐츠 해시 기반 무결성 봉인(fixture checksum).
"""
from pathlib import Path

from tableframe import (canvas, title, note, box, arrow, save,
                        CANVAS, INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL,
                        MUTED, FAINT)

BASE = Path(__file__).resolve().parent.parent
VIZ = "pipeline-artifact-seal"

COMPONENTS = [
    ("pipeline DAG",     68),
    ("schema",           60),
    ("versions",         52),
    ("scaler stats",     44),
    ("category order",   36),
    ("fixture checksum", 28),
]


def draw(state, changed, seal, parity):
    fig, ax = canvas()
    title(ax, "Sealed artifact: one hash over every component")

    # outer bundle
    box(ax, 8, 18, 56, 62, "", face=CANVAS, edge=INK, fs=1)
    note(ax, 12, 75.5, "SEALED ARTIFACT", color=INK, size=15, ha="left")

    for name, y in COMPONENTS:
        if name == changed:
            box(ax, 12, y, 48, 6, name, face=ORANGE_FILL, edge=ORANGE, tcol=INK, fs=13)
            note(ax, 61, y + 3, "changed", color=ORANGE, size=11.5, ha="left")
        else:
            box(ax, 12, y, 48, 6, name, face=CANVAS, edge=INK, tcol=INK, fs=13)

    # seal hash
    seal_edge = ORANGE if changed else PRIMARY
    seal_face = ORANGE_FILL if changed else PRIMARY_FILL
    box(ax, 12, 20, 48, 6, f"seal hash: {seal}",
        face=seal_face, edge=seal_edge, tcol=INK, fs=13.5, family="DejaVu Sans Mono")

    # parity badge
    if parity == "PASS":
        box(ax, 72, 42, 22, 14, "PARITY\nPASS", face=PRIMARY_FILL, edge=PRIMARY,
            tcol=PRIMARY, fs=16)
    else:
        box(ax, 72, 42, 22, 14, "PARITY\nMISMATCH", face=ORANGE_FILL, edge=ORANGE,
            tcol=ORANGE, fs=15)

    if changed:
        arrow(ax, (60, 47), (60, 26), color=ORANGE)
        note(ax, 72, 66, "one component changed", color=ORANGE, size=12,
             ha="left", weight="normal")
        note(ax, 72, 62, "-> hash re-derived -> mismatch", color=ORANGE, size=12,
             ha="left", weight="normal")
    else:
        note(ax, 72, 66, "all components consistent", color=MUTED, size=12,
             ha="left", weight="normal")
        note(ax, 72, 62, "-> hash matches baseline", color=MUTED, size=12,
             ha="left", weight="normal")

    save(fig, BASE / "frames" / VIZ, state)


draw("v1", changed=None,           seal="a1b2...9f", parity="PASS")
draw("v2", changed="scaler stats", seal="77c3...02", parity="MISMATCH")

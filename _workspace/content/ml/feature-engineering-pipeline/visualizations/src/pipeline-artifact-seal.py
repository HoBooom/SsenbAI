#!/usr/bin/env python3
"""pipeline-artifact-seal
난점: 배포된 전처리 파이프라인이 학습 시점과 동일한지 확인하려면 구성요소 전체를
      하나의 seal hash로 봉인해 대조해야 한다 — 어느 요소 하나만 바뀌어도 hash가 달라진다.
표현: 봉인 아티팩트 상자 안에 구성요소 6개 + 단일 seal hash. v1은 일치(PASS/PRIMARY),
      v2는 scaler stats 한 요소만 ORANGE로 바뀌어 hash가 달라지고 parity=MISMATCH.
출처: 파이프라인 직렬화 + 콘텐츠 해시 기반 무결성 봉인(fixture checksum).
자산 텍스트는 한국어 기본(tools/viz/DESIGN.md §3-1) — 영어 원문은 L(ko, en)에 보존.
"""
from pathlib import Path

import sys

from tableframe import (canvas, title, note, box, arrow, save, MONO,
                        CANVAS, INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL,
                        MUTED, FAINT)

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L  # noqa: E402

BASE = Path(__file__).resolve().parent.parent
VIZ = "pipeline-artifact-seal"

# (키, 화면 라벨, y) — 키는 상태 비교용 고정 문자열이므로 번역하지 않는다.
COMPONENTS = [
    ("pipeline DAG",     L("pipeline DAG", "pipeline DAG"),        68),
    ("schema",           L("schema", "schema"),                    60),
    ("versions",         L("버전 정보", "versions"),                52),
    ("scaler stats",     L("scaler 통계", "scaler stats"),          44),
    ("category order",   L("범주 순서", "category order"),           36),
    ("fixture checksum", L("fixture checksum", "fixture checksum"), 28),
]


def draw(state, changed, seal, parity):
    fig, ax = canvas()
    title(ax, L("봉인된 artifact: 구성요소 전체를 덮는 하나의 hash",
                "Sealed artifact: one hash over every component"))

    # outer bundle
    box(ax, 8, 18, 56, 62, "", face=CANVAS, edge=INK, fs=1)
    note(ax, 12, 75.5, L("봉인된 ARTIFACT", "SEALED ARTIFACT"), color=INK, size=15,
         ha="left")

    for key, label, y in COMPONENTS:
        if key == changed:
            box(ax, 12, y, 48, 6, label, face=ORANGE_FILL, edge=ORANGE, tcol=INK, fs=13)
            # x=65.5: 봉인 상자 테두리(x=64) 바깥으로 빼 글자가 선에 닿지 않게 한다
            note(ax, 65.5, y + 3, L("변경됨", "changed"), color=ORANGE, size=11.5,
                 ha="left")
        else:
            box(ax, 12, y, 48, 6, label, face=CANVAS, edge=INK, tcol=INK, fs=13)

    # seal hash
    seal_edge = ORANGE if changed else PRIMARY
    seal_face = ORANGE_FILL if changed else PRIMARY_FILL
    box(ax, 12, 20, 48, 6, L("봉인 hash: %s", "seal hash: %s") % seal,
        face=seal_face, edge=seal_edge, tcol=INK, fs=13.5, family=MONO)

    # parity badge — PASS/PARITY는 챕터 고정 라벨이라 유지, MISMATCH만 한국어
    if parity == "PASS":
        box(ax, 72, 42, 22, 14, "PARITY\nPASS", face=PRIMARY_FILL, edge=PRIMARY,
            tcol=PRIMARY, fs=16)
    else:
        box(ax, 72, 42, 22, 14, L("PARITY\n불일치", "PARITY\nMISMATCH"),
            face=ORANGE_FILL, edge=ORANGE, tcol=ORANGE, fs=15)

    if changed:
        arrow(ax, (60, 47), (60, 26), color=ORANGE)
        note(ax, 72, 66, L("구성요소 하나가 바뀌었습니다", "one component changed"),
             color=ORANGE, size=12, ha="left", weight="normal")
        note(ax, 72, 62, L("-> hash 재계산 -> 불일치", "-> hash re-derived -> mismatch"),
             color=ORANGE, size=12, ha="left", weight="normal")
    else:
        note(ax, 72, 66, L("구성요소 전체가 일치합니다", "all components consistent"),
             color=MUTED, size=12, ha="left", weight="normal")
        note(ax, 72, 62, L("-> hash가 baseline과 일치합니다", "-> hash matches baseline"),
             color=MUTED, size=12, ha="left", weight="normal")

    save(fig, BASE / "frames" / VIZ, state)


draw("v1", changed=None,           seal="a1b2...9f", parity="PASS")
draw("v2", changed="scaler stats", seal="77c3...02", parity="MISMATCH")

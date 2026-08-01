#!/usr/bin/env python3
"""target-encoding-lineage-audit — leakage audit of an encoding lineage row.

난점: out-of-fold 인코딩이 실제로 누수 없는지 사후 감사하려면 각 인코딩 값의
      계보(source rows, source time)를 규칙으로 검증해야 한다 — (1) 자기 행 id 가
      source_indices 에 포함되면 self-inclusion, (2) source_time 이 예측 시점보다
      미래면 시간 누수.
표현: [row_id, fold, source_indices, source_time, status] 감사 표. 한 행을 선택해
      PASS(PRIMARY) 또는 FAIL(ORANGE) 로 판정하고 위반 셀을 강조한다.
출처: feature-engineering-pipeline 레슨 — encoding lineage / leakage audit.
자산 텍스트는 한국어 기본(tools/viz/DESIGN.md §3-1) — 영어 원문은 L(ko, en)에 보존.
"""
from pathlib import Path

import sys

import tableframe as tf

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "frames" / "target-encoding-lineage-audit"

HEADER = ["row_id", "fold", "source_indices", "source_time", "status"]
COL_W = [14, 10, 26, 22, 14]
PRED_TIME = "pred_time = 10:00"


def draw(state):
    fig, ax = tf.canvas()

    if state == "pass":
        tf.title(ax, L("encoding lineage 감사 — row_id = 4  (PASS)",
                       "Encoding lineage audit — row_id = 4  (PASS)"))
        rows = [
            ["1", "1", "[0,4,5]", "09:20", "-"],
            ["4", "1", "[0,1,5]", "09:40", "PASS"],
            ["6", "1", "[0,4,5]", "09:30", "-"],
        ]
        sel = 1
        style = {
            (sel, 0): (tf.PRIMARY_FILL, tf.PRIMARY, tf.PRIMARY, "bold"),
            (sel, 1): (tf.PRIMARY_FILL, tf.PRIMARY, tf.PRIMARY, "bold"),
            (sel, 2): (tf.PRIMARY_FILL, tf.PRIMARY, tf.PRIMARY, "bold"),
            (sel, 3): (tf.PRIMARY_FILL, tf.PRIMARY, tf.PRIMARY, "bold"),
            (sel, 4): (tf.PRIMARY, tf.PRIMARY, tf.CANVAS, "bold"),
        }
        checks = [
            (L("id 4가 [0,1,5]에 없음   -> 자기 포함 없음",
               "id 4 not in [0,1,5]   -> no self-inclusion"), tf.PRIMARY),
            (L("source_time 09:40 <= 10:00   -> 미래 누수 없음",
               "source_time 09:40 <= 10:00   -> no future leak"), tf.PRIMARY),
        ]
        verdict = L("PASS  — lineage 깨끗함", "PASS  — lineage clean")
        vcol = tf.PRIMARY
    else:
        tf.title(ax, L("encoding lineage 감사 — row_id = 2  (FAIL)",
                       "Encoding lineage audit — row_id = 2  (FAIL)"))
        rows = [
            ["0", "0", "[1,4]", "09:05", "-"],
            ["2", "0", "[2,3]", L("미래 11:10", "future 11:10"), "FAIL"],
            ["5", "0", "[1,4]", "09:15", "-"],
        ]
        sel = 1
        style = {
            (sel, 0): (tf.ORANGE_FILL, tf.ORANGE, tf.ORANGE, "bold"),
            (sel, 1): (tf.ORANGE_FILL, tf.ORANGE, tf.ORANGE, "bold"),
            (sel, 2): (tf.ORANGE, tf.ORANGE, tf.CANVAS, "bold"),
            (sel, 3): (tf.ORANGE, tf.ORANGE, tf.CANVAS, "bold"),
            (sel, 4): (tf.ORANGE, tf.ORANGE, tf.CANVAS, "bold"),
        }
        checks = [
            (L("id 2가 [2,3]에 있음   -> 자기 포함",
               "id 2 IS in [2,3]   -> self-inclusion"), tf.ORANGE),
            (L("source_time 11:10 > 10:00   -> 미래 누수",
               "source_time 11:10 > 10:00   -> future leak"), tf.ORANGE),
        ]
        verdict = L("FAIL  — 위반 2건", "FAIL  — 2 violations")
        vcol = tf.ORANGE

    tf.table(ax, 8, 74, HEADER, rows, COL_W, row_h=7.2, fs=13, cell_style=style)
    tf.note(ax, 8, 40, PRED_TIME, color=tf.MUTED, size=13, family=tf.MONO)

    tf.note(ax, 8, 30, L("감사 규칙:", "audit rules:"), color=tf.INK, size=14)
    for k, (txt, col) in enumerate(checks):
        tf.note(ax, 10, 23 - k * 6, txt, color=col, size=13.5, family=tf.MONO)

    tf.box(ax, 66, 8, 28, 12, verdict, face=tf.CANVAS, edge=vcol, tcol=vcol, fs=14)

    tf.save(fig, OUT, state)


for s in ["pass", "fail"]:
    draw(s)

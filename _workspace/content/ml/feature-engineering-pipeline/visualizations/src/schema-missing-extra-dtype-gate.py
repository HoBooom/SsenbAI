#!/usr/bin/env python3
"""schema-missing-extra-dtype-gate — 요청이 통과하는 3단 게이트.

난점: 스키마 검증 실패의 "종류"가 다른데, 어디서 걸리는지 학습자가 구분하지 못한다.
      컬럼 누락은 이름 게이트, 문자열 나이는 dtype/coercion 게이트, 값 벗어남은 range
      게이트에서 걸리고, 여분 컬럼은 실패가 아니라 metadata로 분리된다.
표현: [name] -> [dtype/coercion] -> [range] 3단 게이트를 가로로 두고 하나의 나쁜 요청을
      실패 지점까지 흘려보낸다. 실패 게이트만 ORANGE, 이후 게이트는 FAINT(미도달).
출처: feature-engineering-pipeline 레슨(스키마 게이트/coercion) 저작 지침.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from tableframe import (  # noqa: E402
    canvas, title, note, box, arrow, save,
    INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT, CANVAS,
    MONO,
)

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L  # noqa: E402

VIZ_ID = "schema-missing-extra-dtype-gate"
OUT = Path(__file__).parent.parent / "frames" / VIZ_ID

GATES = [(L("이름 게이트", "name gate"), 20.0),
         (L("dtype / 형변환", "dtype / coercion"), 42.0),
         (L("범위 게이트", "range gate"), 64.0)]
GW, GH, GY = 18.0, 15.0, 40.0


def gate(ax, x, label, status):
    if status == "pass":
        face, edge, tcol = PRIMARY_FILL, PRIMARY, PRIMARY
        tag, tagc = "PASS", PRIMARY
    elif status == "fail":
        face, edge, tcol = ORANGE_FILL, ORANGE, INK
        tag, tagc = "FAIL", ORANGE
    else:  # skip / not reached
        face, edge, tcol = CANVAS, FAINT, MUTED
        tag, tagc = "--", MUTED
    box(ax, x, GY, GW, GH, label, face=face, edge=edge, tcol=tcol, fs=13,
        lw=2.6 if status != "skip" else 1.6)
    note(ax, x + GW / 2, GY - 4.5, tag, color=tagc, size=15, ha="center")


def req_card(ax, cols, missing=None):
    note(ax, 3, GY + GH + 3, L("요청 열", "request cols"), color=MUTED, size=13)
    y = GY + GH - 1
    for c in cols:
        col = INK
        box(ax, 2.5, y - 4.6, 15, 4.4, c, face=CANVAS, edge=INK, tcol=col,
            fs=12, lw=2.0, family=MONO)
        y -= 5.0
    if missing:
        box(ax, 2.5, y - 4.6, 15, 4.4, missing + " ?", face=ORANGE_FILL,
            edge=ORANGE, tcol=INK, fs=12, lw=2.2, family=MONO)


def flow_arrows(ax, upto):
    # arrows: req->g1, g1->g2, g2->g3, g3->out ; dim beyond 'upto' gate index
    segs = [(17.6, 20.0), (38.0, 42.0), (60.0, 64.0), (82.0, 86.0)]
    for i, (x0, x1) in enumerate(segs):
        c = INK if i <= upto else FAINT
        arrow(ax, (x0, GY + GH / 2), (x1, GY + GH / 2), color=c, lw=2.6)


def render(state):
    fig, ax = canvas()
    title(ax, L("schema 게이트: 이름 -> dtype/형변환 -> 범위",
                "Schema gates: name -> dtype/coercion -> range"))

    if state == "missing":
        req_card(ax, ["age", "job"], missing="event_time")
        gate(ax, GATES[0][1], GATES[0][0], "fail")
        gate(ax, GATES[1][1], GATES[1][0], "skip")
        gate(ax, GATES[2][1], GATES[2][0], "skip")
        flow_arrows(ax, upto=0)
        # verdict from name gate
        arrow(ax, (GATES[0][1] + GW / 2, GY), (GATES[0][1] + GW / 2, GY - 12),
              color=ORANGE, lw=2.6)
        box(ax, GATES[0][1] - 2, GY - 20, 22, 6,
            L("판정: 복구 대상", "verdict: recover"), face=ORANGE_FILL,
            edge=ORANGE, tcol=INK, fs=13, lw=2.4)
        note(ax, 6, 9, L("필수 열 'event_time' 없음 -> 이름 게이트 FAIL",
                         "required column 'event_time' missing -> name gate FAIL"),
             color=ORANGE, size=14)

    elif state == "extra":
        req_card(ax, ["age", "job", "event_time", "campaign_id"])
        gate(ax, GATES[0][1], GATES[0][0], "pass")
        gate(ax, GATES[1][1], GATES[1][0], "pass")
        gate(ax, GATES[2][1], GATES[2][0], "pass")
        flow_arrows(ax, upto=3)
        # split extra to metadata from name gate, downward
        arrow(ax, (GATES[0][1] + GW / 2, GY), (GATES[0][1] + GW / 2, GY - 12),
              color=MUTED, lw=2.4)
        box(ax, GATES[0][1] - 6, GY - 20, 30, 6,
            L("metadata (모델 입력 아님)", "metadata (not model input)"),
            face=CANVAS, edge=MUTED, tcol=MUTED, fs=12, lw=2.2)
        box(ax, 86, GY + 1, 12, 13, L("모델\n입력", "model\ninput"),
            face=PRIMARY_FILL, edge=PRIMARY, tcol=PRIMARY, fs=12, lw=2.4)
        note(ax, 6, 9,
             L("extra 'campaign_id'는 metadata로 분리, 필수 열은 모두 PASS",
               "extra 'campaign_id' split to metadata; required cols all PASS"),
             color=PRIMARY, size=14)

    else:  # wrong-dtype
        req_card(ax, ["age='31'", "job", "event_time"])
        gate(ax, GATES[0][1], GATES[0][0], "pass")
        gate(ax, GATES[1][1], GATES[1][0], "fail")
        gate(ax, GATES[2][1], GATES[2][0], "skip")
        flow_arrows(ax, upto=1)
        arrow(ax, (GATES[1][1] + GW / 2, GY), (GATES[1][1] + GW / 2, GY - 12),
              color=ORANGE, lw=2.6)
        box(ax, GATES[1][1] - 6, GY - 20, 30, 6,
            "coerce('31'->int64) FAIL", face=ORANGE_FILL, edge=ORANGE,
            tcol=INK, fs=12, lw=2.4)
        note(ax, 6, 9,
             L("이름은 맞지만 age가 문자열 '31' -> dtype/형변환 게이트 FAIL",
               "names ok, but age is string '31' -> dtype/coercion gate FAIL"),
             color=ORANGE, size=14)

    save(fig, OUT, state)


if __name__ == "__main__":
    for s in ["missing", "extra", "wrong-dtype"]:
        render(s)

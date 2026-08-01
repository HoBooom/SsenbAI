#!/usr/bin/env python3
"""schema-passport — 컬럼 스키마 여권 카드.

난점: 스키마 계약을 "이름만 맞으면 된다"로 오해하기 쉽다. 실제로는 dtype/range/
      timezone/owner/availability까지 한 컬럼의 통과 조건이며, 특히 datetime의
      naive(무시간대)·미제공은 이름·dtype이 맞아도 계약 위반이라는 점이 핵심.
표현: 컬럼별 "여권 카드"로 필드 목록을 세워, 활성 카드는 PRIMARY로 펼치고 나머지는
      FAINT로 접는다. event_time 카드는 timezone/availability 필드를 ORANGE로 실패 표시.
출처: feature-engineering-pipeline 레슨(스키마 계약/타임존 정합) 저작 지침.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from tableframe import (  # noqa: E402
    canvas, title, note, table, save,
    INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, CANVAS,
)

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L  # noqa: E402

VIZ_ID = "schema-passport"
OUT = Path(__file__).parent.parent / "frames" / VIZ_ID

# 필드 키는 내부 식별자(영문 고정), 화면 라벨만 L()로 전환한다.
FIELD_LABEL = {
    "dtype": L("dtype", "dtype"),
    "range": L("범위", "range"),
    "timezone": L("timezone", "timezone"),
    "availability": L("가용성", "availability"),
    "owner": L("데이터 오너", "owner"),
    "status": L("판정", "status"),
}
V_MISSING = L("없음", "MISSING")

CARDS = {
    "age": {
        "col": "age",
        "rows": [("dtype", "int64"), ("range", "17..90"), ("timezone", "n/a"),
                 ("availability", "ok"), ("owner", "ok"), ("status", "PASS")],
        "fail": set(),
    },
    "job": {
        "col": "job",
        "rows": [("dtype", "category"), ("range", "{admin,service,tech}"),
                 ("timezone", "n/a"), ("availability", "ok"),
                 ("owner", "ok"), ("status", "PASS")],
        "fail": set(),
    },
    "event_time": {
        "col": "event_time",
        "rows": [("dtype", "datetime"), ("range", "2019..2024"),
                 ("timezone", "naive"), ("availability", V_MISSING),
                 ("owner", "ok"), ("status", "FAIL")],
        "fail": {"timezone", "availability", "status"},
    },
}

# state id -> card key
STATE_TO_KEY = {"age": "age", "job": "job", "event-time": "event_time"}
ORDER = ["age", "job", "event_time"]


HEADER = [L("필드", "field"), L("값", "value")]


def draw_active(ax, key):
    card = CARDS[key]
    header = HEADER
    rows = [[FIELD_LABEL[f], v] for f, v in card["rows"]]
    style = {}
    for i, (f, v) in enumerate(card["rows"]):
        if f in card["fail"]:
            style[(i, 0)] = (ORANGE_FILL, ORANGE, INK, "bold")
            style[(i, 1)] = (ORANGE_FILL, ORANGE, INK, "bold")
        elif f == "status" and v == "PASS":
            style[(i, 0)] = (PRIMARY_FILL, PRIMARY, PRIMARY, "bold")
            style[(i, 1)] = (PRIMARY_FILL, PRIMARY, PRIMARY, "bold")
    table(ax, 6, 78, header, rows, col_w=[15, 27], row_h=5.6, fs=12,
          cell_style=style, header_fill=PRIMARY_FILL, label=card["col"],
          label_color=PRIMARY)


def draw_faint(ax, key, y_top):
    card = CARDS[key]
    header = HEADER
    d = dict(card["rows"])
    rows = [[FIELD_LABEL["dtype"], d["dtype"]],
            [FIELD_LABEL["status"], d["status"]]]
    table(ax, 60, y_top, header, rows, col_w=[13, 20], row_h=5.4, fs=12,
          label=card["col"], dim=True)


def render(state):
    key = STATE_TO_KEY[state]
    others = [k for k in ORDER if k != key]
    fig, ax = canvas()
    title(ax, L("열 schema 여권", "Column schema passport"))
    draw_active(ax, key)
    draw_faint(ax, others[0], 76)
    draw_faint(ax, others[1], 42)
    note(ax, 6, 87, L("펼친 카드가 활성, 나머지는 접힘",
                      "active card = PRIMARY, others folded (FAINT)"),
         color=MUTED, size=13)
    if key == "event_time":
        note(ax, 6, 9,
             L("datetime dtype은 맞지만 naive tz + 가용성 없음 -> FAIL",
               "datetime dtype ok, but naive tz + missing availability -> FAIL"),
             color=ORANGE, size=14)
    else:
        note(ax, 6, 9, L("필수 필드가 모두 있습니다 -> PASS",
                         "all required fields present -> PASS"),
             color=PRIMARY, size=14)
    save(fig, OUT, state)


if __name__ == "__main__":
    for s in ["age", "job", "event-time"]:
        render(s)

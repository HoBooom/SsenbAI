#!/usr/bin/env python3
"""cancel-return-missing-tree — 12.6 취소/반품/결측 판정 결정 트리.

난점: 학습자는 "이상한 행은 그냥 다 버리면 된다"고 여겨, 취소(반품 감사 대상)와
      단순 무효행(수량/단가<=0)과 고객ID 결측(비식별)을 한 덩어리로 취급한다.
      드롭 한 번이면 서로 다른 품질 상태가 뭉개진다.
표현: 4개 조건(invoice prefix C? / Quantity>0? / Price>0? / Customer ID present?)을
      순차 판정하는 결정 트리 -> 4개 출구(purchase / return-audit / unidentified /
      invalid-price). 상태마다 실제 14행 투영의 예시 인보이스로 한 경로를 강조하고
      해당 reason code(ASCII)를 보인다. 489464 는 수량/단가/ID 를 동시 위반.
출처: https://archive.ics.uci.edu/dataset/502/online+retail+ii
"""
import sys
from pathlib import Path

SRC = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/src"
if SRC not in sys.path:
    sys.path.insert(0, SRC)
import clusterviz as cv  # noqa: E402

OUT = Path(SRC).parent / "frames" / "cancel-return-missing-tree"

# 상태별: 예시 invoice, reason code, 강조할 결정 노드 경로, 강조 출구
STATE_INFO = {
    "purchase": ("invoice 529924", "PASS_ALL",
                 ["n1", "n2", "n3", "n4"], "purchase"),
    "return-audit": ("invoice C489449", "CANCEL_PREFIX_C",
                     ["n1"], "return-audit"),
    "unidentified": ("invoice 489525", "MISSING_CUSTOMER_ID",
                     ["n1", "n2", "n3", "n4"], "unidentified"),
    "invalid-price": ("invoice 489464 (Qty=-96, Price=0.00, ID missing)",
                      "NONPOSITIVE_QTY_OR_PRICE",
                      ["n1", "n2"], "invalid-price"),
}

# 결정 노드 위치: id -> (x, y, w, h, label)
NODES = {
    "n1": (12, 78, 30, 8, "invoice prefix = C ?"),
    "n2": (12, 62, 30, 8, "Quantity > 0 ?"),
    "n3": (12, 46, 30, 8, "Price > 0 ?"),
    "n4": (12, 30, 30, 8, "Customer ID present ?"),
}

# 출구 위치: id -> (x, y, w, h, label, reason)
EXITS = {
    "return-audit": (58, 77, 34, 9, "return-audit", "CANCEL_PREFIX_C"),
    "invalid-price": (58, 50, 34, 9, "invalid-price", "NONPOSITIVE_QTY_OR_PRICE"),
    "unidentified": (58, 26, 34, 9, "unidentified", "MISSING_CUSTOMER_ID"),
    "purchase": (12, 12, 30, 9, "purchase", "PASS_ALL"),
}


def render(state):
    example, reason, path_nodes, exit_id = STATE_INFO[state]
    fig, ax = cv.canvas()
    cv.title(ax, "Cancel / return / missing: decision tree, keep audit branches", y=94)

    # 결정 노드
    for nid, (x, y, w, h, label) in NODES.items():
        active = nid in path_nodes
        face = cv.PRIMARY_FILL if active else cv.CANVAS
        edge = cv.PRIMARY if active else cv.INK
        tcol = cv.PRIMARY if active else cv.INK
        cv.box(ax, x, y, w, h, label, face=face, edge=edge, tcol=tcol,
               fs=11, lw=3.0 if active else 2.4)

    # 출구
    for eid, (x, y, w, h, label, rc) in EXITS.items():
        active = (eid == exit_id)
        face = cv.ORANGE_FILL if active else cv.CANVAS
        edge = cv.ORANGE if active else cv.FAINT
        tcol = cv.ORANGE if active else cv.MUTED
        cv.box(ax, x, y, w, h, "-> " + label, face=face, edge=edge, tcol=tcol,
               fs=12, lw=3.0 if active else 2.0)
        rcol = cv.ORANGE if active else cv.MUTED
        cv.note(ax, x + w / 2, y - 2.6, "reason: " + rc, color=rcol,
                size=9.5, ha="center", family=cv.MONO)

    def acol(on):
        return cv.PRIMARY if on else cv.FAINT

    def alw(on):
        return 2.8 if on else 1.6

    # 간선 + Yes/No 라벨
    # n1 --No--> n2 (down spine) ; n1 --Yes--> return-audit
    on = ("n1" in path_nodes and "n2" in path_nodes)
    cv.arrow(ax, (27, 78), (27, 70), color=acol(on), lw=alw(on))
    cv.note(ax, 29, 74, "No", color=(cv.PRIMARY if on else cv.MUTED), size=10, family=cv.MONO)
    on = (state == "return-audit")
    cv.arrow(ax, (42, 82), (58, 81.5), color=acol(on), lw=alw(on))
    cv.note(ax, 50, 84.5, "Yes", color=(cv.PRIMARY if on else cv.MUTED), size=10, family=cv.MONO)

    # n2 --Yes--> n3 ; n2 --No--> invalid-price
    on = ("n2" in path_nodes and "n3" in path_nodes)
    cv.arrow(ax, (27, 62), (27, 54), color=acol(on), lw=alw(on))
    cv.note(ax, 29, 58, "Yes", color=(cv.PRIMARY if on else cv.MUTED), size=10, family=cv.MONO)
    on = (state == "invalid-price")
    cv.arrow(ax, (42, 65), (58, 56), color=acol(on), lw=alw(on))
    cv.note(ax, 49, 63, "No", color=(cv.PRIMARY if on else cv.MUTED), size=10, family=cv.MONO)

    # n3 --Yes--> n4 ; n3 --No--> invalid-price
    on = ("n3" in path_nodes and "n4" in path_nodes)
    cv.arrow(ax, (27, 46), (27, 38), color=acol(on), lw=alw(on))
    cv.note(ax, 29, 42, "Yes", color=(cv.PRIMARY if on else cv.MUTED), size=10, family=cv.MONO)
    cv.arrow(ax, (42, 49), (58, 53), color=cv.FAINT, lw=1.6)
    cv.note(ax, 49, 47.5, "No", color=cv.MUTED, size=10, family=cv.MONO)

    # n4 --No--> unidentified ; n4 --Yes--> purchase
    on = (state == "unidentified")
    cv.arrow(ax, (42, 32), (58, 30), color=acol(on), lw=alw(on))
    cv.note(ax, 50, 34, "No", color=(cv.PRIMARY if on else cv.MUTED), size=10, family=cv.MONO)
    on = (state == "purchase")
    cv.arrow(ax, (27, 30), (27, 21), color=acol(on), lw=alw(on))
    cv.note(ax, 29, 25, "Yes", color=(cv.PRIMARY if on else cv.MUTED), size=10, family=cv.MONO)

    # 예시 / reason 배너
    cv.box(ax, 50, 12, 46, 10, face=cv.CANVAS, edge=cv.INK, lw=2.2)
    cv.note(ax, 52, 19, "example: " + example, color=cv.INK, size=10.5,
            ha="left", family=cv.MONO)
    cv.note(ax, 52, 14.5, "reason_code = " + reason, color=cv.ORANGE, size=11,
            ha="left", family=cv.MONO)

    cv.note(ax, 50, 4.2,
            "one drop would hide different quality states; keep audit branches",
            color=cv.MUTED, size=11.5, ha="center", family=cv.MONO)
    cv.note(ax, 50, 1.2, "source: UCI Online Retail II (dataset 502)",
            color=cv.MUTED, size=9, ha="center", family=cv.MONO)

    cv.save(fig, OUT, state)


for st in ("purchase", "return-audit", "unidentified", "invalid-price"):
    render(st)

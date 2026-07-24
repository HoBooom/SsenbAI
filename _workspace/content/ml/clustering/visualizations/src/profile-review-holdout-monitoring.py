#!/usr/bin/env python3
"""profile-review-holdout-monitoring — 12.6 프로필->검수->홀드아웃->모니터링 상태기계.

난점: 학습자는 교육 픽스처에서 프로필이 완성되면 곧바로 실제 고객 액션에 써도 된다고
      오해한다. 실제로는 사람 승인·production=false·홀드아웃 필수·자동 가치명 금지라는
      게이트를 통과해야 하며, production_approval=False 이면 실행이 차단된다.
표현: neutral profile -> review -> randomized holdout -> monitoring 4노드 상태기계.
      상태마다 해당 노드를 강조하고 필요한 증거/오너와 runnable/blocked 태그(차단 사유)를
      보인다. 하단에 4개 게이트 플래그 패널. 효과 수치는 다루지 않는다(스키마 전용).
출처: https://archive.ics.uci.edu/dataset/502/online+retail+ii
"""
import sys
from pathlib import Path

SRC = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/src"
if SRC not in sys.path:
    sys.path.insert(0, SRC)
import clusterviz as cv  # noqa: E402

OUT = Path(SRC).parent / "frames" / "profile-review-holdout-monitoring"

# 노드: id -> (x, label)
NODE_ORDER = ["profile", "review", "holdout", "monitoring"]
NODE_LABEL = {
    "profile": "neutral\nprofile",
    "review": "review\n(fixture / prod)",
    "holdout": "randomized\nholdout",
    "monitoring": "outcome /\nguardrail",
}

# 상태별: evidence, owner, tag(runnable/blocked), block reason
STATE_INFO = {
    "profile": ("evidence: centroid + hash registered", "owner: content-author",
                "blocked", "awaiting human approval on review fixture"),
    "review": ("evidence: human approval on education fixture", "owner: reviewer",
                "runnable (fixture) / blocked (production)",
                "production_approval = False"),
    "holdout": ("evidence: eligibility check + randomized holdout arm",
                "owner: experiment", "blocked",
                "holdout required and production_approval = False"),
    "monitoring": ("evidence: guardrail metrics, continue / stop rule",
                   "owner: monitoring", "blocked",
                   "no production run authorized"),
}

# 게이트 플래그: (label, value)
GATES = [
    ("human_approval", "required"),
    ("production", "False"),
    ("holdout_required", "True"),
    ("auto_value_name", "forbidden"),
]

KEYNOTE = ("education fixture complete, but production_approval = False "
           "=> cannot go to real customer action")


def render(state):
    evidence, owner, tag, block = STATE_INFO[state]
    fig, ax = cv.canvas()
    cv.title(ax, "Profile -> review -> holdout -> monitoring: gated state machine", y=94)

    # --- state machine nodes ---
    cy = 64.0
    ch = 13.0
    cw = 18.0
    gap = 6.0
    total = len(NODE_ORDER) * cw + (len(NODE_ORDER) - 1) * gap
    x0 = (100 - total) / 2
    centers = []
    for i, nid in enumerate(NODE_ORDER):
        x = x0 + i * (cw + gap)
        centers.append((x + cw / 2, cy + ch / 2))
        active = (nid == state)
        face = cv.PRIMARY_FILL if active else cv.CANVAS
        edge = cv.PRIMARY if active else cv.INK
        tcol = cv.PRIMARY if active else cv.INK
        cv.box(ax, x, cy, cw, ch, NODE_LABEL[nid], face=face, edge=edge, tcol=tcol,
               fs=11, lw=3.2 if active else 2.4)
        if i < len(NODE_ORDER) - 1:
            xa = x + cw
            cv.arrow(ax, (xa, cy + ch / 2), (xa + gap, cy + ch / 2),
                     color=cv.INK, lw=2.4, ms=13)

    # continue/stop self-loop hint on monitoring
    mx, my = centers[-1]
    cv.note(ax, mx, cy - 3.0, "continue / stop", color=cv.MUTED, size=9.5,
            ha="center", family=cv.MONO)

    # --- evidence / owner / tag panel ---
    runnable = tag.startswith("runnable")
    tag_edge = cv.PRIMARY if runnable else cv.ORANGE
    tag_fill = cv.PRIMARY_FILL if runnable else cv.ORANGE_FILL
    tag_txt = cv.PRIMARY if runnable else cv.ORANGE
    cv.box(ax, 8, 33, 62, 22, face=cv.CANVAS, edge=cv.INK, lw=2.4)
    cv.note(ax, 11, 51, "active state: " + state, color=cv.INK, size=13,
            ha="left", family=cv.MONO)
    cv.note(ax, 11, 45.5, evidence, color=cv.INK, size=11, ha="left", family=cv.MONO)
    cv.note(ax, 11, 40.5, owner, color=cv.MUTED, size=11, ha="left", family=cv.MONO)
    cv.note(ax, 11, 35.5, "block_reason: " + block, color=cv.ORANGE, size=10.5,
            ha="left", family=cv.MONO)

    # runnable / blocked tag
    cv.box(ax, 74, 44, 22, 9, "tag: " + ("runnable" if runnable else "blocked"),
           face=tag_fill, edge=tag_edge, tcol=tag_txt, fs=11.5, lw=2.8)
    cv.note(ax, 85, 41, tag, color=tag_txt, size=8.5, ha="center", family=cv.MONO)

    # --- gate flags panel ---
    cv.note(ax, 74, 35, "gate flags", color=cv.INK, size=11, ha="left", family=cv.MONO)
    gy = 30.5
    for label, value in GATES:
        cv.note(ax, 74, gy, "- " + label + " = " + value, color=cv.MUTED,
                size=10, ha="left", family=cv.MONO)
        gy -= 3.6

    cv.note(ax, 50, 12,
            "education fixture complete, but production_approval = False =>",
            color=cv.ORANGE, size=12, ha="center", family=cv.MONO)
    cv.note(ax, 50, 8.2, "cannot go to real customer action",
            color=cv.ORANGE, size=12, ha="center", family=cv.MONO)
    cv.note(ax, 50, 3.5, "source: UCI Online Retail II (dataset 502)",
            color=cv.MUTED, size=9, ha="center", family=cv.MONO)

    cv.save(fig, OUT, state)


for st in NODE_ORDER:
    render(st)

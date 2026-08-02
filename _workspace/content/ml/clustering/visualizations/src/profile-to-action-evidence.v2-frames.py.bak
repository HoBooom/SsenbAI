#!/usr/bin/env python3
"""profile-to-action-evidence — 12.1 성공 기준 (프로파일은 증거가 아니다).

난점: "군집 프로파일을 만들면 곧바로 그 그룹에 연락하고 효과가 있다고 말할 수 있다"는
      비약. 프로파일 생성은 접촉 권한도, 효과 증거도 부여하지 않는다.
표현: neutral profile -> human interpretation -> policy eligibility ->
      randomized holdout -> outcome/guardrail 5단계 체인. 각 상태에서 관련
      단계만 강조하고 필요한 입력/책임자를 ASCII로 보인다. uplift 수치 없음(schema only).
출처: https://archive.ics.uci.edu/dataset/502/online+retail+ii
"""
import sys
from pathlib import Path

SRC = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/clustering/visualizations/src"
sys.path.insert(0, SRC)
import clusterviz as cv  # noqa: E402

OUT = Path(SRC).parent / "frames" / "profile-to-action-evidence"

STAGES = ["neutral\nprofile", "human\ninterpretation", "policy\neligibility",
          "randomized\nholdout", "outcome /\nguardrail"]

BW, BH, GAP = 15.0, 18.0, 3.6
Y = 48.0
START = (100 - (5 * BW + 4 * GAP)) / 2


def left(i):
    return START + i * (BW + GAP)


# state -> (highlighted stage indices, note lines)
STATE = {
    "profile": ([0, 1],
                ["input: scaled features (no identity claim)",
                 "owner: data + human analyst names the group"]),
    "eligibility": ([2],
                    ["input: written policy / consent rules",
                     "owner: product + legal grant contact rights"]),
    "holdout": ([3],
                ["input: randomized treat/control assignment",
                 "owner: experiment team runs the test"]),
    "outcome": ([4],
                ["input: guardrail + primary metrics",
                 "owner: business reads effect, not the profile"]),
}


def render(state):
    fig, ax = cv.canvas()
    cv.title(ax, "From profile to action: evidence, not assumption", y=93)

    hi, rows = STATE[state]
    for i, label in enumerate(STAGES):
        x = left(i)
        on = i in hi
        face = cv.PRIMARY_FILL if on else cv.CANVAS
        edge = cv.PRIMARY if on else cv.INK
        tcol = cv.PRIMARY if on else cv.INK
        cv.box(ax, x, Y, BW, BH, label, face=face, edge=edge, tcol=tcol,
               fs=11.5, lw=3.4 if on else 2.4)
        if i < 4:
            cv.arrow(ax, (x + BW, Y + BH / 2), (left(i + 1), Y + BH / 2),
                     color=cv.INK, lw=2.4, ms=14)

    # "not evidence" barrier between interpretation and eligibility
    bx = (left(1) + BW + left(2)) / 2
    ax.plot([bx, bx], [Y - 2, Y + BH + 2], color=cv.ORANGE, lw=2.6,
            linestyle=(0, (4, 3)), zorder=4)
    cv.note(ax, bx, Y + BH + 5.2, "not evidence", color=cv.ORANGE, size=10.5,
            ha="center", family=cv.MONO)

    # per-state input/owner panel
    px0, py0, pw, ph = 12, 20, 76, 16
    cv.box(ax, px0, py0, pw, ph, face=cv.CANVAS, edge=cv.PRIMARY, lw=2.8)
    cv.note(ax, px0 + 3, py0 + ph - 5, rows[0], color=cv.INK, size=12,
            ha="left", family=cv.MONO)
    cv.note(ax, px0 + 3, py0 + ph - 11, rows[1], color=cv.PRIMARY, size=12,
            ha="left", family=cv.MONO)

    # key message in every frame
    cv.note(ax, 50, 10,
            "creating a profile does NOT grant contact rights or effect evidence",
            color=cv.ORANGE, size=12.5, ha="center")
    cv.note(ax, 50, 4.5, "schema only - no uplift numbers", color=cv.MUTED,
            size=11, ha="center")
    cv.save(fig, OUT, state)


for st in ("profile", "eligibility", "holdout", "outcome"):
    render(st)

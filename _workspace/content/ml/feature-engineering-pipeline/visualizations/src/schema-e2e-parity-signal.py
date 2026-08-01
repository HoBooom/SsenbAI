#!/usr/bin/env python3
"""schema-e2e-parity-signal — train/batch/online 3레일 단계 해시 정합.

난점: 최종 예측 클래스가 같으면 파이프라인이 정합하다고 착각한다. 하지만 중간 변환
      벡터 해시가 다르면(온라인 레일) 서로 다른 표현에서 우연히 같은 클래스가 나온
      것이며, 이는 잠복한 파이프라인 스큐다. "same class != same vector".
표현: raw/vector/prediction 단계 해시를 approved 기준과 대조하는 3레일을 신호등 상태
      점으로 요약. 활성 레일은 PRIMARY, 온라인의 vector 셀만 ORANGE로 mid-step FAIL.
출처: feature-engineering-pipeline 레슨(train/serve 스큐/단계 해시) 저작 지침.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle  # noqa: E402

sys.path.insert(0, str(Path(__file__).parent))
from tableframe import (  # noqa: E402
    canvas, title, note, box, save,
    INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT, CANVAS,
    MONO,
)

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L  # noqa: E402

VIZ_ID = "schema-e2e-parity-signal"
OUT = Path(__file__).parent.parent / "frames" / VIZ_ID

APPROVED = {"raw": "a1f3", "vector": "9c2e", "prediction": "07bd"}
# per-rail step hashes
RAILS = {
    "train": {"raw": "a1f3", "vector": "9c2e", "prediction": "07bd"},
    "batch": {"raw": "a1f3", "vector": "9c2e", "prediction": "07bd"},
    "online": {"raw": "a1f3", "vector": "5d81", "prediction": "07bd"},
}
STEPS = ["raw", "vector", "prediction"]
COLX = {"raw": 22.0, "vector": 44.0, "prediction": 66.0}
CW, CH = 18.0, 10.0
RAIL_Y = {"train": 62.0, "batch": 44.0, "online": 26.0}


def light(ax, x, y, ok):
    ax.add_patch(Circle((x, y), 2.6, facecolor=PRIMARY_FILL if ok else ORANGE_FILL,
                        edgecolor=PRIMARY if ok else ORANGE, linewidth=2.6,
                        zorder=4))
    ax.add_patch(Circle((x, y), 1.1, facecolor=PRIMARY if ok else ORANGE,
                        edgecolor="none", zorder=5))


def render(state):
    fig, ax = canvas()
    title(ax, L("E2E parity: 레일별 단계 hash",
                "End-to-end parity: step hashes per rail"))

    # approved reference header row
    note(ax, 6, 84, L("승인본", "approved"), color=MUTED, size=13)
    for st in STEPS:
        box(ax, COLX[st], 80, CW, 8, st + ":" + APPROVED[st], face=CANVAS,
            edge=MUTED, tcol=MUTED, fs=12, lw=1.8, family=MONO)

    for rail, y in RAIL_Y.items():
        active = (rail == state)
        h = RAILS[rail]
        note(ax, 6, y + CH / 2, rail, color=INK if active else MUTED,
             size=15 if active else 13)
        rail_ok = True
        for st in STEPS:
            match = (h[st] == APPROVED[st])
            if not match:
                rail_ok = False
                face, edge, tcol, lw = ORANGE_FILL, ORANGE, INK, 2.8
            elif active:
                face, edge, tcol, lw = PRIMARY_FILL, PRIMARY, INK, 2.8
            else:
                face, edge, tcol, lw = CANVAS, FAINT, MUTED, 1.8
            box(ax, COLX[st], y, CW, CH, st + ":" + h[st], face=face, edge=edge,
                tcol=tcol, fs=12, lw=lw, family=MONO)
        light(ax, 90, y + CH / 2, rail_ok)
        tag = "PASS" if rail_ok else "FAIL"
        note(ax, 90, y - 2.0, tag, color=PRIMARY if rail_ok else ORANGE,
             size=12, ha="center")

    if state == "online":
        note(ax, 6, 12,
             L("prediction 클래스는 같지만 vector hash가 다릅니다 -> 정합 FAIL",
               "prediction class matches, but vector hash differs -> parity FAIL"),
             color=ORANGE, size=14)
        note(ax, 6, 6, L("같은 클래스 != 같은 벡터", "same class != same vector"),
             color=ORANGE, size=15)
    else:
        note(ax, 6, 9,
             L("raw / vector / prediction 모두 승인본과 일치 -> PASS",
               "raw / vector / prediction all match approved -> PASS"),
             color=PRIMARY, size=14)

    save(fig, OUT, state)


if __name__ == "__main__":
    for s in ["train", "batch", "online"]:
        render(s)

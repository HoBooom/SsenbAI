#!/usr/bin/env python3
"""feature-lifecycle-cards — 이름이 아닌 생성/가용/변경 시점으로 피처를 판단 3상태.

상태: age / call-duration / accepted-offer.
prediction_time 고정 = before_call. 변하는 것: 선택 피처.
타임라인 마커: created / available_at / prediction_time(before_call).
verdict 배지: DEPLOYABLE(blue) / BLOCKED(orange).
 - age            : available before_call            -> DEPLOYABLE
 - call-duration  : available after_call (예측 이후)  -> BLOCKED
 - accepted-offer : available after_outcome (타깃 사본) -> BLOCKED
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en)의 두 번째 인자로 보존하며
VIZ_LANG=en으로 재실행하면 영어 자산이 나온다.
1280x720, 두 상태 동일 캔버스(고정 xlim/ylim), bbox_inches 미사용.
실행: .venv/bin/python feature-lifecycle-cards.py -> ../frames/feature-lifecycle-cards/{state}.webp
"""
from pathlib import Path

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L, use_korean_font  # noqa: E402

use_korean_font()
plt.rcParams["axes.unicode_minus"] = False

CANVAS = "#ffffff"
INK = "#37352f"
PRIMARY = "#2a6fdb"; PRIMARY_FILL = "#e3ecfb"
ORANGE = "#e07b16"; ORANGE_FILL = "#f8e8d4"
MUTED = "#787774"; FAINT = "#D3D1CB"

OUT = Path(__file__).resolve().parent.parent / "frames" / "feature-lifecycle-cards"

# 타임라인 고정 기준점 (x)
TL = {"created": 3.2, "before_call": 7.4, "after_call": 10.6, "after_outcome": 13.4}
TL_Y = 4.6

# 피처별: created x, available_at 기준점, verdict
FEAT = {
    "age": {
        "name": "age",
        "created": 2.6, "avail_at": "created",  # 항상 존재
        "avail_x": 2.6,
        "avail_label": L("가용 시점: before_call", "available: before_call"),
        "verdict": "DEPLOYABLE",
    },
    "call-duration": {
        "name": "call_duration",
        "created": 9.3, "avail_x": TL["after_call"],
        "avail_label": L("가용 시점: after_call", "available: after_call"),
        "verdict": "BLOCKED",
    },
    "accepted-offer": {
        "name": "accepted_offer",
        "created": 11.4, "avail_x": TL["after_outcome"],
        "avail_label": L("가용 시점: after_outcome  (타깃 복사)",
                         "available: after_outcome  (target copy)"),
        "verdict": "BLOCKED",
    },
}

VERDICT_LABEL = {
    "DEPLOYABLE": L("배포 가능", "DEPLOYABLE"),
    "BLOCKED": L("차단", "BLOCKED"),
}


def render(state):
    f = FEAT[state]
    deployable = f["verdict"] == "DEPLOYABLE"
    acc = PRIMARY if deployable else ORANGE
    acc_fill = PRIMARY_FILL if deployable else ORANGE_FILL

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.set_position([0, 0, 1, 1])

    # 카드 프레임 (각진)
    ax.add_patch(Rectangle((1.0, 1.4), 14.0, 6.0, facecolor=CANVAS,
                           edgecolor=INK, linewidth=2.8, joinstyle="miter", zorder=1))

    # 피처 이름
    ax.text(1.7, 6.7, L("특징:  ", "feature:  ") + f["name"], ha="left", va="center",
            fontsize=24, color=INK, fontweight="bold", zorder=3)

    # verdict 배지 (우상단)
    ax.add_patch(Rectangle((11.1, 6.15), 3.5, 1.05, facecolor=acc_fill,
                           edgecolor=acc, linewidth=2.8, joinstyle="miter", zorder=3))
    ax.text(12.85, 6.675, VERDICT_LABEL[f["verdict"]], ha="center", va="center",
            fontsize=18, color=acc, fontweight="bold", zorder=4)

    # 타임라인 축
    ax.plot([2.2, 14.0], [TL_Y, TL_Y], color=INK, linewidth=2.6, zorder=2)
    ax.add_patch(FancyArrowPatch((13.9, TL_Y), (14.3, TL_Y), arrowstyle="-|>",
                                 mutation_scale=18, color=INK, linewidth=2.6, zorder=2))
    ax.text(14.35, TL_Y + 0.28, L("시간", "time"), ha="right", va="bottom",
            fontsize=12, color=MUTED, fontweight="bold")

    # 기준 마커 눈금 + 라벨
    order = ["created", "before_call", "after_call", "after_outcome"]
    labels = {"created": L("생성", "created"), "before_call": "before_call",
              "after_call": "after_call", "after_outcome": "after_outcome"}
    for key in order:
        x = TL[key]
        ax.plot([x, x], [TL_Y - 0.18, TL_Y + 0.18], color=MUTED, linewidth=2.0, zorder=2)
        ax.text(x, TL_Y - 0.55, labels[key], ha="center", va="top",
                fontsize=12, color=MUTED, fontweight="bold")

    # prediction_time 게이트 (before_call, 고정)
    gx = TL["before_call"]
    ax.plot([gx, gx], [1.9, 6.0], color=INK, linewidth=2.6,
            linestyle=(0, (5, 3)), zorder=3)
    ax.text(gx, 6.05, "prediction_time = before_call", ha="center", va="bottom",
            fontsize=14, color=INK, fontweight="bold", zorder=3)

    # created 마커
    cxp = f["created"]
    ax.add_patch(Rectangle((cxp - 0.22, TL_Y + 0.55), 0.44, 0.44, facecolor=CANVAS,
                           edgecolor=INK, linewidth=2.4, joinstyle="miter", zorder=4))
    ax.text(cxp, TL_Y + 1.25, L("생성", "created"), ha="center", va="bottom",
            fontsize=12, color=INK, fontweight="bold", zorder=4)

    # available_at 마커 (다이아몬드) — 핵심
    ax_ = f["avail_x"]
    ay = TL_Y
    dia = plt.Polygon([[ax_, ay + 0.42], [ax_ + 0.42, ay], [ax_, ay - 0.42],
                       [ax_ - 0.42, ay]], closed=True, facecolor=acc_fill,
                      edgecolor=acc, linewidth=3.0, zorder=5)
    ax.add_patch(dia)
    ax.text(ax_, ay + 0.95, "available_at", ha="center", va="bottom",
            fontsize=14, color=acc, fontweight="bold", zorder=5)

    # 판정 근거 문구
    if deployable:
        reason = L("available_at  <=  prediction_time   ->   예측 시점에 사용 가능",
                   "available_at  <=  prediction_time   ->   usable at predict time")
    else:
        reason = L("available_at  >  prediction_time   ->   예측 시점에 알 수 없음",
                   "available_at  >  prediction_time   ->   not known at predict time")
    ax.text(8.0, 2.45, f["avail_label"], ha="center", va="center",
            fontsize=16, color=acc, fontweight="bold", zorder=3)
    ax.text(8.0, 1.85, reason, ha="center", va="center",
            fontsize=15, color=(acc if not deployable else PRIMARY), fontweight="bold",
            zorder=3)

    ax.text(8.0, 8.35, L("특징은 이름이 아니라 시점으로 판단합니다",
                         "judge a feature by its timing, not its name"),
            ha="center", va="center", fontsize=19, color=INK, fontweight="bold")

    ax.set_xlim(0, 16)
    ax.set_ylim(0, 9)
    ax.axis("off")

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", dpi=100, facecolor=CANVAS)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    for s in ["age", "call-duration", "accepted-offer"]:
        render(s)

#!/usr/bin/env python3
"""baseline-ladder — 3단 베이스라인 사다리 (section: baseline-models).

상태: dummy / rule / business.
세 베이스라인 레벨은 서로 다른 질문에 답한다: no-feature -> one-rule -> current ops.
Rung1 DUMMY(label dist only) / Rung2 RULE(1 known feature) / Rung3 BUSINESS(current ops).
활성 단은 PRIMARY로 강조하고 input·cost 캡션을 보인다. "candidate model" 마커는
각 단을 넘어서야 한다. 공통 캔버스, 강조 단만 변한다.

디자인: tools/viz/DESIGN.md — 각진·고대비·정사각·볼드·중앙정렬.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en)의 두 번째 인자로 보존하며
VIZ_LANG=en으로 재실행하면 영어 자산이 나온다.
16x9 데이터좌표 = 1280x720 고정.
실행: .venv/bin/python baseline-ladder.py → ../frames/baseline-ladder/{state}.webp
"""
from pathlib import Path

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrow

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L, use_korean_font  # noqa: E402

use_korean_font()
plt.rcParams["axes.unicode_minus"] = False

CANVAS = "#ffffff"
INK = "#37352f"
PRIMARY = "#2a6fdb"; PRIMARY_FILL = "#e3ecfb"
ORANGE = "#e07b16"; ORANGE_FILL = "#f8e8d4"
MUTED = "#787774"; FAINT = "#D3D1CB"

OUT = Path(__file__).resolve().parent.parent / "frames" / "baseline-ladder"

# 사다리 3단 (아래->위): index 0=dummy, 1=rule, 2=business
RUNGS = [
    dict(key="dummy",    title=L("Dummy", "DUMMY"),
         sub=L("라벨 분포만", "label dist only"),
         inp=L("입력: 없음", "input: none"), cost=L("비용: ~0", "cost: ~0")),
    dict(key="rule",     title=L("규칙", "RULE"),
         sub=L("알려진 특징 1개", "1 known feature"),
         inp=L("입력: 특징 1개", "input: 1 feature"),
         cost=L("비용: 낮음", "cost: low")),
    dict(key="business", title=L("현업 운영", "BUSINESS"),
         sub=L("현재 운영", "current ops"),
         inp=L("입력: 전체 파이프라인", "input: full pipeline"),
         cost=L("비용: 높음", "cost: high")),
]

# 사다리 기하
RAIL_L = 4.6
RAIL_R = 11.4
RUNG_Y = [1.5, 3.6, 5.7]     # 각 단 y (하->상)
RUNG_H = 1.2


def render(state):
    active = [r["key"] for r in RUNGS].index(state)
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 16); ax.set_ylim(0, 9); ax.axis("off")

    # 제목
    ax.text(8, 8.35, L("베이스라인 사다리", "baseline ladder"), ha="center", va="center",
            fontsize=25, color=INK, fontweight="bold")
    ax.text(8, 7.7, L("후보 모델은 어디까지 올라갔습니까?",
                      "how far up did the candidate model climb?"), ha="center",
            va="center", fontsize=14, color=MUTED, fontweight="bold")

    # 사다리 레일 두 개
    top = RUNG_Y[-1] + RUNG_H + 0.35
    bot = RUNG_Y[0] - 0.35
    for rx in (RAIL_L, RAIL_R):
        ax.plot([rx, rx], [bot, top], color=INK, lw=3.0, zorder=1,
                solid_capstyle="butt")

    # 각 단
    for i, r in enumerate(RUNGS):
        y = RUNG_Y[i]
        is_active = (i == active)
        if is_active:
            face, edge, tcol, lw = PRIMARY_FILL, PRIMARY, PRIMARY, 3.0
        else:
            face, edge, tcol, lw = CANVAS, FAINT, MUTED, 2.2
        ax.add_patch(Rectangle((RAIL_L, y), RAIL_R - RAIL_L, RUNG_H,
                               facecolor=face, edgecolor=edge, linewidth=lw,
                               zorder=2, joinstyle="miter"))
        ax.text(RAIL_L + 0.4, y + RUNG_H / 2 + 0.2, r["title"], ha="left",
                va="center", fontsize=21, color=tcol, fontweight="bold")
        ax.text(RAIL_L + 0.4, y + RUNG_H / 2 - 0.34, r["sub"], ha="left",
                va="center", fontsize=13, color=MUTED if is_active else FAINT,
                fontweight="bold")

        # 활성 단: input·cost 캡션(오른쪽)
        if is_active:
            ax.text(RAIL_R + 0.45, y + RUNG_H / 2 + 0.2, r["inp"], ha="left",
                    va="center", fontsize=15, color=INK, fontweight="bold")
            ax.text(RAIL_R + 0.45, y + RUNG_H / 2 - 0.34, r["cost"], ha="left",
                    va="center", fontsize=15, color=ORANGE, fontweight="bold")

    # candidate model 마커 — 활성 단을 넘어서야 함(활성 단 위쪽으로 화살표)
    my = RUNG_Y[active] + RUNG_H + 0.55
    mx = RAIL_L - 1.7
    ax.add_patch(Rectangle((mx - 1.55, my - 0.42), 1.75, 0.84, facecolor=ORANGE_FILL,
                           edgecolor=ORANGE, linewidth=2.6, zorder=3,
                           joinstyle="miter"))
    ax.text(mx - 0.67, my, L("후보 모델", "candidate"), ha="center", va="center",
            fontsize=12.5, color=ORANGE, fontweight="bold")
    # "must clear" 화살표: 마커 -> 활성 단 위로
    ax.add_patch(FancyArrow(mx + 0.25, my, 1.05, RUNG_Y[active] + RUNG_H + 0.35 - my,
                            width=0.02, head_width=0.24, head_length=0.28,
                            length_includes_head=True, color=ORANGE, zorder=3))
    ax.text(mx - 0.67, my + 0.72, L("반드시 넘어야 함", "must clear"), ha="center",
            va="bottom", fontsize=11.5, color=MUTED, fontweight="bold")

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", dpi=100, facecolor=CANVAS)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    for s in ["dummy", "rule", "business"]:
        render(s)

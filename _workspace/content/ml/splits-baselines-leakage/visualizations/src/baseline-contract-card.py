#!/usr/bin/env python3
"""baseline-contract-card — 베이스라인은 data/time/metric/version을 가진 실험 산출물.

상태: distance-rule / business-topk / leaky-rule.
필드 행: NAME / INPUT / RULE / APPLIED PERIOD / EXAMPLE / METRIC.
- distance-rule: 모든 필드 채움, PASS 뱃지.
- business-topk: 모든 필드 채움, PASS 뱃지.
- leaky-rule: APPLIED PERIOD 필드 비어있음 -> ORANGE "! cannot audit leakage" 경고박스.
적용시점 없는 규칙은 leakage 판정 불가.

디자인: tools/viz/DESIGN.md — 각진·고대비·정사각·볼드·중앙정렬.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en)의 두 번째 인자로 보존하며
VIZ_LANG=en으로 재실행하면 영어 자산이 나온다.
16x9 데이터좌표 = 1280x720 고정.
실행: .venv/bin/python baseline-contract-card.py → ../frames/baseline-contract-card/{state}.webp
"""
from pathlib import Path

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L, use_korean_font  # noqa: E402

use_korean_font()
plt.rcParams["axes.unicode_minus"] = False

CANVAS = "#ffffff"
INK = "#37352f"
PRIMARY = "#2a6fdb"; PRIMARY_FILL = "#e3ecfb"
ORANGE = "#e07b16"; ORANGE_FILL = "#f8e8d4"
MUTED = "#787774"; FAINT = "#D3D1CB"

OUT = Path(__file__).resolve().parent.parent / "frames" / "baseline-contract-card"

FIELDS = ["NAME", "INPUT", "RULE", "APPLIED PERIOD", "EXAMPLE", "METRIC"]

FIELD_LABEL = {
    "NAME": L("이름", "NAME"),
    "INPUT": L("입력", "INPUT"),
    "RULE": L("규칙", "RULE"),
    "APPLIED PERIOD": L("적용 기간", "APPLIED PERIOD"),
    "EXAMPLE": L("예시", "EXAMPLE"),
    "METRIC": L("지표", "METRIC"),
}

CARDS = {
    "distance-rule": {
        "NAME": "distance>=20km",
        "INPUT": "distance_km",
        "RULE": ">=20 -> late",
        "APPLIED PERIOD": "2024 Q1",
        "EXAMPLE": L("예측: late", "predict: late"),
        "METRIC": "acc 0.875, F1 0.857",
        "pass": True,
    },
    "business-topk": {
        "NAME": L("지난주 top-100", "last-week top-100"),
        "INPUT": L("직전 판매량", "prior sales"),
        "RULE": "top-100 -> restock",
        "APPLIED PERIOD": "2024 Q1",
        "EXAMPLE": L("예측: restock", "predict: restock"),
        "METRIC": "acc 0.810, F1 0.790",
        "pass": True,
    },
    "leaky-rule": {
        "NAME": L("같은 날 평균 규칙", "same-day avg rule"),
        "INPUT": L("당일 타깃 평균", "day mean target"),
        "RULE": L(">= 평균 -> pos", ">= mean -> pos"),
        "APPLIED PERIOD": "",          # 비어있음 -> 감사 불가
        "EXAMPLE": L("예측: pos", "predict: pos"),
        "METRIC": "acc 0.990 (?)",
        "pass": False,
    },
}

# 카드 기하
CARD_X = 2.6; CARD_W = 10.8
ROW_H = 0.82
TOP = 7.2              # 첫 필드행 상단
LABEL_W = 3.4         # 라벨 칸 폭


def render(state):
    c = CARDS[state]
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 16); ax.set_ylim(0, 9); ax.axis("off")

    ax.text(8, 8.4, L("베이스라인 계약 카드", "baseline contract card"), ha="center",
            va="center", fontsize=25, color=INK, fontweight="bold")
    ax.text(8, 7.75, L("베이스라인은 실험 산출물입니다",
                       "a baseline is an experiment artifact"), ha="center",
            va="center", fontsize=14, color=MUTED, fontweight="bold")

    n = len(FIELDS)
    card_h = n * ROW_H
    card_bottom = TOP - card_h
    # 카드 외곽
    ax.add_patch(Rectangle((CARD_X, card_bottom), CARD_W, card_h, facecolor=CANVAS,
                           edgecolor=INK, linewidth=3.0, zorder=2, joinstyle="miter"))

    leaky_empty = None
    for i, f in enumerate(FIELDS):
        y = TOP - (i + 1) * ROW_H
        val = c[f]
        is_empty = (val == "")
        # 라벨 칸 배경
        ax.add_patch(Rectangle((CARD_X, y), LABEL_W, ROW_H, facecolor="#F7F6F3",
                               edgecolor=INK, linewidth=1.6, zorder=3,
                               joinstyle="miter"))
        ax.text(CARD_X + 0.3, y + ROW_H / 2, FIELD_LABEL[f], ha="left", va="center",
                fontsize=14, color=MUTED, fontweight="bold")
        # 값 칸 경계
        ax.add_patch(Rectangle((CARD_X + LABEL_W, y), CARD_W - LABEL_W, ROW_H,
                               facecolor=ORANGE_FILL if is_empty else CANVAS,
                               edgecolor=ORANGE if is_empty else INK,
                               linewidth=2.8 if is_empty else 1.6, zorder=3,
                               joinstyle="miter"))
        if is_empty:
            ax.text(CARD_X + LABEL_W + 0.35, y + ROW_H / 2,
                    L("( 비어 있음 )", "( empty )"), ha="left",
                    va="center", fontsize=16, color=ORANGE, fontweight="bold",
                    style="italic")
            leaky_empty = y
        else:
            ax.text(CARD_X + LABEL_W + 0.35, y + ROW_H / 2, val, ha="left",
                    va="center", fontsize=16, color=INK, fontweight="bold")

    # 뱃지 / 경고
    if c["pass"]:
        ax.add_patch(Rectangle((10.6, 1.05), 2.8, 1.0, facecolor=PRIMARY_FILL,
                               edgecolor=PRIMARY, linewidth=2.8, zorder=3,
                               joinstyle="miter"))
        ax.text(12.0, 1.55, L("통과", "PASS"), ha="center", va="center", fontsize=22,
                color=PRIMARY, fontweight="bold")
        ax.text(8, 0.55, L("필수 필드가 모두 채워짐 -> 점검 가능",
                           "all required fields filled -> auditable"), ha="center",
                va="center", fontsize=13, color=MUTED, fontweight="bold")
    else:
        ax.add_patch(Rectangle((CARD_X, 0.5), CARD_W, 1.55, facecolor=ORANGE_FILL,
                               edgecolor=ORANGE, linewidth=3.0, zorder=3,
                               joinstyle="miter"))
        ax.text(CARD_X + 0.5, 1.5, "!", ha="center", va="center", fontsize=30,
                color=ORANGE, fontweight="bold")
        ax.text(CARD_X + 1.3, 1.55, L("누수를 점검할 수 없음", "cannot audit leakage"),
                ha="left", va="center",
                fontsize=20, color=ORANGE, fontweight="bold")
        ax.text(CARD_X + 1.3, 0.95, L("적용 기간이 없으면 누수를 판정할 수 없습니다",
                                      "no applied period -> leakage undecidable"),
                ha="left", va="center", fontsize=13.5, color=INK, fontweight="bold")

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", dpi=100, facecolor=CANVAS)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    for s in ["distance-rule", "business-topk", "leaky-rule"]:
        render(s)

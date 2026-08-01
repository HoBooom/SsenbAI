#!/usr/bin/env python3
"""dummy-three-strategies — Dummy 전략 3상태 프레임 (section: baseline-models).

상태: most-frequent / stratified / uniform.
공통 12행 입력(각 셀에 서로 다른 dummy feature 숫자)을 위에 두고, 아래 예측 리본 12셀을
그린다. Dummy는 feature를 무시하므로 "feature values change ->" 화살표가 있어도
most_frequent 예측 리본은 전부 majority(1)로 불변임을 보인다.

디자인: tools/viz/DESIGN.md — 각진(miter)·고대비 굵은 테두리·정사각 셀·볼드·중앙정렬.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en)의 두 번째 인자로 보존하며
VIZ_LANG=en으로 재실행하면 영어 자산이 나온다.
16x9 데이터좌표 = 1280x720 고정.
실행: .venv/bin/python dummy-three-strategies.py  → ../frames/dummy-three-strategies/{state}.webp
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "dummy-three-strategies"

# 고정: 12개 dummy feature 값(서로 다름) · 다수 클래스 target=1
FEATS = [12, 47, 8, 91, 33, 26, 54, 70, 19, 62, 45, 88]
N = 12

# 예측 리본(결정론 고정 패턴)
PRED = {
    "most-frequent": [1] * 12,
    "stratified":    [1, 1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1],
    "uniform":       [1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0],
}
LABEL = {
    "most-frequent": L("항상 다수 클래스(1)만 예측", "always predicts majority (1)"),
    "stratified":    L("학습 데이터 비율에 따른 무작위", "random by train ratio"),
    "uniform":       L("균등 무작위", "uniform random"),
}

# 12셀을 x=2..14 중앙배치(셀 폭 1.0)
X0 = 2.0
CW = 1.0
INPUT_Y = 6.1     # 입력행 하단 y
RIBBON_Y = 2.9    # 리본 하단 y
CH = 1.0          # 셀 높이


def cell(ax, x, y, w, h, val, face, edge, tcol, lw, fs=20):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=lw, zorder=2, joinstyle="miter"))
    if val is not None and val != "":
        ax.text(x + w / 2, y + h / 2, str(val), ha="center", va="center",
                fontsize=fs, color=tcol, fontweight="bold", zorder=3)


def render(state):
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 16); ax.set_ylim(0, 9); ax.axis("off")

    preds = PRED[state]

    # 제목
    ax.text(8, 8.35, L("Dummy는 특징을 무시합니다", "Dummy ignores features"),
            ha="center", va="center",
            fontsize=25, color=INK, fontweight="bold")

    # "feature values change ->" 화살표 (입력행 위)
    ax.text(X0 + 0.1, INPUT_Y + CH + 0.55, L("특징 값이 바뀝니다",
                                             "feature values change"), ha="left",
            va="center", fontsize=15, color=ORANGE, fontweight="bold")
    ax.add_patch(FancyArrow(X0 + 4.9, INPUT_Y + CH + 0.55, 2.0, 0.0, width=0.02,
                            head_width=0.22, head_length=0.35, length_includes_head=True,
                            color=ORANGE, zorder=3))

    # 입력행 라벨
    ax.text(X0 - 0.25, INPUT_Y + CH / 2, L("입력", "input"), ha="right", va="center",
            fontsize=14, color=MUTED, fontweight="bold")
    # 입력 12셀
    for i in range(N):
        x = X0 + i * CW
        cell(ax, x, INPUT_Y, CW, CH, FEATS[i], CANVAS, INK, INK, 2.4, fs=17)

    # 리본 라벨
    ax.text(X0 - 0.25, RIBBON_Y + CH / 2, L("예측", "pred"), ha="right", va="center",
            fontsize=14, color=MUTED, fontweight="bold")
    # 예측 리본 12셀
    for i in range(N):
        x = X0 + i * CW
        v = preds[i]
        if v == 1:
            face, edge, tcol, lw = PRIMARY_FILL, PRIMARY, PRIMARY, 2.8
        else:
            face, edge, tcol, lw = CANVAS, INK, INK, 2.4
        cell(ax, x, RIBBON_Y, CW, CH, v, face, edge, tcol, lw, fs=20)

    # 상태 라벨(리본 아래)
    ax.text(8, RIBBON_Y - 0.85, LABEL[state], ha="center", va="center",
            fontsize=20, color=PRIMARY, fontweight="bold")

    # most-frequent 강조: 불변 노트
    if state == "most-frequent":
        ax.text(8, 1.15, L("특징 값이 바뀌어도 리본은 그대로입니다",
                           "ribbon unaffected by feature values"),
                ha="center", va="center", fontsize=15, color=ORANGE,
                fontweight="bold")

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", dpi=100,
                facecolor=CANVAS)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    for s in ["most-frequent", "stratified", "uniform"]:
        render(s)

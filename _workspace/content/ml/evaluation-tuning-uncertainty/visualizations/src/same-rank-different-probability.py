#!/usr/bin/env python3
"""same-rank-different-probability (V11-28) — 같은 순위, 다른 확률 scale.

난점: ROC-AUC(순위)가 같아도 확률 값 자체는 과신·과소신될 수 있어 Brier가 달라진다.
표현: 동일 순위를 갖는 calibrated·overconfident 두 모델의 reliability curve를
      대각선(perfect) 대비로 그리고, bin별 mean score·observed rate 표를 제공한다.
출처: scikit-learn probability calibration guide. 고정 label 순위·bin 규칙.
결정론: 아래 bin 값은 하드코딩, RNG 없음.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en) 두 번째 인자로 보존.

실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python same-rank-different-probability.py
"""
from pathlib import Path

from tableframe import (CANVAS, FAINT, INK, MONO, MUTED, PRIMARY, PRIMARY_FILL,
                        SANS, L, Rectangle, canvas, note, save, table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "same-rank-different-probability"

# 고정 bin mean score (두 상태 공통) · 상태별 observed rate
MEAN = [0.10, 0.30, 0.50, 0.70, 0.90]
STATES = {
    "calibrated": dict(
        title=L("보정됨: 신뢰도 곡선(reliability curve)이 대각선에 붙습니다",
                "calibrated: reliability curve hugs the diagonal"),
        obs=[0.12, 0.28, 0.51, 0.69, 0.88],
        brier="0.09",
    ),
    "overconfident": dict(
        title=L("과신: 순위는 같은데 확률이 양 극단으로 밀립니다",
                "overconfident: same rank, probabilities pushed to extremes"),
        obs=[0.22, 0.34, 0.50, 0.66, 0.78],
        brier="0.17",
    ),
}

PX0, PX1 = 14.0, 52.0
PY0, PY1 = 20.0, 72.0


def PX(v):
    return PX0 + v * (PX1 - PX0)


def PY(v):
    return PY0 + v * (PY1 - PY0)


def render(state, cfg):
    fig, ax = canvas()
    title(ax, cfg["title"], y=93.0, size=17)
    note(ax, 50, 85.5, L("두 모델의 ROC-AUC는 동일하게 0.94입니다",
                          "ROC-AUC identical = 0.94 for both models"),
         color=MUTED, size=13, ha="center")

    # 축
    ax.plot([PX0, PX0], [PY0, PY1], color=INK, lw=2.0, zorder=3)
    ax.plot([PX0, PX1], [PY0, PY0], color=INK, lw=2.0, zorder=3)
    for t in [0.0, 0.5, 1.0]:
        ax.text(PX(t), PY0 - 3.0, "%.1f" % t, ha="center", va="center",
                fontsize=11.5, color=INK, fontfamily=MONO, zorder=3)
        ax.text(PX0 - 2.8, PY(t), "%.1f" % t, ha="center", va="center",
                fontsize=11.5, color=INK, fontfamily=MONO, zorder=3)
    note(ax, (PX0 + PX1) / 2, PY0 - 6.5, L("평균 예측 확률", "mean predicted prob"), color=MUTED,
         size=12, ha="center")
    ax.text(PX0 - 6.5, (PY0 + PY1) / 2, L("관측률", "observed"), ha="center", va="center",
            fontsize=12, color=MUTED, fontfamily=SANS, rotation=90, zorder=3)

    # 대각선 FAINT (perfect calibration)
    ax.plot([PX(0), PX(1)], [PY(0), PY(1)], color=FAINT, lw=2.6, zorder=2,
            linestyle="--")
    ax.text(PX(0.82), PY(0.92), L("완전 보정", "perfect"), ha="left", va="center", fontsize=11,
            color=MUTED, fontfamily=SANS, zorder=3)

    # curve — PRIMARY 사각 마커 + 연결선
    xs = [PX(m) for m in MEAN]
    ys = [PY(o) for o in cfg["obs"]]
    ax.plot(xs, ys, color=PRIMARY, lw=2.8, zorder=4)
    ax.scatter(xs, ys, marker="s", s=90, facecolor=PRIMARY_FILL,
               edgecolor=PRIMARY, linewidths=2.2, zorder=5)

    note(ax, PX0 + 1.0, PY1 + 2.0, "Brier = " + cfg["brier"], color=PRIMARY,
         size=14, ha="left")

    # 표
    header = ["bin", L("평균 score", "mean score"), L("관측률", "obs rate")]
    rows = [["b%d" % (i + 1), "%.2f" % MEAN[i], "%.2f" % cfg["obs"][i]]
            for i in range(5)]
    table(ax, 62.0, 74.0, header, rows, col_w=[7, 15, 12], row_h=6.2, fs=13,
          label=L("bin 5개 (순위 고정)", "5 bins (rank fixed)"))

    note(ax, 50, 5.0,
         L("순위는 같아도 확률 척도가 다르면 Brier가 달라집니다",
           "same ranking, different probability scale -> different Brier"),
         color=INK, size=14, ha="center")
    save(fig, OUT, state)


for name, cfg in STATES.items():
    render(name, cfg)

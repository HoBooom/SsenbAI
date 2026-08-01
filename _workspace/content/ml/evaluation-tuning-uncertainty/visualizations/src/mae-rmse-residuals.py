#!/usr/bin/env python3
"""mae-rmse-residuals (V11-5) — 같은 회귀 오차의 MAE vs RMSE.

난점: 큰 잔차 하나가 MAE와 RMSE에 다르게 반영된다는 점을 처음엔 놓친다.
표현: 네 배합의 actual/predicted MPa를 사각 막대로, 표에 |res|/res^2와 총합
      MAE·RMSE. one-large 상태에서 큰 잔차 배합을 ORANGE로 강조.
출처: UCI Concrete Compressive Strength (archive.ics.uci.edu/dataset/165).
결정론: actual·residual만 하드코딩, MAE/RMSE는 파이썬 산식으로 계산(RNG 없음).
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en) 두 번째 인자로 보존.

실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python mae-rmse-residuals.py
"""
import math
from pathlib import Path

from tableframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL,
                        PRIMARY, PRIMARY_FILL, L, Rectangle, canvas, note, save,
                        table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "mae-rmse-residuals"

ACTUAL = [40, 55, 30, 48]  # MPa (고정)

STATES = {
    "small-residuals": dict(res=[2, -3, 1, -2], big=None,
                            title=L("작은 잔차: 작은 오차 네 개 · MAE와 RMSE가 가깝습니다",
                                    "small-residuals: four small errors, MAE and RMSE close")),
    "one-large": dict(res=[2, -3, 1, -20], big=3,
                      title=L("큰 잔차 하나: RMSE가 MAE를 훌쩍 넘어 뛰어오릅니다",
                              "one-large: one big residual, RMSE jumps far past MAE")),
}


def render(state, cfg):
    fig, ax = canvas()
    res = cfg["res"]
    big = cfg["big"]
    pred = [ACTUAL[i] + res[i] for i in range(4)]
    absr = [abs(r) for r in res]
    sq = [r * r for r in res]
    mae = sum(absr) / len(absr)
    rmse = math.sqrt(sum(sq) / len(sq))

    title(ax, cfg["title"], y=93.0, size=17)
    note(ax, 50, 85.5, L("고정: 실측 MPa = [40, 55, 30, 48] · 잔차 = pred - actual",
                          "fixed: actual MPa = [40, 55, 30, 48]; residual = pred - actual"),
         color=MUTED, size=12.5, ha="center")

    # 막대: 배합별 actual / predicted 사각 막대 (왼쪽 영역 x 8..50)
    base_y = 24.0
    top_y = 74.0
    scale = (top_y - base_y - 4) / 60.0  # 값 0..60 MPa 매핑
    gx0 = 8.0
    group = 10.0
    bw = 3.8
    ax.plot([gx0 - 2, gx0 - 2], [base_y, top_y], color=INK, lw=2.0, zorder=2)
    ax.plot([gx0 - 2, gx0 + 4 * group - 1], [base_y, base_y], color=INK, lw=2.0,
            zorder=2)
    note(ax, gx0 - 4.5, (base_y + top_y) / 2, "MPa", color=MUTED, size=12, ha="center")
    for i in range(4):
        cx = gx0 + i * group
        big_here = big == i
        # actual 막대(중립)
        ha = ACTUAL[i] * scale
        ax.add_patch(Rectangle((cx, base_y), bw, ha, facecolor=CANVAS, edgecolor=INK,
                               linewidth=2.2, zorder=3, joinstyle="miter"))
        # predicted 막대(PRIMARY, 큰 잔차면 ORANGE)
        hp = pred[i] * scale
        pface = ORANGE_FILL if big_here else PRIMARY_FILL
        pedge = ORANGE if big_here else PRIMARY
        ax.add_patch(Rectangle((cx + bw + 0.8, base_y), bw, hp, facecolor=pface,
                               edgecolor=pedge, linewidth=2.6 if big_here else 2.2,
                               zorder=3, joinstyle="miter"))
        ax.text(cx + bw + 0.4, base_y - 3.2, "m%d" % (i + 1), ha="center", va="center",
                fontsize=12.5, color=ORANGE if big_here else INK,
                fontfamily=MONO, fontweight="bold", zorder=4)
    # 범례
    note(ax, gx0, top_y + 2.5, L("왼쪽 = 실측", "left = actual"), color=INK, size=11,
         ha="left")
    note(ax, gx0 + 18, top_y + 2.5, L("오른쪽 = 예측", "right = predicted"),
         color=PRIMARY, size=11,
         ha="left")

    # 표 (오른쪽 영역 x 54..98)
    header = [L("배합", "mix"), "actual", "pred", "|res|", "res^2"]
    rows = [["m%d" % (i + 1), str(ACTUAL[i]), str(pred[i]), str(absr[i]), str(sq[i])]
            for i in range(4)]
    style = {}
    if big is not None:
        for c in range(5):
            style[(big, c)] = (ORANGE_FILL, ORANGE, ORANGE, "bold")
    table(ax, 54.0, 74.0, header, rows, col_w=[7, 11, 9, 8, 9], row_h=5.6, fs=12.5,
          cell_style=style, label=L("배합별 잔차 기여", "per-mix residual contributions"))
    note(ax, 54, 32.0, "MAE  = %.3f" % mae, color=INK, size=15, ha="left")
    note(ax, 54, 26.0, "RMSE = %.3f" % rmse, color=PRIMARY, size=15, ha="left")

    note(ax, 50, 5.0, L("큰 잔차 하나는 MAE보다 RMSE를 훨씬 크게 움직입니다",
                        "one big residual moves RMSE far more than MAE"),
         color=INK, size=14, ha="center")
    save(fig, OUT, state)


for name, cfg in STATES.items():
    render(name, cfg)

#!/usr/bin/env python3
"""coverage-width-shift (V11-33) — coverage-width 절충과 분포 이동.

난점: 구간을 넓히면 coverage는 쉽게 오르고, calibration 범위 밖에서는 같은 alpha라도
      coverage가 무너질 수 있다는 점이 한 장에서 안 보인다.
표현: 예측 구간 ribbon 위에 test 점을 in(PRIMARY)·out(ORANGE)으로 표시하고,
      nominal·wider-alpha·shifted-slice 상태를 전환한다. slice별 표를 제공한다.
출처: UCI Concrete(archive.ics.uci.edu/dataset/165). 고정 synthetic fixture·split.
결정론: coverage 0.90/0.95/0.72, width 118/150/118 등 하드코딩. RNG 없음.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en) 두 번째 인자로 보존.

실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python coverage-width-shift.py
"""
from pathlib import Path

from tableframe import (CANVAS, FAINT, INK, MUTED, ORANGE, PRIMARY,
                        PRIMARY_FILL, SANS, L, Rectangle, canvas, note, save,
                        table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "coverage-width-shift"

# 예측선 yhat(x) = 30 + 5*x (data 단위) ; plot x 0..12
# calibration 범위 = x in [1, 8]
CAL_LO, CAL_HI = 1.0, 8.0

# 각 상태: halfwidth(data), 점 목록 (x, resid), 표 값
STATES = {
    "nominal": dict(
        title=L("기본 alpha: alpha=0.10, 범위 안의 점, coverage ~0.90",
                "nominal: alpha=0.10, in-range points, coverage ~0.90"),
        hw=59.0, xr=(1.0, 8.0), n=20, n_out=2,
        cov="0.90", width="118", viol="0",
    ),
    "wider-alpha": dict(
        title=L("alpha 확대: alpha=0.05, 더 넓은 구간, 더 높은 coverage",
                "wider-alpha: alpha=0.05, wider interval, higher coverage"),
        hw=75.0, xr=(1.0, 8.0), n=20, n_out=1,
        cov="0.95", width="150", viol="0",
    ),
    "shifted-slice": dict(
        title=L("이동한 slice: 보정 범위 밖의 입력, coverage 하락",
                "shifted-slice: inputs outside calibration range, coverage drops"),
        hw=59.0, xr=(8.5, 11.5), n=25, n_out=7,
        cov="0.72", width="118", viol="25",
    ),
}

# plot 매핑: x 0..12 -> canvas ; y(data) 범위는 ribbon·점이 다 들어오도록 넉넉히.
PX0, PX1 = 10.0, 56.0
PY0, PY1 = 22.0, 74.0
XD0, XD1 = 0.0, 12.0
YD0, YD1 = -70.0, 180.0


def PX(xd):
    return PX0 + (xd - XD0) / (XD1 - XD0) * (PX1 - PX0)


def PY(yd):
    return PY0 + (yd - YD0) / (YD1 - YD0) * (PY1 - PY0)


def yhat(xd):
    return 30.0 + 5.0 * xd


def points(cfg):
    """결정론적 점 생성: n개 중 첫 (n-n_out)개는 band 안, 나머지는 밖."""
    x0, x1 = cfg["xr"]
    n, n_out = cfg["n"], cfg["n_out"]
    hw = cfg["hw"]
    pts = []
    for i in range(n):
        xd = x0 + (x1 - x0) * i / (n - 1)
        inside = i < (n - n_out)
        sign = 1 if (i % 2 == 0) else -1
        if inside:
            frac = 0.30 + 0.55 * ((i * 7) % 5) / 4.0   # 0.30..0.85, 결정론
            resid = sign * hw * frac
        else:
            resid = sign * hw * 1.25
        yd = yhat(xd) + resid
        pts.append((xd, yd, inside))
    return pts


def render(state, cfg):
    fig, ax = canvas()
    title(ax, cfg["title"], y=93.0, size=16.5)
    note(ax, 50, 85.5,
         L("띠 = 예측 구간 · 파랑 = 구간이 덮음 · 주황 = 덮지 못함",
           "ribbon = prediction interval ; blue = covered ; orange = not covered"),
         color=MUTED, size=12, ha="center")

    # 축
    ax.plot([PX0, PX0], [PY0, PY1], color=INK, lw=2.0, zorder=3)
    ax.plot([PX0, PX1], [PY0, PY0], color=INK, lw=2.0, zorder=3)
    note(ax, (PX0 + PX1) / 2, PY0 - 4.0, L("입력 x", "input x"), color=MUTED, size=12,
         ha="center")
    ax.text(PX0 - 3.2, (PY0 + PY1) / 2, "y", ha="center", va="center",
            fontsize=12, color=MUTED, fontfamily=SANS, rotation=0, zorder=3)

    # calibration 범위 음영 (x in [1,8])
    ax.add_patch(Rectangle((PX(CAL_LO), PY0), PX(CAL_HI) - PX(CAL_LO), PY1 - PY0,
                           facecolor="#f2f4f7", edgecolor="none", zorder=1))
    ax.text((PX(CAL_LO) + PX(CAL_HI)) / 2, PY1 - 2.5, L("보정 범위", "calibration range"),
            ha="center", va="center", fontsize=11, color=MUTED,
            fontfamily=SANS, zorder=2)

    # ribbon (예측 구간) — 예측선 +/- hw
    hw = cfg["hw"]
    xs_line = [XD0, XD1]
    yc = [yhat(x) for x in xs_line]
    yu = [yhat(x) + hw for x in xs_line]
    yl = [yhat(x) - hw for x in xs_line]
    ax.fill_between([PX(x) for x in xs_line], [PY(v) for v in yl],
                    [PY(v) for v in yu], facecolor=PRIMARY_FILL, alpha=0.55,
                    zorder=1)
    ax.plot([PX(x) for x in xs_line], [PY(v) for v in yc], color=PRIMARY, lw=2.4,
            zorder=3)
    ax.plot([PX(x) for x in xs_line], [PY(v) for v in yu], color=PRIMARY, lw=1.6,
            linestyle="--", zorder=3)
    ax.plot([PX(x) for x in xs_line], [PY(v) for v in yl], color=PRIMARY, lw=1.6,
            linestyle="--", zorder=3)

    # test 점
    for (xd, yd, inside) in points(cfg):
        col_f = PRIMARY_FILL if inside else ORANGE_FILL_local()
        col_e = PRIMARY if inside else ORANGE
        ax.scatter([PX(xd)], [PY(yd)], marker="s", s=52, facecolor=col_f,
                   edgecolor=col_e, linewidths=1.8, zorder=5)

    # 표
    header = ["slice", "n", "coverage", L("폭", "width"), L("위반", "viol")]
    rows = [
        [L("기본", "nominal"), "20", "0.90", "118", "0"],
        [L("alpha↑", "wider-a"), "20", "0.95", "150", "0"],
        [L("이동", "shifted"), "25", "0.72", "118", "25"],
    ]
    ridx = {"nominal": 0, "wider-alpha": 1, "shifted-slice": 2}[state]
    hl = (ORANGE_FILL_local(), ORANGE, ORANGE, "bold") if state == "shifted-slice" \
        else (PRIMARY_FILL, PRIMARY, PRIMARY, "bold")
    style = {}
    for cc in range(5):
        style[(ridx, cc)] = hl
    table(ax, 60.0, 70.0, header, rows, col_w=[10, 5, 10, 7, 7], row_h=6.4,
          fs=11, cell_style=style, label=L("slice별 coverage / 폭", "slice coverage / width"))

    note(ax, 62.0, 30.0, "alpha=0.05" if state == "wider-alpha" else "alpha=0.10",
         color=INK, size=12.5, ha="left")

    note(ax, 50, 5.0,
         L("보정 범위를 벗어나면 coverage가 무너질 수 있습니다",
           "coverage can collapse outside the calibration range"),
         color=INK, size=14, ha="center")
    save(fig, OUT, state)


def ORANGE_FILL_local():
    return "#fce4cf"


for name, cfg in STATES.items():
    render(name, cfg)

#!/usr/bin/env python3
"""mass-distribution-groups — 전체 분포에서 멀어 보이던 값이 집단 안에서는 평범하다
(섹션 distribution-and-frequency).

난점: 평균과 중앙값이 벌어졌다는 사실만으로는 원인을 알 수 없고, 5700g처럼 큰 값이 오류인지
      다른 집단인지 구분되지 않는다. 이상치 규칙 하나로 판단을 끝내는 오독이 여기서 생긴다.
표현: 12개 몸무게를 한 수평축에 점으로 놓은 뒤(전체), 같은 점을 종별 세 줄로 분해한다.
      전체 평균/중앙값 선과 종별 중앙값 마커를 함께 두어 "섞임"이 눈으로 보이게 한다.

상태: overall(한 줄 위의 12개 값) / by-species(같은 값을 세 줄로 분해).

원본 데이터: 노트북 셀 nb-s5-build의 body_mass_g 12개와 nb-s5-describe / nb-s5-groups 실측값.
실행: tools/viz/.venv/bin/python mass-distribution-groups.py
"""
from tableframe import (CANVAS, FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL,
                        PRIMARY, PRIMARY_FILL, Path, Rectangle, canvas, note,
                        save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "mass-distribution-groups"

GROUPS = {
    "Adelie": [3750, 3800, 3450, 3650],
    "Chinstrap": [3500, 3900, 3650, 3525],
    "Gentoo": [4500, 5700, 4450, 5700],
}
MEDIANS = {"Adelie": 3700.0, "Chinstrap": 3587.5, "Gentoo": 5100.0}
ALL = [v for vs in GROUPS.values() for v in vs]
MEAN, MEDIAN = 4131.25, 3775.0

LO, HI = 3300, 5900
XL, XR = 12.0, 92.0


def sx(value):
    return XL + (value - LO) / (HI - LO) * (XR - XL)


def axis(ax, y, label=None, tick_above=False):
    ax.plot([XL, XR], [y, y], color=INK, linewidth=2.6, zorder=2,
            solid_capstyle="butt")
    side = 1 if tick_above else -1
    for tick in (3500, 4000, 4500, 5000, 5500):
        x = sx(tick)
        ax.plot([x, x], [y, y + side * 1.2], color=MUTED, linewidth=1.8, zorder=2)
        ax.text(x, y + side * 4.2, str(tick), ha="center", va="center",
                fontsize=12, color=MUTED, fontfamily=MONO, zorder=4)
    if label:
        ax.text(XL - 2.0, y + 3.0, label, ha="left", va="center", fontsize=13.5,
                color=INK, fontfamily=MONO, fontweight="bold", zorder=4)


DOT_W, DOT_H = 1.5, 2.7                    # 1280x720 캔버스에서 대략 정사각


def dot(ax, value, y, color, fill):
    ax.add_patch(Rectangle((sx(value) - DOT_W / 2, y - DOT_H / 2), DOT_W, DOT_H,
                           facecolor=fill, edgecolor=color, linewidth=2.4,
                           zorder=3, joinstyle="miter"))


def stack(ax, values, y, color, fill):
    """같은 값이 겹쳐 한 점으로 보이지 않게 중복분을 위로 쌓는다."""
    seen = {}
    for v in values:
        k = seen.get(v, 0)
        seen[v] = k + 1
        dot(ax, v, y + k * 3.2, color, fill)


def vline(ax, value, y0, y1, color, label):
    x = sx(value)
    ax.plot([x, x], [y0, y1], color=color, linewidth=3.0, zorder=2)
    ax.text(x, y1 + 3.0, label, ha="center", va="center", fontsize=13,
            color=color, fontfamily=MONO, fontweight="bold", zorder=5)


def draw(state):
    fig, ax = canvas()

    if state == "overall":
        title(ax, "body_mass_g  —  all 12 values on one axis")
        y = 42.0
        axis(ax, y, "all rows")
        stack(ax, ALL, y + 6.0, PRIMARY, PRIMARY_FILL)
        vline(ax, MEDIAN, y, y + 22.0, INK, "median 3775")
        vline(ax, MEAN, y, y + 30.0, ORANGE, "mean 4131.25")
        note(ax, XL - 2.0, 26.0,
             "mean sits above the median  ->  a long right tail pulls it up",
             color=INK, size=14.5)
        note(ax, XL - 2.0, 20.0,
             "IQR bounds 2353.125 .. 5728.125  ->  0 rows outside",
             color=MUTED, size=14)
        note(ax, XL - 2.0, 14.0,
             "no rule flags 5700, and no rule explains it either",
             color=MUTED, size=14)
        save(fig, OUT, state)
        return

    title(ax, "same 12 values, split by species")
    tops = {"Adelie": 66.0, "Chinstrap": 46.0, "Gentoo": 28.0}
    for name, values in GROUPS.items():
        y = tops[name]
        ax.plot([XL, XR], [y, y], color=FAINT, linewidth=2.0, zorder=1)
        colour = ORANGE if name == "Gentoo" else PRIMARY
        fill = ORANGE_FILL if name == "Gentoo" else PRIMARY_FILL
        stack(ax, values, y, colour, fill)
        ax.text(XL - 2.0, y + 7.5, f"{name}  n=4  median {MEDIANS[name]:.1f}",
                ha="left", va="center", fontsize=13.5, color=colour,
                fontfamily=MONO, fontweight="bold", zorder=4)
        mx = sx(MEDIANS[name])
        ax.plot([mx, mx], [y - 4.0, y + 4.0], color=colour, linewidth=3.0,
                zorder=4)

    axis(ax, 17.0, tick_above=True)
    mx = sx(MEDIAN)
    ax.plot([mx, mx], [17.0, 70.0], color=INK, linewidth=2.0, zorder=1,
            linestyle=(0, (4, 3)))
    ax.text(mx, 78.0, "overall median 3775", ha="center", va="center",
            fontsize=13, color=INK, fontfamily=MONO, fontweight="bold", zorder=5)

    note(ax, XL - 2.0, 9.5,
         "5700 is not far from its own group  ->  Gentoo is simply heavier",
         color=INK, size=14.5)
    note(ax, XL - 2.0, 4.0,
         "one overall median hides three centres",
         color=MUTED, size=14)
    save(fig, OUT, state)


for s in ("overall", "by-species"):
    draw(s)

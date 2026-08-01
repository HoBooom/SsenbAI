#!/usr/bin/env python3
"""calibration-drift-timeline (V11-31) — calibration drift 타임라인.

난점: label이 30일 지연되는 동안 최근 cohort의 실제 calibration은 알 수 없고,
      score drift만 조기 신호로 쓸 수 있다는 시점 차이가 보이지 않는다.
표현: 월 축 위에 mature-label 월은 PRIMARY(Brier 표시), 최근 immature 월은
      FAINT/hatch("label not mature")로 그린다. stable vs drifted를 전환한다.
출처: calibration 정의와 dataset shift 일반 원칙. cutoff=2026-07-24, 30일 horizon.
결정론: 월별 requests·mature labels·Brier 하드코딩, RNG 없음.

실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python calibration-drift-timeline.py
"""
from pathlib import Path

from tableframe import (CANVAS, FAINT, INK, L, MONO, MUTED, ORANGE, PRIMARY,
                        PRIMARY_FILL, Rectangle, SANS, canvas, note, save,
                        table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "calibration-drift-timeline"

MONTHS = ["Feb", "Mar", "Apr", "May", "Jun", "Jul"]
# 최근 2개월(Jun, Jul)은 label 미성숙
MATURE = [True, True, True, True, False, False]

# 각 상태: 월별 (requests, mature_labels, brier or None)
STATES = {
    "stable": dict(
        title=L("안정: label이 성숙한 달의 Brier는 알 수 있고 꾸준합니다",
                "stable: mature-month Brier is known and steady"),
        alert=False,
        data=[
            (5200, 5200, 0.101),
            (5400, 5400, 0.104),
            (5300, 5300, 0.102),
            (5500, 5500, 0.105),
            (5600, 1800, None),
            (5100, 0, None),
        ],
        drift=L("score drift: 없음", "score drift: none"),
    ),
    "drifted": dict(
        title=L("drift: score는 움직이는데 최근 보정(calibration)은 알 수 없습니다",
                "drifted: score shifts, but recent calibration is unknown"),
        alert=True,
        data=[
            (5200, 5200, 0.101),
            (5400, 5400, 0.103),
            (5300, 5300, 0.108),
            (5500, 5500, 0.121),
            (5900, 1800, None),
            (6100, 0, None),
        ],
        drift=L("score drift: Jun-Jul 경보", "score drift: ALERT on Jun-Jul"),
    ),
}

AX_Y = 50.0     # 타임라인 기준선
BAR_W = 11.0
XS = [6.0, 21.0, 36.0, 51.0, 66.0, 81.0]
BAR_TOP = 74.0


def render(state, cfg):
    fig, ax = canvas()
    title(ax, cfg["title"], y=93.0, size=17)
    note(ax, 50, 86.0,
         L("요청 시각 -> score 모니터 -> 30일 label 성숙 -> 월별 신뢰도 곡선",
           "request time -> score monitor -> 30-day label maturity -> monthly reliability"),
         color=MUTED, size=12, ha="center")
    note(ax, 50, 81.0,
         L("label 성숙 기준일 = 2026-07-24 (30일 지평)",
           "label maturity cutoff = 2026-07-24 (30-day horizon)"),
         color=MUTED, size=11.5, ha="center")

    # 기준선(월 축)
    ax.plot([3.0, 95.0], [AX_Y, AX_Y], color=INK, lw=2.0, zorder=3)

    for i, m in enumerate(MONTHS):
        req, mat, brier = cfg["data"][i]
        cx = XS[i]
        mature = MATURE[i]
        if mature:
            # PRIMARY 막대, Brier 표시
            h = (BAR_TOP - AX_Y) * (brier / 0.13)
            ax.add_patch(Rectangle((cx, AX_Y), BAR_W, h, facecolor=PRIMARY_FILL,
                                   edgecolor=PRIMARY, linewidth=2.4, zorder=2,
                                   joinstyle="miter"))
            ax.text(cx + BAR_W / 2, AX_Y + h + 2.6, "Brier\n%.3f" % brier,
                    ha="center", va="center", fontsize=11.5, color=PRIMARY,
                    fontfamily=MONO, fontweight="bold", zorder=4)
        else:
            # FAINT hatched, label not mature
            h = (BAR_TOP - AX_Y) * 0.72
            ax.add_patch(Rectangle((cx, AX_Y), BAR_W, h, facecolor=CANVAS,
                                   edgecolor=FAINT, linewidth=2.2, zorder=2,
                                   joinstyle="miter", hatch="////"))
            ax.text(cx + BAR_W / 2, AX_Y + h / 2,
                    L("label이\n아직\n미성숙", "label\nnot\nmature"),
                    ha="center", va="center", fontsize=10.5, color=MUTED,
                    fontfamily=SANS, fontweight="bold", zorder=4)
        # 월 라벨
        ax.text(cx + BAR_W / 2, AX_Y - 3.4, m, ha="center", va="center",
                fontsize=12.5, color=INK, fontfamily=MONO,
                fontweight="bold", zorder=4)

    # cutoff 표시 (Jun/Jul 사이 아님 — 최근 경계)
    note(ax, 50, AX_Y - 8.0,
         L("label 성숙 기준일 = 2026-07-24 (30일 지평)",
           "label maturity cutoff = 2026-07-24 (30-day horizon)"),
         color=MUTED, size=11.5, ha="center")

    # 표
    header = [L("월", "month"), L("요청", "requests"), L("성숙", "mature"),
              "Brier", L("상태", "status")]
    rows = []
    style = {}
    for i, m in enumerate(MONTHS):
        req, mat, brier = cfg["data"][i]
        bstr = "%.3f" % brier if brier is not None else "--"
        st = L("성숙", "mature") if MATURE[i] else L("미성숙", "immature")
        rows.append([m, str(req), str(mat), bstr, st])
        if not MATURE[i]:
            for cc in range(5):
                style[(i, cc)] = (CANVAS, FAINT, MUTED, "normal")
    table(ax, 20.0, 36.0, header, rows, col_w=[9, 13, 10, 10, 12], row_h=3.8,
          fs=11.5, cell_style=style, label=cfg["drift"],
          label_color=ORANGE if cfg["alert"] else MUTED)

    note(ax, 50, 4.5,
         L("label이 성숙하기 전까지 최근 보정은 알 수 없습니다 — score drift를 조기 신호로",
           "recent calibration is unknown until labels mature; use score drift early"),
         color=INK, size=13.5, ha="center")
    save(fig, OUT, state)


for name, cfg in STATES.items():
    render(name, cfg)

#!/usr/bin/env python3
"""data-role-partition (V11-30) — 데이터 역할 분리 파이프.

난점: base fit·parameter 선택·확률 보정·threshold·test가 어떤 partition을 읽고
      쓸 수 있는지 헷갈리고, test/calibration을 upstream 선택에 재사용하기 쉽다.
표현: 5개 partition 상자를 그리고, 선택한 stage가 접근 허용된 partition은 PRIMARY,
      금지된 partition은 FAINT + X로 표시. 우측에 권한 manifest 표를 제공한다.
출처: scikit-learn CalibratedClassifierCV documentation. split manifest 고정.
결정론: 접근 manifest·강조 규칙 하드코딩, RNG 없음.

실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python data-role-partition.py
"""
from pathlib import Path

from tableframe import (CANVAS, FAINT, INK, MUTED, PRIMARY, PRIMARY_FILL,
                        Rectangle, box, canvas, note, save, table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "data-role-partition"

# 5개 partition (고정 순서) — 화면 라벨
PARTS = ["base-fit", "param-select", "calibration", "threshold", "test"]

# 고정 접근 manifest: partition -> (fit, select, report)
MANIFEST = {
    "base-fit":     ("yes", "no", "no"),
    "param-select": ("no", "yes", "no"),
    "calibration":  ("yes", "no", "no"),
    "threshold":    ("no", "yes", "no"),
    "test":         ("no", "no", "yes"),
}

# 각 stage가 이번에 접근 허용된 partition
STATES = {
    "base-fit": dict(
        title="stage = base-fit: reads only the base-fit partition",
        allow={"base-fit"}),
    "calibration": dict(
        title="stage = calibration: reads only the calibration partition",
        allow={"calibration"}),
    "test": dict(
        title="stage = test: reads only the test partition (report only)",
        allow={"test"}),
}

BX_W, BX_H = 15.0, 16.0
BX_Y = 54.0
XS = [4.0, 22.0, 40.0, 58.0, 76.0]


def render(state, cfg):
    fig, ax = canvas()
    title(ax, cfg["title"], y=93.0, size=17)
    note(ax, 50, 85.5,
         "open = allowed to read/write this stage ; faint X = forbidden access",
         color=MUTED, size=12.5, ha="center")

    for i, p in enumerate(PARTS):
        allowed = p in cfg["allow"]
        face = PRIMARY_FILL if allowed else CANVAS
        edge = PRIMARY if allowed else FAINT
        tcol = PRIMARY if allowed else MUTED
        box(ax, XS[i], BX_Y, BX_W, BX_H, p, face=face, edge=edge, tcol=tcol,
            fs=12.5)
        cap = "OPEN" if allowed else "forbidden"
        note(ax, XS[i] + BX_W / 2, BX_Y - 3.4, cap,
             color=PRIMARY if allowed else MUTED, size=11, ha="center")
        if not allowed:
            # X 표시
            ax.plot([XS[i] + 2, XS[i] + BX_W - 2], [BX_Y + 2, BX_Y + BX_H - 2],
                    color=FAINT, lw=2.6, zorder=4)
            ax.plot([XS[i] + 2, XS[i] + BX_W - 2], [BX_Y + BX_H - 2, BX_Y + 2],
                    color=FAINT, lw=2.6, zorder=4)

    # 권한 manifest 표
    header = ["partition", "fit?", "select?", "report?"]
    rows = []
    style = {}
    for i, p in enumerate(PARTS):
        f, s, r = MANIFEST[p]
        rows.append([p, f, s, r])
        if p in cfg["allow"]:
            for cc in range(4):
                style[(i, cc)] = (PRIMARY_FILL, PRIMARY, PRIMARY, "bold")
    table(ax, 22.0, 44.0, header, rows, col_w=[22, 10, 12, 12], row_h=4.8,
          fs=12.5, cell_style=style, label="fixed access manifest")

    note(ax, 50, 5.0,
         "test and calibration are never used for upstream model selection",
         color=INK, size=14, ha="center")
    save(fig, OUT, state)


for name, cfg in STATES.items():
    render(name, cfg)

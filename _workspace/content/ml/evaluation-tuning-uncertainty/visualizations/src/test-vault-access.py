#!/usr/bin/env python3
"""test-vault-access (V11-27) — test 금고와 접근 로그.

난점: tuning·calibration·threshold 선택과 최종 test 평가의 데이터 역할이 섞이면
      test가 더 이상 잠긴 최종 평가가 아니게 된다.
표현: train / inner-val / outer-val / calibration / decision-val / locked-test 6개
      금고. 작업 유형(tuning/calibration/final-report)에 따라 열리는 partition만
      PRIMARY, 나머지는 FAINT. test는 마지막 report에만 열린다.
출처: 일반적인 nested model selection 원칙. access 정책 하드코딩.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en) 두 번째 인자로 보존.

실행: /Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python test-vault-access.py
"""
from pathlib import Path

from matplotlib.patches import Rectangle

from tableframe import (FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                        PRIMARY_FILL, SANS, L, canvas, note, save, table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "test-vault-access"

PARTS = ["train", "inner-val", "outer-val", "calibration", "decision-val",
         "locked-test"]

# 상태별 (fit, select, report) — 'y' 또는 '-'
ACCESS = {
    "tuning": {
        "train": ("y", "-", "-"), "inner-val": ("-", "y", "-"),
        "outer-val": ("-", "y", "-"), "calibration": ("-", "-", "-"),
        "decision-val": ("-", "-", "-"), "locked-test": ("-", "-", "-"),
    },
    "calibration": {
        "train": ("-", "-", "-"), "inner-val": ("-", "-", "-"),
        "outer-val": ("-", "-", "-"), "calibration": ("y", "-", "-"),
        "decision-val": ("-", "y", "-"), "locked-test": ("-", "-", "-"),
    },
    "final-report": {
        "train": ("-", "-", "-"), "inner-val": ("-", "-", "-"),
        "outer-val": ("-", "-", "-"), "calibration": ("-", "-", "-"),
        "decision-val": ("-", "-", "-"), "locked-test": ("-", "-", "y"),
    },
}

STATE_SUB = {
    "tuning": L("train / inner-val / outer-val 에서 fit + 선택만 열림 · test 봉인",
                "fit + select open on train / inner-val / outer-val; test LOCKED"),
    "calibration": L("보정용·threshold용 데이터만 열림 · test 봉인",
                     "calibration + threshold partitions open; test LOCKED"),
    "final-report": L("모델 + threshold 봉인 후, test는 보고에만 열림",
                      "test opens for report only, after model + threshold locked"),
}

# 상태 이름의 한국어 표기(index.json 상태 라벨과 동일)
STATE_NAME = {
    "tuning": L("튜닝", "tuning"),
    "calibration": L("보정", "calibration"),
    "final-report": L("최종 보고", "final-report"),
}

# 작업 유형 라벨(표·상자 안 배지)
OP_NAME = {"fit": "fit", "select": L("선택", "select"), "report": L("보고", "report")}

# 6 partition 박스 배치(2행 x 3열)
POS = {
    "train": (8, 62), "inner-val": (38, 62), "outer-val": (68, 62),
    "calibration": (8, 44), "decision-val": (38, 44), "locked-test": (68, 44),
}
BW, BH = 24.0, 12.0


def render(state):
    acc = ACCESS[state]
    fig, ax = canvas()
    title(ax, L("모두 봉인된 뒤에야 test가 보고용으로 열립니다",
                "test opens only for reporting after everything is locked"),
          y=93.0, size=16)
    note(ax, 50, 85.6,
         L("작업 = %s: %s", "operation = %s: %s")
         % (STATE_NAME[state], STATE_SUB[state]), color=MUTED,
         size=12, ha="center")

    for name in PARTS:
        x, y = POS[name]
        opened = any(v == "y" for v in acc[name])
        is_test = name == "locked-test"
        if opened:
            face, edge, tcol = PRIMARY_FILL, PRIMARY, PRIMARY
        else:
            face, edge, tcol = "#ffffff", FAINT, MUTED
        ax.add_patch(Rectangle((x, y), BW, BH, facecolor=face, edgecolor=edge,
                               linewidth=2.6 if opened else 1.8, zorder=3,
                               joinstyle="miter"))
        ax.text(x + BW / 2, y + BH / 2 + 1.4, name, ha="center", va="center",
                fontsize=13, color=tcol, fontfamily=SANS,
                fontweight="bold", zorder=4)
        if opened:
            ops = [OP_NAME[o] for o, v in zip(("fit", "select", "report"), acc[name])
                   if v == "y"]
            ax.text(x + BW / 2, y + BH / 2 - 2.6,
                    L("열림: ", "open: ") + "+".join(ops),
                    ha="center", va="center", fontsize=10.5, color=PRIMARY,
                    fontfamily=MONO, fontweight="bold", zorder=4)
        elif is_test:
            ax.text(x + BW / 2, y + BH / 2 - 2.6, L("[봉인]", "[LOCKED]"),
                    ha="center", va="center", fontsize=11, color=ORANGE,
                    fontfamily=MONO, fontweight="bold", zorder=4)

    # 표: partition, fit?, select?, report?
    header = ["partition", "fit?", L("선택?", "select?"),
              L("보고?", "report?")]
    rows = []
    style = {}
    for i, name in enumerate(PARTS):
        f, s, r = acc[name]
        rows.append([name] + [L("예", "y") if v == "y" else "-" for v in (f, s, r)])
        for c, v in enumerate((f, s, r), start=1):
            if v == "y":
                style[(i, c)] = (PRIMARY_FILL, PRIMARY, PRIMARY, "bold")
        if name == "locked-test" and r != "y":
            style[(i, 3)] = (FAINT, MUTED, MUTED, "bold")
    table(ax, 26.0, 35.0, header, rows, col_w=[20, 8, 10, 10], row_h=3.8,
          fs=10.5, cell_style=style,
          label=L("접근 장부 (%s)", "access log (%s)") % STATE_NAME[state])

    note(ax, 50, 3.2,
         L("모두 봉인된 뒤에야 test가 보고용으로 열립니다",
           "test opens only for reporting after everything is locked"),
         color=INK, size=13, ha="center")
    save(fig, OUT, state)


for name in ("tuning", "calibration", "final-report"):
    render(name)

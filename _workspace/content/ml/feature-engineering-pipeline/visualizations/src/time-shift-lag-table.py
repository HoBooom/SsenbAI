#!/usr/bin/env python3
"""time-shift-lag-table — shift/rolling 로 만든 지연 피처 표.

난점: 시계열 피처를 만들 때 "현재 값"을 그대로 쓰면 미래 정보가 새어든다.
     shift(1) 로 한 칸 밀고, rolling 은 shift 이후에 적용해 현재 값을 제외해야 한다.
     경계에서 생기는 NaN(초기 창이 안 찬 구간)을 반드시 인지해야 한다.
표현: demand 6일 표에 열을 단계적으로 추가 — raw -> lag1 -> roll3.
     새로 추가된 열은 PRIMARY, NaN 셀은 FAINT/ORANGE 로 강조.
출처: lag / rolling window feature engineering (feature-engineering-pipeline 레슨).
자산 텍스트는 한국어 기본(tools/viz/DESIGN.md §3-1) — 영어 원문은 L(ko, en)에 보존.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tableframe as tb  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L  # noqa: E402

VIZ_ID = "time-shift-lag-table"
OUT = Path(__file__).resolve().parent.parent / "frames" / VIZ_ID

DAYS = ["1", "2", "3", "4", "5", "6"]
DEMAND = ["10", "12", "14", "16", "18", "20"]
LAG1 = ["NaN", "10", "12", "14", "16", "18"]          # shift(1)
ROLL3 = ["NaN", "NaN", "NaN", "12.0", "14.0", "16.0"]  # shift(1).rolling(3, min_periods=3).mean()

PRI = (tb.PRIMARY_FILL, tb.PRIMARY, tb.INK, "bold")
ORA = (tb.ORANGE_FILL, tb.ORANGE, tb.ORANGE, "bold")
FNT = (tb.CANVAS, tb.FAINT, tb.MUTED, "bold")


def render(state):
    fig, ax = tb.canvas()

    if state == "raw":
        tb.title(ax, L("raw 일별 demand — 아직 시간 피처가 없습니다",
                       "Raw daily demand — no time features yet"))
        header = ["day", "demand"]
        rows = [[DAYS[i], DEMAND[i]] for i in range(6)]
        col_w = [16, 20]
        style = {}
        note = L("shift 하기 전 raw 시계열에서 시작합니다",
                 "start from the raw series before shifting")
    elif state == "lag1":
        tb.title(ax, L("lag1 = demand.shift(1) — 어제 값을 오늘 행에 맞춥니다",
                       "lag1 = demand.shift(1) — yesterday's value, aligned to today"))
        header = ["day", "demand", "lag1"]
        rows = [[DAYS[i], DEMAND[i], LAG1[i]] for i in range(6)]
        col_w = [16, 20, 20]
        style = {(i, 2): PRI for i in range(6)}
        style[(0, 2)] = ORA  # first cell has no prior day -> NaN
        note = L("day 1은 이전 날이 없어 NaN입니다(주황). 새 lag1 열은 파랑.",
                 "day 1 has no prior day -> NaN (orange). new lag1 column in blue.")
    else:  # rolling3
        tb.title(ax, "roll3 = demand.shift(1).rolling(3, min_periods=3).mean()")
        header = ["day", "demand", "lag1", "roll3"]
        rows = [[DAYS[i], DEMAND[i], LAG1[i], ROLL3[i]] for i in range(6)]
        col_w = [15, 18, 18, 20]
        style = {(i, 3): PRI for i in range(3, 6)}
        for i in range(3):
            style[(i, 3)] = FNT  # window not full -> NaN
        style[(0, 2)] = FNT
        note = L("shift(1) 먼저, 그다음 rolling(3) — 현재 값은 제외됩니다. 첫 3행은 NaN.",
                 "shift(1) first, then rolling(3): current value is excluded. first 3 rows NaN.")

    total_w = sum(col_w)
    x0 = 50 - total_w / 2
    tb.table(ax, x0, 78, header, rows, col_w, row_h=7.4, fs=14, cell_style=style)
    tb.note(ax, 50, 9.5, note, size=13.5, color=tb.INK, ha="center")
    if state == "rolling3":
        tb.note(ax, 50, 4.6, L("현재 값 제외 — 과거 날들만 평균에 들어갑니다",
                               "current value excluded — only past days feed the average"),
                size=12, color=tb.PRIMARY, ha="center")
    tb.save(fig, OUT, state)


if __name__ == "__main__":
    for s in ["raw", "lag1", "rolling3"]:
        render(s)

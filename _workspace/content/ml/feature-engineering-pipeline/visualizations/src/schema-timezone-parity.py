#!/usr/bin/env python3
"""schema-timezone-parity — UTC -> Asia/Seoul(UTC+9) 시간대 정합.

난점: naive(무시간대) 타임스탬프는 "서버 로컬 시간대로 추측"되어 파이프라인마다 다른
      시각으로 해석될 수 있다. tz-aware UTC는 어디서 변환해도 같은 KST를 재현한다.
표현: aware UTC 3건이 결정론적으로 같은 Seoul 시각을 재현(PASS, PRIMARY)하는 표와,
      naive 문자열이 서버-시간대 추측 이전에 차단(ORANGE, verdict "schema error")되는 경로.
출처: feature-engineering-pipeline 레슨(타임존 정합/naive 차단) 저작 지침.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from tableframe import (  # noqa: E402
    canvas, title, note, table, box, arrow, save,
    INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT, CANVAS,
    MONO,
)

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L  # noqa: E402

VIZ_ID = "schema-timezone-parity"
OUT = Path(__file__).parent.parent / "frames" / VIZ_ID


def render_aware():
    fig, ax = canvas()
    title(ax, L("시간대 정합: UTC -> Asia/Seoul (UTC+9)",
                "Timezone parity: UTC -> Asia/Seoul (UTC+9)"))
    header = ["utc", "+9h", "seoul (KST)"]
    rows = [["00:00", "->", "09:00"],
            ["03:00", "->", "12:00"],
            ["06:00", "->", "15:00"]]
    style = {}
    for i in range(3):
        style[(i, 2)] = (PRIMARY_FILL, PRIMARY, PRIMARY, "bold")
    table(ax, 24, 74, header, rows, col_w=[16, 10, 20], row_h=6.2, fs=14,
          cell_style=style, header_fill=PRIMARY_FILL,
          label=L("aware UTC 입력", "aware UTC input"), label_color=PRIMARY)
    box(ax, 70, 42, 20, 8, "PASS", face=PRIMARY_FILL, edge=PRIMARY,
        tcol=PRIMARY, fs=17, lw=2.6)
    note(ax, 24, 12,
         L("aware UTC는 결정론적입니다 -> 어디서나 같은 Seoul 시각",
           "aware UTC is deterministic -> same Seoul hours everywhere"),
         color=PRIMARY, size=14)
    save(fig, OUT, "aware")


def render_naive():
    fig, ax = canvas()
    title(ax, L("시간대 정합: naive 입력 차단",
                "Timezone parity: naive input blocked"))
    box(ax, 6, 48, 30, 12, "naive:\n'2024-03-01 00:00'", face=CANVAS,
        edge=INK, tcol=INK, fs=13, lw=2.4, family=MONO)
    note(ax, 6, 63, L("tz 오프셋 없음", "no tz offset"), color=MUTED, size=13)
    arrow(ax, (36, 54), (46, 54), color=ORANGE, lw=2.8)
    box(ax, 46, 47, 22, 14, L("tz-aware\n필요", "tz-aware\nrequired"),
        face=ORANGE_FILL, edge=ORANGE, tcol=INK, fs=14, lw=2.8)
    note(ax, 57, 43, L("차단", "BLOCKED"), color=ORANGE, size=15, ha="center")
    # downstream server-tz guess is never reached
    arrow(ax, (68, 54), (78, 54), color=FAINT, lw=2.4)
    box(ax, 78, 47, 18, 14, L("서버 tz\n추측", "server tz\nguess"), face=CANVAS,
        edge=FAINT, tcol=MUTED, fs=13, lw=1.6)
    note(ax, 87, 43, L("도달 안 함", "not reached"), color=MUTED, size=12,
         ha="center")
    box(ax, 6, 24, 34, 8, L("판정: schema error", "verdict: schema error"),
        face=ORANGE_FILL, edge=ORANGE, tcol=INK, fs=15, lw=2.6)
    note(ax, 6, 12,
         L("naive 문자열은 서버 시간대 추측 전에 차단됩니다",
           "naive string blocked BEFORE server-timezone guessing"),
         color=ORANGE, size=14)
    save(fig, OUT, "naive")


if __name__ == "__main__":
    render_aware()
    render_naive()

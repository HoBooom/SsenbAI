#!/usr/bin/env python3
"""4.2 — 로그를 시간표로 보고 공유할 발췌 범위를 정한다.

상태: timeline(네 구간) → first-failure(첫 실패) → excerpt(붙여넣을 범위).
본문 결속: events_04.csv 검증/학습 잡 로그(노트북 nb-s2-excerpt와 동일 로그, invalid_label='maybe').
"""
from pathlib import Path

from textframe import (FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                       PRIMARY_FILL, band, canvas, note, save, title)

OUT = Path(__file__).resolve().parents[1] / "frames" / "log-timeline-states"

# (x0, w, 시각, 굵은 라벨, 아래 보조 라벨)
SEGS = [
    (5.0, 20.0, "09:14:01-03", "INFO", "ingest events_04.csv"),
    (27.0, 19.0, "09:14:04", "WARNING", "invalid_label='maybe'"),
    (48.0, 24.0, "09:14:04", "ERROR + Traceback", "KeyError: 'maybe'"),
    (74.0, 22.0, "09:14:05", "ERROR (fallout)", "feature_file_not_created"),
]
Y, H = 46.0, 16.0


def draw(state):
    fig, ax = canvas()
    heads = {
        "timeline": "A log is a timeline, not a wall of text",
        "first-failure": "Find the FIRST failure, not the last error",
        "excerpt": "Excerpt = first failure + the clue right before it",
    }
    title(ax, heads[state])

    for idx, (x0, w, clock, label, sub) in enumerate(SEGS):
        if state == "timeline":
            hot = True
        elif state == "first-failure":
            hot = idx == 2
        else:
            hot = idx in (1, 2)
        if state == "timeline":
            face, edge, tc = "#ffffff", INK, INK
        elif hot:
            face, edge, tc = (PRIMARY_FILL, PRIMARY, PRIMARY) if idx == 2 else (ORANGE_FILL, ORANGE, ORANGE)
        else:
            face, edge, tc = "#ffffff", FAINT, FAINT
        band(ax, x0, Y, w, H, face, edge, lw=2.6)
        note(ax, x0 + w / 2, Y + H - 4.5, clock, tc if not hot else tc, size=12.5,
             ha="center", weight="normal")
        note(ax, x0 + w / 2, Y + H / 2 - 0.5, label, tc, size=15, ha="center")
        note(ax, x0 + w / 2, Y + 3.5, sub, tc if hot else FAINT, size=12, ha="center",
             weight="normal")
        if idx < len(SEGS) - 1:
            nx = SEGS[idx + 1][0]
            ax.annotate("", xy=(nx - 0.6, Y + H / 2), xytext=(x0 + w + 0.6, Y + H / 2),
                        arrowprops=dict(arrowstyle="-|>", color=INK if state == "timeline" else FAINT,
                                        linewidth=2.2, mutation_scale=18))

    note(ax, 50.0, 70.0, "time  ---->", MUTED, size=14, ha="center", weight="normal")

    if state == "timeline":
        note(ax, 50.0, 26.0, "four zones: normal progress / warning / first failure / fallout",
             INK, size=16, ha="center")
    elif state == "first-failure":
        note(ax, 60.0, 26.0, "the last error is only the consequence", ORANGE, size=15, ha="center")
        note(ax, 50.0, 17.0, "fix the cause, not the fallout", INK, size=16, ha="center")
    else:
        x0 = SEGS[1][0] - 1.5
        x1 = SEGS[2][0] + SEGS[2][1] + 1.5
        for x in (x0, x1):
            ax.plot([x, x], [Y - 4.0, Y - 10.0], color=PRIMARY, linewidth=2.6, zorder=4)
        ax.plot([x0, x1], [Y - 10.0, Y - 10.0], color=PRIMARY, linewidth=2.6, zorder=4)
        note(ax, (x0 + x1) / 2, Y - 15.0, "paste these lines", PRIMARY, size=16, ha="center")
        note(ax, 50.0, 17.0, "plus one line that identifies the run (input file, job id)",
             INK, size=15, ha="center", weight="normal")

    save(fig, OUT, state)


for s in ("timeline", "first-failure", "excerpt"):
    draw(s)

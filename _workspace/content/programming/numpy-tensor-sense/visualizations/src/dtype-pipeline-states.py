#!/usr/bin/env python3
"""5.1 dtype 파이프라인 — uint16 원시 버퍼가 float32 정규화로 가는 길과, 정수 버퍼에 되쓰는 잘못된 갈래.

상태 3개: raw(uint16 원본) / float32(올바른 변환) / truncated(정수 버퍼 재사용으로 소수 소멸).
프레임 안 한글 금지 · 고정 캔버스 1280x720 (arrayframe 규칙).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arrayframe import (CX, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                        PRIMARY_FILL, arrow, canvas, cell, label, save, title)

OUT = Path(__file__).resolve().parents[1] / "frames" / "dtype-pipeline-states"

RAW = ["0", "1024", "2048", "3072", "4095"]
GOOD = ["0.0", "0.2501", "0.5001", "0.7502", "1.0"]
BAD = ["0", "0", "0", "0", "1"]

S = 13.0
X0 = CX - (5 * S) / 2
Y_TOP = 66.0
Y_BOT = 32.0


def row(ax, values, y, face, edge, tcol, fs=15, lw=2.4):
    for i, v in enumerate(values):
        cell(ax, X0 + i * S, y, v, s=S, face=face, edge=edge, tcol=tcol, lw=lw, fs=fs)


def base(ax, state):
    faint_top = state != "raw"
    row(ax, RAW, Y_TOP,
        face="#ffffff" if not faint_top else "#ffffff",
        edge=INK if not faint_top else FAINT,
        tcol=INK if not faint_top else MUTED,
        lw=2.8 if not faint_top else 1.6)
    label(ax, X0 - 4, Y_TOP + S / 2, "raw", ha="right",
          color=INK if not faint_top else MUTED, size=17, mono=True)
    label(ax, CX, Y_TOP + S + 3.5,
          "uint16   2 bytes/value   nbytes = 10   range 0 .. 4095",
          color=INK if not faint_top else MUTED, size=16, mono=True)


def draw(state):
    fig, ax = canvas()
    base(ax, state)

    if state == "raw":
        title(ax, "step 1  --  the buffer the device sent")
        label(ax, CX, Y_BOT + S / 2,
              "next:  divide by 4095 to get a 0 .. 1 model input",
              color=MUTED, size=17)
        save(fig, OUT, state)
        return

    if state == "float32":
        title(ax, "step 2  --  raw.astype(np.float32) / 4095.0")
        arrow(ax, CX, Y_TOP - 2.5, CX, Y_BOT + S + 2.5, color=PRIMARY, lw=3.0)
        label(ax, CX + 5, (Y_TOP + Y_BOT + S) / 2,
              "astype(np.float32)", ha="left", color=PRIMARY, size=16, mono=True)
        row(ax, GOOD, Y_BOT, face=PRIMARY_FILL, edge=PRIMARY, tcol=INK, fs=13, lw=2.8)
        label(ax, X0 - 4, Y_BOT + S / 2, "fixed", ha="right", color=PRIMARY, size=17, mono=True)
        label(ax, CX, Y_BOT - 7.0,
              "float32   4 bytes/value   nbytes = 20   range 0.0 .. 1.0",
              color=PRIMARY, size=16, mono=True)
        label(ax, CX, Y_BOT - 15.0,
              "twice the memory  --  and every decimal survives",
              color=INK, size=17)
        save(fig, OUT, state)
        return

    title(ax, "the wrong branch  --  np.empty_like(raw) keeps dtype uint16")
    arrow(ax, CX, Y_TOP - 2.5, CX, Y_BOT + S + 2.5, color=ORANGE, lw=3.0)
    label(ax, CX + 5, (Y_TOP + Y_BOT + S) / 2,
          "bad[:] = raw / 4095", ha="left", color=ORANGE, size=16, mono=True)
    row(ax, BAD, Y_BOT, face=ORANGE_FILL, edge=ORANGE, tcol=INK, fs=15, lw=2.8)
    label(ax, X0 - 4, Y_BOT + S / 2, "bad", ha="right", color=ORANGE, size=17, mono=True)
    label(ax, CX, Y_BOT - 7.0,
          "uint16   4 bytes/value gone   0.2501 -> 0   0.7502 -> 0",
          color=ORANGE, size=16, mono=True)
    label(ax, CX, Y_BOT - 15.0,
          "no exception was raised  --  only 0 and 1 are left",
          color=INK, size=17)
    save(fig, OUT, state)


for st in ["raw", "float32", "truncated"]:
    draw(st)

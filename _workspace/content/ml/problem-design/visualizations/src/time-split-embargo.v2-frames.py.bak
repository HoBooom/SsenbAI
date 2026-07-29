#!/usr/bin/env python3
"""time-split-embargo — 90일 라벨 창과 embargo가 보이는 시간 분할 2상태.

난점: 시간 데이터에서 한 분할의 90일 라벨 창이 다음 분할이 입력(관측)으로 쓰는 기간과
      겹치면 미래 정보가 새어 든다(leakage). 겹침은 표가 아니라 시간축 위에서만 보인다.

실제 예시 날짜(고정, 두 상태 공통):
  train: predict 2010-11-01, label end 2011-01-30
  val  : predict 2011-03-01, label end 2011-05-30
  test : predict 2011-07-01, label end 2011-09-29
각 분할: [inputs(관측창)] -> predict/cutoff -> [90-day label window].
val/test의 inputs 관측창이 이전 분할의 90일 라벨 창과 겹치는 구간이 문제의 핵심.

  gap-none : 그 겹침 구간을 그대로 입력으로 사용 -> label leakage 경고(red hatch).
  gap-30   : 겹침 구간에 30일 embargo를 두어 드롭 -> 겹침 없음(gray hatch, dropped).

스키마틱 배치 + 실제 날짜 라벨. 프레임 안 한글 금지(ASCII only).
실행: tools/viz/.venv/bin/python time-split-embargo.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch

CANVAS = "#ffffff"; INK = "#1a1a1a"; PRIMARY = "#0066cc"; PRIMARY_FILL = "#dbe9fb"
ORANGE = "#e8730c"; ORANGE_FILL = "#fce4cf"; MUTED = "#6b7280"; FAINT = "#d3d8e0"
LEAK = "#c0392b"; SANS = "DejaVu Sans"; MONO = "DejaVu Sans Mono"
plt.rcParams["axes.unicode_minus"] = False

OUT = Path(__file__).resolve().parent.parent / "frames" / "time-split-embargo"

# schematic geometry (units 0..100); label windows carry the REAL dates.
OBS = 20.0   # inputs / observation window width
LW = 16.0    # 90-day label window (schematic)
BAR_H = 9.0
# (name, cutoff x, predict date, label-end date)
LANES = [
    ("train", 28.0, "2010-11-01", "2011-01-30"),
    ("val",   52.0, "2011-03-01", "2011-05-30"),
    ("test",  76.0, "2011-07-01", "2011-09-29"),
]
ROW_Y = [64.0, 42.0, 20.0]


def canvas():
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")
    fig.subplots_adjust(left=0, right=1, bottom=0, top=1)
    return fig, ax


def bar(ax, x, y, w, h, face, edge, lw=2.2, hatch=None, z=3):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge, linewidth=lw,
                           joinstyle="miter", zorder=z, hatch=hatch))


def draw(state):
    fig, ax = canvas()
    gap = state == "gap-30"
    ax.text(6, 95.5, "Time-based split with 90-day label window", ha="left",
            va="center", fontsize=20, color=INK, fontfamily=SANS, fontweight="bold")
    sub = ("30-day embargo drops the overlap -> label window no longer feeds next inputs"
           if gap else
           "no gap -> each 90-day label window overlaps the next split's input window")
    ax.text(6, 90.3, sub, ha="left", va="center", fontsize=13,
            color=(PRIMARY if gap else LEAK), fontfamily=SANS, fontweight="bold")

    # legend
    bar(ax, 6, 84.0, 3.0, 2.4, PRIMARY_FILL, PRIMARY, lw=1.8)
    ax.text(9.6, 85.2, "inputs (observation window)", ha="left", va="center",
            fontsize=11.5, color=MUTED, fontfamily=SANS)
    bar(ax, 39, 84.0, 3.0, 2.4, ORANGE_FILL, ORANGE, lw=1.8)
    ax.text(42.6, 85.2, "90-day label window", ha="left", va="center", fontsize=11.5,
            color=MUTED, fontfamily=SANS)
    if gap:
        bar(ax, 68, 84.0, 3.0, 2.4, "#eceff3", MUTED, lw=1.6, hatch="////")
        ax.text(71.6, 85.2, "embargo 30d (overlap dropped)", ha="left", va="center",
                fontsize=11.5, color=MUTED, fontfamily=SANS)
    else:
        bar(ax, 68, 84.0, 3.0, 2.4, "none", LEAK, lw=1.6, hatch="xxxx")
        ax.text(71.6, 85.2, "overlap used = leakage", ha="left", va="center",
                fontsize=11.5, color=LEAK, fontfamily=SANS)

    # time axis
    ax.add_patch(FancyArrowPatch((5, 10.5), (97, 10.5), arrowstyle="-|>",
                                 mutation_scale=16, linewidth=2.2, color=INK, zorder=4))
    ax.text(96.5, 7.4, "time", ha="right", va="center", fontsize=12, color=MUTED,
            fontfamily=SANS)

    label_ends = []
    input_starts = []
    for i, (name, cut, pdate, ldate) in enumerate(LANES):
        y = ROW_Y[i]
        o0 = cut - OBS
        input_starts.append(o0)
        label_ends.append(cut + LW)
        # lane name
        ax.text(3.0, y + BAR_H / 2, name, ha="left", va="center", fontsize=14,
                color=INK, fontfamily=MONO, fontweight="bold")
        # inputs box
        bar(ax, o0, y, OBS, BAR_H, PRIMARY_FILL, PRIMARY, lw=2.2)
        ax.text(o0 + OBS / 2, y + BAR_H / 2, "inputs", ha="center", va="center",
                fontsize=11.5, color=PRIMARY, fontfamily=SANS, fontweight="bold")
        # cutoff / predict marker
        ax.plot([cut, cut], [y - 1.5, y + BAR_H + 1.5], color=INK, linewidth=2.2,
                linestyle=(0, (4, 2.5)), zorder=6)
        # label window
        bar(ax, cut, y, LW, BAR_H, ORANGE_FILL, ORANGE, lw=2.2)
        ax.text(cut + LW / 2, y + BAR_H / 2, "90d label", ha="center", va="center",
                fontsize=10.5, color=ORANGE, fontfamily=SANS, fontweight="bold")
        # dates ABOVE the bar (clear zone) — predict at cutoff, end at label end
        ax.text(cut, y + BAR_H + 3.0, "predict " + pdate, ha="center", va="center",
                fontsize=9.5, color=INK, fontfamily=MONO)
        ax.text(cut + LW, y + BAR_H + 3.0, "end " + ldate, ha="center", va="center",
                fontsize=9.5, color=MUTED, fontfamily=MONO)

    # overlap / embargo between consecutive splits
    # overlap region = [ next_input_start , this_label_end ]  (next inputs reach into prev label)
    for i in range(len(LANES) - 1):
        ox0 = input_starts[i + 1]
        ox1 = label_ends[i]
        if ox1 <= ox0:
            continue
        y_lo = ROW_Y[i + 1]                 # bottom lane bar bottom
        y_hi = ROW_Y[i] + BAR_H             # top lane bar top
        # inter-lane clear zone midpoint for the text
        ty = (ROW_Y[i] + (ROW_Y[i + 1] + BAR_H)) / 2
        if gap:
            bar(ax, ox0, y_lo, ox1 - ox0, y_hi - y_lo, "#eceff3", MUTED, lw=1.6,
                hatch="////", z=7)
            ax.text((ox0 + ox1) / 2, ty, "embargo 30d\noverlap dropped", ha="center",
                    va="center", fontsize=10, color=MUTED, fontfamily=SANS,
                    fontweight="bold", zorder=9,
                    bbox=dict(boxstyle="square,pad=0.25", fc="white", ec=MUTED, lw=1.4))
        else:
            bar(ax, ox0, y_lo, ox1 - ox0, y_hi - y_lo, "none", LEAK, lw=2.4,
                hatch="xxxx", z=7)
            ax.text((ox0 + ox1) / 2, ty, "LEAKAGE", ha="center", va="center",
                    fontsize=12.5, color=LEAK, fontfamily=SANS, fontweight="bold",
                    zorder=9,
                    bbox=dict(boxstyle="square,pad=0.25", fc="white", ec=LEAK, lw=1.6))

    # verdict banner
    if gap:
        ax.text(50, 3.4, "No overlap -> no label leakage across splits",
                ha="center", va="center", fontsize=13.5, color=PRIMARY,
                fontfamily=SANS, fontweight="bold")
    else:
        ax.text(50, 3.4, "Warning: future labels leak into the next split's features",
                ha="center", va="center", fontsize=13.5, color=LEAK, fontfamily=SANS,
                fontweight="bold")

    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / (state + ".webp")
    fig.savefig(p, format="webp", facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print("saved", p.name)


for s in ("gap-none", "gap-30"):
    draw(s)

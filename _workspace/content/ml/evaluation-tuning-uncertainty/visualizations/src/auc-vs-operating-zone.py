#!/usr/bin/env python3
"""auc-vs-operating-zone — 전체 AUC와 운영 구간 확대경 (V11-14, 섹션 roc-pr-lift).

난점: 전체 ROC 면적(AUC)의 순위가 실제로 사용할 좁은 운영 구간(상위 capacity)의 품질
      순위와 다를 수 있다. 전체 승자가 운영 구간에서는 질 수 있다.
표현: 교차하는 두 후보 A(PRIMARY)·B(ORANGE)의 ROC 곡선 + 좌측 운영 구간(capacity) 음영,
      capacity별 top-k precision 표. 전체 AUC 승자와 운영 구간 승자가 갈린다.
출처: scikit-learn ROC AUC / average precision APIs.

고정 수치(예시): full AUC A=0.90 B=0.88.  top-k precision
  cap-1: A=0.60 B=0.75 (B) / cap-5: A=0.55 B=0.58 (B) / cap-10: A=0.52 B=0.50 (A).
상태: cap-1(1%) / cap-5(5%, 기본) / cap-10(10%).
실행: tools/viz/.venv/bin/python auc-vs-operating-zone.py
"""
from tableframe import (CANVAS, FAINT, INK, L, MONO, MUTED, ORANGE, ORANGE_FILL,
                        PRIMARY, PRIMARY_FILL, Path, Rectangle, SANS, canvas,
                        note, save, table, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "auc-vs-operating-zone"

# ROC 곡선(FPR, TPR). A는 전체 면적이 크고, B는 좌측(저 FPR)에서 더 높다 -> 교차.
CURVE_A = [(0.0, 0.0), (0.02, 0.20), (0.05, 0.35), (0.10, 0.50), (0.20, 0.70),
           (0.40, 0.86), (0.60, 0.93), (0.80, 0.97), (1.0, 1.0)]
CURVE_B = [(0.0, 0.0), (0.02, 0.30), (0.05, 0.45), (0.10, 0.55), (0.20, 0.66),
           (0.40, 0.80), (0.60, 0.88), (0.80, 0.94), (1.0, 1.0)]

STATES = {
    "cap-1": dict(cap=0.01, cap_s="1%", a="0.60", b="0.75", win="B"),
    "cap-5": dict(cap=0.05, cap_s="5%", a="0.55", b="0.58", win="B"),
    "cap-10": dict(cap=0.10, cap_s="10%", a="0.52", b="0.50", win="A"),
}
ORDER = ["cap-1", "cap-5", "cap-10"]

PX0, PY0, PWX, PHY = 10.0, 15.0, 40.0, 66.0


def px(v):
    return PX0 + v * PWX


def py(v):
    return PY0 + v * PHY


def frame_axes(ax):
    ax.add_patch(Rectangle((PX0, PY0), PWX, PHY, facecolor=CANVAS,
                           edgecolor=FAINT, linewidth=1.4, zorder=1,
                           joinstyle="miter"))
    ax.plot([PX0, PX0], [PY0, PY0 + PHY], color=INK, linewidth=2.2, zorder=4)
    ax.plot([PX0, PX0 + PWX], [PY0, PY0], color=INK, linewidth=2.2, zorder=4)
    ax.plot([px(0), px(1)], [py(0), py(1)], color=FAINT, linewidth=1.6,
            linestyle=(0, (4, 3)), zorder=2)
    for v in (0.0, 0.25, 0.5, 0.75, 1.0):
        ax.text(px(v), PY0 - 2.6, f"{v:.2f}", ha="center", va="center",
                fontsize=10, color=MUTED, fontfamily=MONO, zorder=4)
        ax.text(PX0 - 1.6, py(v), f"{v:.2f}", ha="right", va="center",
                fontsize=10, color=MUTED, fontfamily=MONO, zorder=4)
    ax.text(px(0.5), PY0 - 6.6, "FPR", ha="center", va="center", fontsize=13,
            color=INK, fontfamily=MONO, zorder=4)
    ax.text(PX0 - 6.8, py(0.5), "TPR", ha="center", va="center", fontsize=13,
            color=INK, fontfamily=MONO, rotation=90, zorder=4)


def curve(ax, pts, color, lw, z):
    ax.plot([px(a) for a, b in pts], [py(b) for a, b in pts], color=color,
            linewidth=lw, zorder=z, solid_capstyle="round")


def draw(state):
    st = STATES[state]
    fig, ax = canvas()
    title(ax, L("전체 AUC 순위와 운영 구간 순위는 다를 수 있습니다",
                "full AUC rank can differ from the operating-zone rank"))
    frame_axes(ax)

    # 운영 구간 음영(좌측 slice)
    bw = max(st["cap"] * PWX, 0.9)
    ax.add_patch(Rectangle((PX0, PY0), bw, PHY, facecolor=ORANGE_FILL,
                           edgecolor="none", alpha=0.55, zorder=1))
    ax.plot([px(st["cap"]), px(st["cap"])], [PY0, PY0 + PHY], color=ORANGE,
            linewidth=1.8, linestyle=(0, (3, 2)), zorder=3)
    ax.text(px(st["cap"]) + 0.8, py(1.0) - 2.0,
            L("운영 구간\n(top %s)", "operating window\n(top %s)") % st["cap_s"],
            ha="left", va="top",
            fontsize=10.5, color=ORANGE, fontfamily=MONO, fontweight="bold",
            zorder=5)

    curve(ax, CURVE_A, PRIMARY, 3.2, 4)
    curve(ax, CURVE_B, ORANGE, 3.2, 4)
    ax.text(px(0.62), py(0.90) + 2.5, "A", ha="center", va="center",
            fontsize=15, color=PRIMARY, fontfamily=SANS, fontweight="bold",
            zorder=5)
    ax.text(px(0.62), py(0.86) - 3.2, "B", ha="center", va="center",
            fontsize=15, color=ORANGE, fontfamily=SANS, fontweight="bold",
            zorder=5)

    # 우측: 전체 AUC 요약 + 표
    note(ax, 56.0, 78.0, L("전체 ROC-AUC", "full ROC-AUC"), MUTED, 12.5)
    ax.text(56.0, 73.0, "A = 0.90", ha="left", va="center", fontsize=15,
            color=PRIMARY, fontfamily=MONO, fontweight="bold", zorder=5)
    ax.text(78.0, 73.0, "B = 0.88", ha="left", va="center", fontsize=15,
            color=ORANGE, fontfamily=MONO, fontweight="bold", zorder=5)
    ax.text(56.0, 68.5, L("전체 면적은 A가 승", "A wins the whole area"),
            ha="left", va="center",
            fontsize=12, color=INK, fontfamily=MONO, fontweight="bold", zorder=5)

    header = [L("용량", "capacity"), "A top-k", "B top-k", L("승", "win")]
    rows = [[STATES[s]["cap_s"], STATES[s]["a"], STATES[s]["b"],
             STATES[s]["win"]] for s in ORDER]
    cell_style = {}
    r = ORDER.index(state)
    for c in range(len(header)):
        cell_style[(r, c)] = (PRIMARY_FILL, PRIMARY, INK, "bold")
    # winner 셀은 승자 색으로
    for i, s in enumerate(ORDER):
        wcol = PRIMARY if STATES[s]["win"] == "A" else ORANGE
        wfill = PRIMARY_FILL if STATES[s]["win"] == "A" else ORANGE_FILL
        cell_style[(i, 3)] = (wfill, wcol, INK, "bold")
    table(ax, 52.0, 60.0, header, rows, [12.0, 12.5, 12.5, 8.0], row_h=5.0,
          fs=11.5, cell_style=cell_style)

    win = st["win"]
    wcol = PRIMARY if win == "A" else ORANGE
    ax.text(56.0, 30.0,
            L("top %s에서는 후보 %s가 승", "at top %s:  candidate %s wins")
            % (st["cap_s"], win),
            ha="left", va="center", fontsize=13.5, color=wcol, fontfamily=SANS,
            fontweight="bold", zorder=5)
    msg = [
        L("음영 처리된 왼쪽 구간이", "the shaded left slice is"),
        L("실제로 손대는 전부입니다.", "all you will ever act on."),
        L("모델은 바로 그곳에서 채점하고,", "score the models THERE,"),
        L("전체 AUC로 채점하지 않습니다.", "not by the whole AUC."),
    ]
    for i, line in enumerate(msg):
        strong = (i == 2)
        ax.text(56.0, 24.0 - i * 4.4, line, ha="left", va="center", fontsize=12,
                color=INK if strong else MUTED, fontfamily=MONO,
                fontweight="bold" if strong else "normal", zorder=4)

    save(fig, OUT, state)


for s in ORDER:
    draw(s)

#!/usr/bin/env python3
"""twelve-customer-strip — 12명 고객 예측 스트립 2상태 (섹션 baselines-and-success-criteria).

난점: "정확도"만 보면 다수 클래스 예측(always_0)이 rule-30보다 좋아 보일 수 있다.
      12행 실측 고정표 위에 각 고객의 정답(target)·예측(prediction)·판정(맞음/FP/FN)을
      직접 그려, 어떤 오류가 어디서 나는지와 혼동행렬·재현율을 눈으로 잇는다.

고정 데이터(REAL 12-row fixture — recency, target):
  C001(205,0) C002(104,0) C003(42,1) C004(20,1) C005(157,0) C006(10,0)
  C007(86,0) C008(21,1) C009(113,0) C010(49,1) C011(16,1) C012(97,0)
규칙: predict 1 if recency<=30.
  majority(always_0): accuracy 0.583, recall 0.000  (5 positives all missed)
  rule-30           : accuracy 0.750, recall 0.600  (C003 rec42, C010 rec49 -> FN)

프레임 안 한글 금지(ASCII·수식만) · 각진 형태 · 고대비.
실행: tools/viz/.venv/bin/python twelve-customer-strip.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle

CANVAS = "#ffffff"; INK = "#1a1a1a"; PRIMARY = "#0066cc"; PRIMARY_FILL = "#dbe9fb"
ORANGE = "#e8730c"; ORANGE_FILL = "#fce4cf"; MUTED = "#6b7280"; FAINT = "#d3d8e0"
SANS = "DejaVu Sans"; MONO = "DejaVu Sans Mono"
plt.rcParams["axes.unicode_minus"] = False

OUT = Path(__file__).resolve().parent.parent / "frames" / "twelve-customer-strip"
K = 12.8 / 7.2  # y-unit -> x-unit scale so glyphs look square in pixels

# (id, recency, target)
FIX = [("C001", 205, 0), ("C002", 104, 0), ("C003", 42, 1), ("C004", 20, 1),
       ("C005", 157, 0), ("C006", 10, 0), ("C007", 86, 0), ("C008", 21, 1),
       ("C009", 113, 0), ("C010", 49, 1), ("C011", 16, 1), ("C012", 97, 0)]
THRESH = 30
REC_MAX = 210.0


def canvas():
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")
    fig.subplots_adjust(left=0, right=1, bottom=0, top=1)
    return fig, ax


def predict(rec, state):
    return 0 if state == "majority" else (1 if rec <= THRESH else 0)


def check(ax, cx, cy, s=1.15):
    xs = [cx - 0.95 * s, cx - 0.30 * s, cx + 1.05 * s]
    ys = [cy - 0.05 * s * K, cy - 0.75 * s * K, cy + 0.85 * s * K]
    ax.plot(xs, ys, color=PRIMARY, linewidth=3.4, solid_capstyle="round",
            solid_joinstyle="round", zorder=5)


def cross(ax, cx, cy, s=1.05):  # false negative
    ax.plot([cx - 0.9 * s, cx + 0.9 * s], [cy - 0.9 * s * K, cy + 0.9 * s * K],
            color=ORANGE, linewidth=3.4, solid_capstyle="round", zorder=5)
    ax.plot([cx - 0.9 * s, cx + 0.9 * s], [cy + 0.9 * s * K, cy - 0.9 * s * K],
            color=ORANGE, linewidth=3.4, solid_capstyle="round", zorder=5)


def tri(ax, cx, cy, s=1.05):  # false positive
    pts = [(cx, cy + 1.0 * s * K), (cx - 0.95 * s, cy - 0.8 * s * K),
           (cx + 0.95 * s, cy - 0.8 * s * K)]
    ax.add_patch(Polygon(pts, closed=True, facecolor=ORANGE_FILL, edgecolor=ORANGE,
                         linewidth=3.0, joinstyle="miter", zorder=5))


def chip(ax, x, cy, txt, col, fill):
    ax.add_patch(Rectangle((x, cy - 1.6), 5.0, 3.2, facecolor=fill, edgecolor=col,
                           linewidth=1.8, joinstyle="miter", zorder=3))
    ax.text(x + 2.5, cy, txt, ha="center", va="center", fontsize=12.5, color=col,
            fontfamily=MONO, fontweight="bold", zorder=4)


def draw(state):
    fig, ax = canvas()
    acc = {"majority": 0.583, "rule-30": 0.750}[state]
    rec = {"majority": 0.000, "rule-30": 0.600}[state]
    rule_txt = "predict all 0" if state == "majority" else "predict 1 if recency <= 30"
    head = "majority baseline (always_0)" if state == "majority" else "rule-30 baseline (recency <= 30)"

    ax.text(4, 95.5, "Twelve-customer prediction strip", ha="left", va="center",
            fontsize=20, color=INK, fontfamily=SANS, fontweight="bold")
    ax.text(4, 90.3, head + "   |   rule: " + rule_txt, ha="left", va="center",
            fontsize=14, color=PRIMARY, fontfamily=MONO, fontweight="bold")

    # legend
    lx = 4
    check(ax, lx + 0.6, 84.6); ax.text(lx + 2.4, 84.6, "correct", ha="left",
        va="center", fontsize=12, color=MUTED, fontfamily=SANS)
    tri(ax, lx + 17, 84.6); ax.text(lx + 18.8, 84.6, "false positive", ha="left",
        va="center", fontsize=12, color=MUTED, fontfamily=SANS)
    cross(ax, lx + 36, 84.6); ax.text(lx + 37.8, 84.6, "false negative (missed)",
        ha="left", va="center", fontsize=12, color=MUTED, fontfamily=SANS)

    # cards
    x0, w = 4.0, 58.0
    top, ch, gap = 80.0, 5.1, 1.35
    # recency scale within card
    bx0, bx1 = 22.0, 40.0
    thx = bx0 + (THRESH / REC_MAX) * (bx1 - bx0)
    counts = {"TP": 0, "FP": 0, "FN": 0, "TN": 0}
    for i, (cid, rc, tg) in enumerate(FIX):
        cy0 = top - i * (ch + gap)
        cyc = cy0 - ch / 2
        pr = predict(rc, state)
        if tg == 1 and pr == 1: kind = "TP"
        elif tg == 0 and pr == 1: kind = "FP"
        elif tg == 1 and pr == 0: kind = "FN"
        else: kind = "TN"
        counts[kind] += 1
        edge = INK
        face = CANVAS
        if kind == "FP" or kind == "FN": face = "#fff7f0"
        ax.add_patch(Rectangle((x0, cy0 - ch), w, ch, facecolor=face, edgecolor=edge,
                               linewidth=1.8, joinstyle="miter", zorder=2))
        ax.text(x0 + 2.0, cyc, cid, ha="left", va="center", fontsize=12.5, color=INK,
                fontfamily=MONO, fontweight="bold", zorder=4)
        # recency bar
        ax.add_patch(Rectangle((bx0, cyc - 0.9), bx1 - bx0, 1.8, facecolor="#f0f2f5",
                               edgecolor=FAINT, linewidth=1.0, zorder=2))
        bw = (min(rc, REC_MAX) / REC_MAX) * (bx1 - bx0)
        bcol = PRIMARY if rc <= THRESH else MUTED
        ax.add_patch(Rectangle((bx0, cyc - 0.9), bw, 1.8, facecolor=bcol,
                               edgecolor="none", zorder=3))
        ax.text(bx1 + 1.0, cyc, "rec=%d" % rc, ha="left", va="center", fontsize=11,
                color=INK, fontfamily=MONO, zorder=4)
        # target / prediction chips
        chip(ax, 48.0, cyc, "y=%d" % tg, INK, "#eef0f3")
        pcol = PRIMARY if pr == 1 else MUTED
        chip(ax, 53.5, cyc, "p=%d" % pr, pcol, PRIMARY_FILL if pr == 1 else "#f0f2f5")
        # mark
        mgx = 60.0
        if kind == "TP" or kind == "TN": check(ax, mgx, cyc)
        elif kind == "FP": tri(ax, mgx, cyc)
        else: cross(ax, mgx, cyc)
    # threshold guide (only rule-30)
    if state == "rule-30":
        ax.plot([thx, thx], [top - ch, top - 12 * (ch + gap) + gap], color=ORANGE,
                linewidth=2.0, linestyle=(0, (4, 3)), zorder=6)
        ax.text(thx, top + 1.6, "recency=30", ha="center", va="center", fontsize=11,
                color=ORANGE, fontfamily=MONO, fontweight="bold")

    # confusion matrix (right)
    cw, chh = 9.0, 15.5
    mx0, my0 = 72.0, 40.0  # bottom-left of grid
    cells = [  # (row, col, label, count, face, tcol)
        (1, 0, "TN", counts["TN"], CANVAS, INK),
        (1, 1, "FP", counts["FP"], ORANGE_FILL if counts["FP"] else CANVAS, ORANGE if counts["FP"] else MUTED),
        (0, 0, "FN", counts["FN"], ORANGE_FILL if counts["FN"] else CANVAS, ORANGE if counts["FN"] else MUTED),
        (0, 1, "TP", counts["TP"], PRIMARY_FILL if counts["TP"] else CANVAS, PRIMARY if counts["TP"] else MUTED),
    ]
    ax.text(mx0 + cw, my0 + 2 * chh + 6.5, "Confusion matrix", ha="center", va="center",
            fontsize=14, color=INK, fontfamily=SANS, fontweight="bold")
    ax.text(mx0 + cw * 0.5, my0 + 2 * chh + 2.4, "pred 0", ha="center", va="center",
            fontsize=11.5, color=MUTED, fontfamily=MONO)
    ax.text(mx0 + cw * 1.5, my0 + 2 * chh + 2.4, "pred 1", ha="center", va="center",
            fontsize=11.5, color=MUTED, fontfamily=MONO)
    ax.text(mx0 - 2.4, my0 + 1.5 * chh, "act 0", ha="center", va="center",
            fontsize=11.5, color=MUTED, fontfamily=MONO, rotation=90)
    ax.text(mx0 - 2.4, my0 + 0.5 * chh, "act 1", ha="center", va="center",
            fontsize=11.5, color=MUTED, fontfamily=MONO, rotation=90)
    for r, c, lab, n, face, tcol in cells:
        cx = mx0 + c * cw; cy = my0 + r * chh
        ax.add_patch(Rectangle((cx, cy), cw, chh, facecolor=face, edgecolor=INK,
                               linewidth=2.4, joinstyle="miter", zorder=3))
        ax.text(cx + cw / 2, cy + chh * 0.62, str(n), ha="center", va="center",
                fontsize=26, color=tcol, fontfamily=SANS, fontweight="bold", zorder=4)
        ax.text(cx + cw / 2, cy + chh * 0.24, lab, ha="center", va="center",
                fontsize=12, color=tcol, fontfamily=MONO, fontweight="bold", zorder=4)

    # metrics readout
    ax.text(mx0, my0 - 6.0, "accuracy = %.3f" % acc, ha="left", va="center",
            fontsize=17, color=INK, fontfamily=MONO, fontweight="bold")
    ax.text(mx0, my0 - 11.5, "recall   = %.3f" % rec, ha="left", va="center",
            fontsize=17, color=(ORANGE if rec == 0.0 else PRIMARY), fontfamily=MONO,
            fontweight="bold")
    tail = ("high accuracy, zero recall:\nevery buyer is missed"
            if state == "majority" else
            "same accuracy story changes:\n2 buyers still missed (FN)")
    ax.text(mx0, my0 - 20.0, tail, ha="left", va="top", fontsize=12, color=MUTED,
            fontfamily=SANS)

    # assert against spec
    assert counts == ({"TN": 7, "FP": 0, "FN": 5, "TP": 0} if state == "majority"
                      else {"TN": 6, "FP": 1, "FN": 2, "TP": 3}), (state, counts)

    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / (state + ".webp")
    fig.savefig(p, format="webp", facecolor=CANVAS, dpi=100)
    plt.close(fig)
    print("saved", p.name, counts)


for s in ("majority", "rule-30"):
    draw(s)

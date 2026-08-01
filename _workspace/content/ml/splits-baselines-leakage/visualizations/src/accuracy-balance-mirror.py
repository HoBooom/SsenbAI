#!/usr/bin/env python3
"""accuracy-balance-mirror — 같은 예측을 accuracy vs balanced accuracy로 다르게 요약.

상태: most-frequent / stratified.
왼쪽: 클래스별 recall 막대 2개(class 0, class 1). 오른쪽: metric 판독값 두 개
"accuracy" / "balanced accuracy = mean(recall_0, recall_1)".
most-frequent: class0 recall=0.000 이 bal_acc를 0.500으로 끌어내림(acc 0.629에도 불구)을
ORANGE로 강조. WDBC test_size=0.25 stratify seed42 측정값(venv sklearn):
  most-frequent: acc=0.629 bal=0.500 (r0=0.000 r1=1.000)
  stratified:    acc=0.517 bal=0.477 (r0=0.321 r1=0.633)

디자인: tools/viz/DESIGN.md — 각진·고대비·정사각·볼드·중앙정렬.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en)의 두 번째 인자로 보존하며
VIZ_LANG=en으로 재실행하면 영어 자산이 나온다.
16x9 데이터좌표 = 1280x720 고정.
실행: .venv/bin/python accuracy-balance-mirror.py → ../frames/accuracy-balance-mirror/{state}.webp
"""
from pathlib import Path

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L, use_korean_font  # noqa: E402

use_korean_font()
plt.rcParams["axes.unicode_minus"] = False

CANVAS = "#ffffff"
INK = "#37352f"
PRIMARY = "#2a6fdb"; PRIMARY_FILL = "#e3ecfb"
ORANGE = "#e07b16"; ORANGE_FILL = "#f8e8d4"
MUTED = "#787774"; FAINT = "#D3D1CB"

OUT = Path(__file__).resolve().parent.parent / "frames" / "accuracy-balance-mirror"

DATA = {
    "most-frequent": dict(r0=0.000, r1=1.000, acc=0.629, bal=0.500),
    "stratified":    dict(r0=0.321, r1=0.633, acc=0.517, bal=0.477),
}


def render(state):
    d = DATA[state]
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 16); ax.set_ylim(0, 9); ax.axis("off")

    # 제목
    ax.text(8, 8.35, L("정확도 vs 균형 정확도", "accuracy vs balanced accuracy"), ha="center", va="center",
            fontsize=25, color=INK, fontweight="bold")
    ax.text(8, 7.65, L("WDBC test · DummyClassifier '%s'", "DummyClassifier '%s' on WDBC test") % state, ha="center",
            va="center", fontsize=14, color=MUTED, fontweight="bold")

    # ---- 왼쪽: 클래스 recall 막대 2개 ----
    # 막대 영역: x 1.6..7.2, base y=1.6, 높이 스케일 5.0 (recall 0..1)
    base_y = 1.6
    scale = 4.8
    bar_w = 1.5
    xs = [2.6, 5.2]
    r0_hi = (state == "most-frequent")   # class0 recall=0.000 강조
    vals = [d["r0"], d["r1"]]
    labs = [L("클래스 0", "class 0"), L("클래스 1", "class 1")]
    ax.text(4.35, base_y + scale + 0.95, L("클래스별 재현율", "per-class recall"), ha="center",
            va="center", fontsize=15, color=INK, fontweight="bold")

    # 세로 축 눈금 1.0 기준선
    ax.plot([1.7, 6.7], [base_y + scale, base_y + scale], color=FAINT, lw=1.4,
            zorder=1)
    ax.text(1.55, base_y + scale, "1.0", ha="right", va="center", fontsize=12,
            color=MUTED, fontweight="bold")
    ax.plot([1.7, 6.7], [base_y, base_y], color=INK, lw=2.4, zorder=1)
    ax.text(1.55, base_y, "0.0", ha="right", va="center", fontsize=12,
            color=MUTED, fontweight="bold")

    for i, (x, v, lab) in enumerate(zip(xs, vals, labs)):
        is_zero_hi = (i == 0 and r0_hi)
        edge = ORANGE if is_zero_hi else PRIMARY
        face = ORANGE_FILL if is_zero_hi else PRIMARY_FILL
        h = v * scale
        if h > 0.01:
            ax.add_patch(Rectangle((x, base_y), bar_w, h, facecolor=face,
                                   edgecolor=edge, linewidth=2.8, zorder=2,
                                   joinstyle="miter"))
        else:
            # 0 값: 바닥에 굵은 강조선
            ax.plot([x, x + bar_w], [base_y, base_y], color=edge, lw=4.0, zorder=3)
        ax.text(x + bar_w / 2, base_y + h + 0.28, "%.3f" % v, ha="center",
                va="bottom", fontsize=18, color=edge, fontweight="bold")
        ax.text(x + bar_w / 2, base_y - 0.35, lab, ha="center", va="top",
                fontsize=14, color=INK, fontweight="bold")

    # ---- 오른쪽: metric 판독 박스 2개 ----
    bx = 8.6; bw = 6.4
    # accuracy
    ax.add_patch(Rectangle((bx, 4.55), bw, 2.0, facecolor=CANVAS, edgecolor=INK,
                           linewidth=2.4, zorder=2, joinstyle="miter"))
    ax.text(bx + 0.35, 5.95, L("정확도(accuracy)", "accuracy"), ha="left", va="center", fontsize=17,
            color=MUTED, fontweight="bold")
    ax.text(bx + bw - 0.4, 5.2, "%.3f" % d["acc"], ha="right", va="center",
            fontsize=34, color=INK, fontweight="bold")
    ax.text(bx + 0.35, 5.0, L("맞힌 수 / 전체", "hits / all"), ha="left", va="center", fontsize=12,
            color=MUTED, fontweight="bold")

    # balanced accuracy
    bal_edge = ORANGE if state == "most-frequent" else PRIMARY
    bal_face = ORANGE_FILL if state == "most-frequent" else PRIMARY_FILL
    ax.add_patch(Rectangle((bx, 1.7), bw, 2.4, facecolor=bal_face,
                           edgecolor=bal_edge, linewidth=2.9, zorder=2,
                           joinstyle="miter"))
    ax.text(bx + 0.35, 3.6, L("균형 정확도(balanced accuracy)", "balanced accuracy"), ha="left", va="center",
            fontsize=17, color=bal_edge, fontweight="bold")
    ax.text(bx + 0.35, 3.05, r"$= \mathrm{mean}(r_0,\,r_1)$", ha="left",
            va="center", fontsize=15, color=MUTED, fontweight="bold")
    ax.text(bx + bw - 0.4, 2.5, "%.3f" % d["bal"], ha="right", va="center",
            fontsize=34, color=bal_edge, fontweight="bold")
    ax.text(bx + 0.35, 2.15,
            r"$= \frac{%.3f + %.3f}{2}$" % (d["r0"], d["r1"]),
            ha="left", va="center", fontsize=15, color=bal_edge,
            fontweight="bold")

    # most-frequent 강조 캡션 (막대 라벨 아래 여백)
    if state == "most-frequent":
        ax.text(8, 0.5, L("클래스 0 재현율 0.000이 균형 정확도를 0.500으로 끌어내립니다",
                  "class 0 recall = 0.000 pulls balanced accuracy to 0.500"),
                ha="center", va="center", fontsize=14.5, color=ORANGE,
                fontweight="bold")

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", dpi=100, facecolor=CANVAS)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    for s in ["most-frequent", "stratified"]:
        render(s)

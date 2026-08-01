#!/usr/bin/env python3
"""expanding-vs-rolling — 확장 창 vs 롤링 창 시계열 교차검증 2상태 프레임.

상태: expanding / rolling.
3개 fold를 세로로 쌓아 각각 index 0..12 타임라인에 TRAIN(파랑)·GAP(faint, 1단위)·
VALID(주황, 2단위) 세그먼트를 그린다. 검증 블록 2단위 + gap 1단위는 고정.
- expanding: fold마다 train 시작은 항상 0, 끝만 커진다  ("start fixed").
- rolling  : 고정 길이 train 창이 오른쪽으로 슬라이드, 시작도 이동  ("start moves").
디자인: tools/viz/DESIGN.md — 각진·고대비 굵은 잉크 테두리·강조 위계·가운데 정렬.
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en)의 두 번째 인자로 보존하며
VIZ_LANG=en으로 재실행하면 영어 자산이 나온다.
1280x720 고정, bbox_inches 미사용.
실행: python3 expanding-vs-rolling.py  → ../frames/expanding-vs-rolling/{state}.webp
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

OUT = Path(__file__).resolve().parent.parent / "frames" / "expanding-vs-rolling"

# fold -> (train_start, train_end). gap = 1단위, valid = 2단위 (고정).
FOLDS = {
    "expanding": [(0, 4), (0, 6), (0, 8)],
    "rolling": [(0, 4), (2, 6), (4, 8)],
}
IDX_MAX = 12

# index -> x 매핑: 0..12 -> 2.2..15.0
XL, XR = 2.2, 15.0


def ix(i):
    return XL + i / IDX_MAX * (XR - XL)


def seg(ax, i0, i1, y, h, fill, edge, lw=2.6):
    ax.add_patch(Rectangle((ix(i0), y - h / 2), ix(i1) - ix(i0), h, facecolor=fill,
                           edgecolor=edge, linewidth=lw, zorder=2, joinstyle="miter"))


def render(state):
    folds = FOLDS[state]
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor(CANVAS)

    title = L("확장 창(expanding window)", "EXPANDING WINDOW") if state == "expanding" \
        else L("이동 창(rolling window)", "ROLLING WINDOW")
    ax.text(8.0, 8.35, title, ha="center", va="center", fontsize=23,
            color=INK, fontweight="bold")
    tag = L("시작 고정  (학습은 항상 0에서 시작)",
            "start fixed  (train always begins at 0)") if state == "expanding" \
        else L("시작 이동  (고정 길이 창이 오른쪽으로 이동)",
               "start moves  (fixed-length window slides right)")
    ax.text(8.0, 7.65, tag, ha="center", va="center", fontsize=14,
            color=(PRIMARY if state == "expanding" else ORANGE), fontweight="bold")

    row_y = [6.1, 4.35, 2.6]
    h = 1.05
    for f, (ts, te) in enumerate(folds):
        y = row_y[f]
        gap_s, gap_e = te, te + 1
        val_s, val_e = te + 1, te + 3
        # 전체 index 옅은 베이스라인
        ax.plot([ix(0), ix(IDX_MAX)], [y, y], color=FAINT, lw=1.4, zorder=1)
        seg(ax, ts, te, y, h, PRIMARY_FILL, PRIMARY, 2.8)
        seg(ax, gap_s, gap_e, y, h, CANVAS, FAINT, 2.0)
        seg(ax, val_s, val_e, y, h, ORANGE_FILL, ORANGE, 2.8)
        # 세그먼트 라벨
        ax.text((ix(ts) + ix(te)) / 2, y, L("학습", "TRAIN"), ha="center", va="center",
                fontsize=13.5, color=PRIMARY, fontweight="bold")
        ax.text((ix(gap_s) + ix(gap_e)) / 2, y, L("간격", "gap"), ha="center",
                va="center", fontsize=10.5, color=MUTED, fontweight="bold")
        ax.text((ix(val_s) + ix(val_e)) / 2, y, L("검증", "VALID"), ha="center",
                va="center", fontsize=13, color=ORANGE, fontweight="bold")
        # fold 라벨
        ax.text(1.85, y, f"fold {f + 1}", ha="right", va="center", fontsize=14,
                color=INK, fontweight="bold")
        # 시작 표시 (start 이동/고정 강조점)
        ax.plot(ix(ts), y + h / 2 + 0.28, "v", ms=10,
                color=(PRIMARY if state == "expanding" else ORANGE), zorder=4)

    # start 위치 정렬 안내 (세로 점선)
    if state == "expanding":
        ax.plot([ix(0), ix(0)], [row_y[2] - 0.9, row_y[0] + 0.9], color=PRIMARY,
                lw=2.0, ls=(0, (5, 3)), zorder=1)
        ax.text(ix(0), row_y[0] + 1.15, L("시작 = 0", "start = 0"), ha="center",
                va="bottom", fontsize=12.5, color=PRIMARY, fontweight="bold")
    else:
        for f, (ts, te) in enumerate(folds):
            # 한글 글자 높이가 커서 위 fold 상자 밑변에 닿음 — 오프셋·폰트만 미세 조정
            ax.text(ix(ts), row_y[f] + h / 2 + 0.40,
                    L("시작=%d", "start=%d") % ts, ha="center",
                    va="bottom", fontsize=11, color=ORANGE, fontweight="bold")

    # index 축 눈금 (하단)
    ax.text(8.0, 1.2, L("시간 인덱스  0 ------------------------------------> 12",
                        "time index  0 ------------------------------------> 12"),
            ha="center", va="center", fontsize=12.5, color=MUTED, fontweight="bold")

    ax.set_xlim(0, 16)
    ax.set_ylim(0, 9)
    ax.axis("off")

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", dpi=100, facecolor=CANVAS)
    plt.close(fig)
    print(f"rendered {state}.webp")


if __name__ == "__main__":
    for s in ["expanding", "rolling"]:
        render(s)

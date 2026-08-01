#!/usr/bin/env python3
"""group-stratify-tension — group exclusivity is absolute; ratio match is only approximate (2 states).

States: fold-a / fold-b.
Two gauges per state: GROUP OVERLAP (hard constraint -> must be 0) and RATIO DIFF
(soft target -> push toward 0 but rarely exactly 0).

Synthetic 8-group fixture (hardcoded; group = (size, positives)):
  g1(7,1) g2(9,5) g3(6,3) g4(11,2) g5(8,5) g6(10,3) g7(5,3) g8(12,4)
  total size 68, total pos 26.  pos-ratio per group varies 0.10..0.60.
Folds keep whole groups on one side => group overlap ALWAYS 0.
  fold-a: TEST groups = {g4, g8}      -> test ratio 6/23=0.261, train 20/45=0.444, diff = 0.18 (large, ORANGE)
  fold-b: TEST groups = {g1, g2, g6}  -> test ratio 9/26=0.346, train 17/42=0.405, diff = 0.06 (small, muted)
(Values computed in-script below; displayed rounded to 2 decimals.)
자산 텍스트는 한국어 기본(DESIGN §3-1) — 영어 원문은 L(ko, en)의 두 번째 인자로 보존하며
VIZ_LANG=en으로 재실행하면 영어 자산이 나온다.
1280x720 px.
Run: .venv/bin/python group-stratify-tension.py -> ../frames/group-stratify-tension/{state}.webp
"""
from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrow
from matplotlib.lines import Line2D

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L, use_korean_font  # noqa: E402

use_korean_font()
plt.rcParams["axes.unicode_minus"] = False

CANVAS = "#ffffff"; INK = "#37352f"
PRIMARY = "#2a6fdb"; PRIMARY_FILL = "#e3ecfb"
ORANGE = "#e07b16"; ORANGE_FILL = "#f8e8d4"
MUTED = "#787774"; FAINT = "#D3D1CB"; FAINT_FILL = "#F7F6F3"

OUT = Path(__file__).resolve().parent.parent / "frames" / "group-stratify-tension"

GROUPS = {"g1": (7, 1), "g2": (9, 5), "g3": (6, 3), "g4": (11, 2),
          "g5": (8, 5), "g6": (10, 3), "g7": (5, 3), "g8": (12, 4)}
FOLDS = {"fold-a": ["g4", "g8"], "fold-b": ["g1", "g2", "g6"]}
DIFF_MAX = 0.30  # gauge scale


def ratios(test_groups):
    ts = sum(GROUPS[g][0] for g in test_groups)
    tp = sum(GROUPS[g][1] for g in test_groups)
    trs = sum(GROUPS[g][0] for g in GROUPS) - ts
    trp = sum(GROUPS[g][1] for g in GROUPS) - tp
    return tp / ts, trp / trs


def render(state):
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 16); ax.set_ylim(0, 9); ax.set_aspect("auto"); ax.axis("off")

    test_groups = FOLDS[state]
    te_r, tr_r = ratios(test_groups)
    diff = round(abs(te_r - tr_r), 2)

    ax.text(8.0, 8.35,
            L("%s   (테스트 그룹 = {%s})", "%s   (TEST groups = {%s})")
            % (state, ", ".join(test_groups)),
            ha="center", va="center", fontsize=24, color=INK, fontweight="bold")
    ax.text(8.0, 7.65,
            L("그룹 배타성: 강한 제약   |   비율 일치: 느슨한 목표",
              "group exclusivity: hard constraint   |   ratio match: soft target"),
            ha="center", va="center", fontsize=14.5, color=MUTED)

    # ---- Gauge 1: GROUP OVERLAP (always 0 -> PASS) ----
    gx, gy, gw, gh = 1.2, 3.3, 6.3, 2.9
    ax.add_patch(Rectangle((gx, gy), gw, gh, facecolor=PRIMARY_FILL, edgecolor=PRIMARY,
                           linewidth=3.0, joinstyle="miter"))
    ax.text(gx + gw / 2, gy + gh - 0.55, L("그룹 겹침", "GROUP OVERLAP"),
            ha="center", va="center",
            fontsize=17, color=PRIMARY, fontweight="bold")
    ax.text(gx + gw / 2, gy + gh / 2 - 0.25, "0", ha="center", va="center",
            fontsize=66, color=PRIMARY, fontweight="bold")
    ax.text(gx + gw / 2, gy + 0.5, L("통과: 겹침 = 0", "PASS: overlap = 0"),
            ha="center", va="center",
            fontsize=16, color=PRIMARY, fontweight="bold")

    # ---- Gauge 2: RATIO DIFF (soft, non-zero) ----
    bx, by, bw, bh = 8.5, 4.1, 6.3, 1.15
    ax.text(bx + bw / 2, by + bh + 1.4, L("비율 차이", "RATIO DIFF"),
            ha="center", va="center",
            fontsize=17, color=INK, fontweight="bold")
    ax.text(bx + bw / 2, by + bh + 0.72,
            L(r"목표: 차이 $\rightarrow$ 0 (근사)",
              r"target: diff $\rightarrow$ 0 (approx)"), ha="center", va="center",
            fontsize=13.5, color=MUTED)
    # track
    ax.add_patch(Rectangle((bx, by), bw, bh, facecolor=FAINT_FILL, edgecolor=INK,
                           linewidth=2.4, joinstyle="miter"))
    frac = min(diff / DIFF_MAX, 1.0)
    fill_col = ORANGE if diff >= 0.12 else MUTED
    ax.add_patch(Rectangle((bx, by), bw * frac, bh, facecolor=ORANGE_FILL,
                           edgecolor=fill_col, linewidth=2.8, joinstyle="miter"))
    # target tick at 0 (left edge)
    ax.add_line(Line2D([bx, bx], [by - 0.28, by + bh + 0.28], color=PRIMARY, lw=3.0))
    ax.text(bx, by - 0.55, "0", ha="center", va="top", fontsize=13,
            color=PRIMARY, fontweight="bold")
    ax.text(bx + bw, by - 0.55, f"{DIFF_MAX:.2f}", ha="center", va="top",
            fontsize=13, color=MUTED)
    # value marker
    ax.add_line(Line2D([bx + bw * frac, bx + bw * frac], [by - 0.28, by + bh + 0.28],
                       color=fill_col, lw=3.4))
    ax.text(bx + bw / 2, by - 1.35,
            L("차이 = %.2f", "diff = %.2f") % diff, ha="center", va="center",
            fontsize=26, color=fill_col, fontweight="bold")
    ax.text(bx + bw / 2, by - 2.05,
            L("학습 양성 비율 %.3f  vs  테스트 양성 비율 %.3f",
              "train pos %.3f  vs  test pos %.3f") % (tr_r, te_r),
            ha="center", va="center",
            fontsize=13.5, color=MUTED)

    # bottom takeaway
    ax.text(8.0, 0.55,
            L("겹침은 반드시 0이어야 하고, 비율 차이는 줄이되 0에 닿을 필요는 없습니다",
              "overlap must be 0; ratio diff can shrink but need not reach 0"),
            ha="center", va="center", fontsize=14.5, color=INK, fontweight="bold")

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{state}.webp", format="webp", dpi=100, facecolor=CANVAS)
    plt.close(fig)
    print(f"rendered {state}.webp  diff={diff:.2f}")


if __name__ == "__main__":
    for s in ["fold-a", "fold-b"]:
        render(s)

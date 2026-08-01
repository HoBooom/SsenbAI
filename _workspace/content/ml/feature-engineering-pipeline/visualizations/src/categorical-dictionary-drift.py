#!/usr/bin/env python3
"""categorical-dictionary-drift — 범주 사전 drift로 unknown이 급증한다.

난점: 인코더는 학습 시점의 범주 사전으로 고정되므로, 업스트림 코드 배포로 새 범주가
      유입되면 unknown 비율이 급증한다. 결과 라벨을 기다리지 않아도 이 신호로 조기 감지가 가능하다.
표현: 주간 버킷 x축에 known/rare/unknown 누적 막대(%)를 쌓고, 배포 주간의 unknown 급증을
      ORANGE로 대비한다. 상태는 baseline/deploy/after 국면을 각각 강조한다.
출처: feature-engineering-pipeline / categorical-encoding 섹션.
자산 텍스트는 한국어 기본(tools/viz/DESIGN.md §3-1) — 영어 원문은 L(ko, en)에 보존.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import matplotlib
matplotlib.use("Agg")
from matplotlib.patches import Rectangle  # noqa: E402
import tableframe as T  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L  # noqa: E402

VIZ_ID = "categorical-dictionary-drift"
OUT = Path(__file__).resolve().parent.parent / "frames" / VIZ_ID

# week bucket -> (known, rare, unknown) percent, deploy at W3
WEEKS = ["W1", "W2", "W3", "W4", "W5"]
DATA = {
    "W1": (85, 10, 5),
    "W2": (85, 10, 5),
    "W3": (55, 15, 30),
    "W4": (60, 15, 25),
    "W5": (60, 15, 25),
}
# which weeks each state emphasizes
FOCUS = {
    "baseline": {"W1", "W2"},
    "deploy": {"W3"},
    "after": {"W4", "W5"},
}
RARE_FILL = "#F7F6F3"


def render(state):
    fig, ax = T.canvas()
    T.title(ax, L("범주 사전 drift : 배포와 함께 unknown 비율이 급증합니다",
                  "category dictionary drift : unknown share spikes on deploy"))
    focus = FOCUS[state]

    y0 = 16          # baseline y
    span = 60.0      # 100% -> 60 units
    x_left = 14
    bar_w = 10
    gap = ((92 - x_left) - len(WEEKS) * bar_w) / (len(WEEKS) - 1)

    # axis
    ax.plot([x_left - 3, 92], [y0, y0], color=T.INK, linewidth=2.0, zorder=2)
    ax.plot([x_left - 3, x_left - 3], [y0, y0 + span], color=T.INK, linewidth=2.0,
            zorder=2)
    for pct in (0, 50, 100):
        yy = y0 + span * pct / 100
        ax.text(x_left - 5, yy, f"{pct}%", ha="right", va="center", fontsize=11,
                color=T.MUTED, fontfamily=T.MONO, zorder=3)

    for wi, wk in enumerate(WEEKS):
        known, rare, unknown = DATA[wk]
        bx = x_left + wi * (bar_w + gap)
        active = wk in focus
        dim = not active
        deploy_wk = (state == "deploy" and wk == "W3")

        segs = [
            ("known", known, T.PRIMARY_FILL, T.PRIMARY),
            ("rare", rare, RARE_FILL, T.MUTED),
            ("unknown", unknown, T.ORANGE_FILL, T.ORANGE),
        ]
        cy = y0
        for name, pct, fill, edge in segs:
            h = span * pct / 100
            if name == "unknown" and deploy_wk:
                face = T.ORANGE          # solid ORANGE for the deploy spike
                ecol = T.ORANGE
                tcol = T.CANVAS
                lw = 2.6
            elif dim:
                face = T.CANVAS if name != "known" else "#F7F6F3"
                ecol = T.FAINT
                tcol = T.MUTED
                lw = 1.6
            else:
                face = fill
                ecol = edge
                tcol = edge if name != "known" else T.PRIMARY
                lw = 2.4
            ax.add_patch(Rectangle((bx, cy), bar_w, h, facecolor=face,
                                   edgecolor=ecol, linewidth=lw, zorder=3,
                                   joinstyle="miter"))
            if h >= 6:
                ax.text(bx + bar_w / 2, cy + h / 2, f"{pct}", ha="center",
                        va="center", fontsize=11.5, color=tcol, fontfamily=T.MONO,
                        fontweight="bold", zorder=4)
            else:
                ax.text(bx + bar_w + 1.0, cy + h / 2, f"{pct}", ha="left",
                        va="center", fontsize=10.5, color=tcol, fontfamily=T.MONO,
                        fontweight="bold", zorder=4)
            cy += h
        # week label
        lab_col = T.PRIMARY if active else T.MUTED
        ax.text(bx + bar_w / 2, y0 - 4.0, wk, ha="center", va="center",
                fontsize=13, color=lab_col, fontfamily=T.MONO,
                fontweight="bold" if active else "normal", zorder=4)
        if wk == "W3":
            ax.text(bx + bar_w / 2, y0 - 8.5, L("배포", "deploy"), ha="center", va="center",
                    fontsize=10.5, color=T.ORANGE if state != "baseline" else T.MUTED,
                    fontfamily=T.MONO, fontweight="bold", zorder=4)
        if state == "deploy" and deploy_wk:
            ax.annotate("", xy=(bx + bar_w / 2, y0 + span + 3),
                        xytext=(bx + bar_w / 2, y0 + span + 11),
                        arrowprops=dict(arrowstyle="-|>", color=T.ORANGE, lw=2.4),
                        zorder=5)

    # legend
    lx, ly = 60, 82
    for i, (name, fill, edge) in enumerate([
            ("known", T.PRIMARY_FILL, T.PRIMARY),
            ("rare", RARE_FILL, T.MUTED),
            ("unknown", T.ORANGE_FILL, T.ORANGE)]):
        yy = ly - i * 5
        ax.add_patch(Rectangle((lx, yy), 3, 3, facecolor=fill, edgecolor=edge,
                               linewidth=2.0, zorder=3, joinstyle="miter"))
        ax.text(lx + 4.5, yy + 1.5, name, ha="left", va="center", fontsize=12,
                color=T.INK, fontfamily=T.MONO, zorder=3)
    T.save(fig, OUT, state)


if __name__ == "__main__":
    for s in ["baseline", "deploy", "after"]:
        render(s)

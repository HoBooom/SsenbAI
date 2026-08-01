import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL, L
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")

VID = "evidence-gap-bridges"

NODES = [
    (2.0, L("1994년\n수집", "1994\ncollection")),
    (6.0, L("UCI\n교육용 과제", "UCI\neducation task")),
    (10.0, L("모델\n시연", "model\ndemo")),
    (14.0, L("고위험\n의사결정", "high-risk\ndecision")),
]
NY = 4.2
NW, NH = 2.6, 1.7
BRIDGE_LABELS = [
    L("출처 인용\n+ DOI", "cited source\n+ DOI"),
    L("CC BY\n라이선스", "CC BY\nlicense"),
    L("법무 + slice\n증거", "legal + slice\nevidence"),
]

def node(ax, cx, label, active):
    face = PRIMARY_FILL if active else "#ffffff"
    edge = PRIMARY if active else INK
    ax.add_patch(Rectangle((cx-NW/2, NY-NH/2), NW, NH, facecolor=face, edgecolor=edge,
                           linewidth=2.2, joinstyle="miter", zorder=3))
    ax.text(cx, NY, label, ha="center", va="center", fontsize=15, color=INK,
            fontweight="bold", zorder=4)

def bridge(ax, x0, x1, label, status):
    # deck between two node edges at y = NY
    y = NY
    if status == "ok":
        col = PRIMARY
        ax.add_patch(Rectangle((x0, y-0.14), x1-x0, 0.28, facecolor=PRIMARY_FILL,
                               edgecolor=col, linewidth=2.2, joinstyle="miter", zorder=2))
        # pylons
        for px in (x0+0.15, x1-0.15):
            ax.plot([px, px], [y-0.14, y-0.85], color=col, lw=2.0, zorder=2)
        ax.text((x0+x1)/2, y+1.75, label, ha="center", va="center", fontsize=13,
                color=INK, fontweight="bold", zorder=4)
        ax.text((x0+x1)/2, y-1.15, L("건널 수 있음", "crossable"),
                ha="center", va="center", fontsize=13,
                color=PRIMARY, fontweight="bold", zorder=4)
    elif status == "pending":
        col = MUTED
        ax.add_patch(Rectangle((x0, y-0.14), x1-x0, 0.28, facecolor="#ffffff",
                               edgecolor=col, linewidth=2.2, linestyle=(0,(4,3)),
                               joinstyle="miter", zorder=2))
        for px in (x0+0.15, x1-0.15):
            ax.plot([px, px], [y-0.14, y-0.85], color=col, lw=2.0, zorder=2)
        ax.text((x0+x1)/2, y+1.75, label, ha="center", va="center", fontsize=13,
                color=INK, fontweight="bold", zorder=4)
        ax.text((x0+x1)/2, y-1.15, L("승인 1건 필요", "1 approval needed"),
                ha="center", va="center",
                fontsize=13, color=MUTED, fontweight="bold", zorder=4)
    else:  # broken or stop
        col = ORANGE
        mid = (x0+x1)/2
        gap = 0.30
        # two half-decks tilted down toward the gap
        ax.plot([x0, mid-gap], [y, y-0.30], color=col, lw=3.0, zorder=2)
        ax.plot([mid+gap, x1], [y-0.30, y], color=col, lw=3.0, zorder=2)
        # jagged break
        ax.plot([mid-gap, mid-0.10, mid+0.10, mid+gap],
                [y-0.30, y-0.62, y-0.02, y-0.30], color=col, lw=2.2, zorder=2)
        for px in (x0+0.15, x1-0.15):
            ax.plot([px, px], [y, y-0.85], color=col, lw=2.0, zorder=2)
        ax.text(mid, y+1.75, label, ha="center", va="center", fontsize=13,
                color=INK, fontweight="bold", zorder=4)
        if status == "stop":
            # hard-block badge sitting in the gap
            ax.add_patch(Rectangle((mid-0.62, y+0.15), 1.24, 0.62, facecolor=ORANGE_FILL,
                                   edgecolor=ORANGE, linewidth=2.2, joinstyle="miter", zorder=5))
            ax.text(mid, y+0.46, "STOP", ha="center", va="center", fontsize=14,
                    color=ORANGE, fontweight="bold", zorder=6)
            ax.text(mid, y-1.15, L("차단\n건널 수 없음", "BLOCKED\nno crossing"),
                    ha="center", va="center",
                    fontsize=13, color=ORANGE, fontweight="bold", zorder=4)
        else:
            ax.text(mid, y-1.15, L("끊김\n증거가 더 필요", "BROKEN\nneeds more evidence"),
                    ha="center", va="center",
                    fontsize=13, color=ORANGE, fontweight="bold", zorder=4)

def render(state, subtitle, active_idx, statuses):
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS); ax.axis("off")
    ax.set_xlim(0, 16); ax.set_ylim(0, 9)
    ax.text(8, 8.2, L("증거의 다리: 어떤 간극을 건너도 되는지는 용도가 정합니다",
                      "Evidence bridges: purpose decides which gaps you may cross"),
            ha="center", va="center", fontsize=19, color=INK, fontweight="bold")
    ax.text(8, 7.5, subtitle, ha="center", va="center", fontsize=15, color=MUTED,
            fontweight="bold")
    for i, (cx, label) in enumerate(NODES):
        node(ax, cx, label, i <= active_idx)
    if statuses[-1] == "stop":
        cx = NODES[-1][0]
        ax.add_patch(Rectangle((cx-NW/2, NY-NH/2), NW, NH, facecolor=ORANGE_FILL,
                               edgecolor=ORANGE, linewidth=2.6, joinstyle="miter", zorder=3))
        ax.text(cx, NY, NODES[-1][1], ha="center", va="center", fontsize=15,
                color=INK, fontweight="bold", zorder=4)
    for i in range(3):
        x0 = NODES[i][0] + NW/2
        x1 = NODES[i+1][0] - NW/2
        bridge(ax, x0, x1, BRIDGE_LABELS[i], statuses[i])
    ax.text(8, 1.4, L("CC BY 라이선스와 높은 지표만으로는 마지막 다리를 건너지 못합니다",
                      "CC BY license and high metrics do not cross the last bridge"),
            ha="center", va="center", fontsize=14, color=INK, fontweight="bold",
            bbox=dict(boxstyle="square,pad=0.5", facecolor="#ffffff", edgecolor=INK, linewidth=1.6))
    p = OUT/"frames"/VID/f"{state}.webp"; p.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(p, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
    from PIL import Image
    assert Image.open(p).size == (1280, 720), Image.open(p).size
    print(str(p), Image.open(p).size)

render("demo", L("용도 = 모델 시연", "purpose = model demo"), 2, ["ok", "ok", "broken"])
render("low-risk", L("용도 = 저위험 연구", "purpose = low-risk study"), 2, ["ok", "ok", "pending"])
render("high-risk", L("용도 = 고위험 의사결정", "purpose = high-risk decision"), 2, ["ok", "ok", "stop"])

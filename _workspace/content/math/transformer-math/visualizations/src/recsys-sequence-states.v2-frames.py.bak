#!/usr/bin/env python3
"""recsys-sequence-states — 추천에서 토큰=아이템, 위치=행동 순서라는 대응을 3상태로.

8.6 md 설계 메모: 사용자의 아이템 시청 기록이 시간 순서 토큰으로 나열되고, 최근 SF
아이템들이 다음 추천 토큰에 강하게 연결되는 attention heatmap.
설계: 시청 기록 [drama, sf-1, comedy, sf-2, sf-3] + 다음 아이템 질문 next?.
next? 행의 가중치는 설명용 고정값 [0.04, 0.18, 0.06, 0.30, 0.42] (합 = 1).
상태:
  history   : 시간 순서로 늘어놓은 시청 기록 — 아이템의 문장
  as-tokens : 아이템 embedding + 순서(위치) — LLM 입력과 같은 꼴
  attention : next? 의 attention — 최근 SF 아이템들에 가중치가 몰림
3상태 공통 캔버스(bbox_inches 미사용 — 크기 고정 1280x720). 프레임 안 한글 없음.
실행: tools/viz/.venv/bin/python _workspace/content/math/transformer-math/visualizations/src/recsys-sequence-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle
from vizstyle import CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY, PRIMARY_FILL

OUT = Path(__file__).resolve().parent.parent / "frames" / "recsys-sequence-states"
OUT.mkdir(parents=True, exist_ok=True)

ITEMS = ["drama", "sf-1", "comedy", "sf-2", "sf-3"]
SF = {1, 3, 4}
WNEXT = [0.04, 0.18, 0.06, 0.30, 0.42]
CMAP = mcolors.LinearSegmentedColormap.from_list("blues", ["#ffffff", PRIMARY])

BW, BH = 1.72, 1.0
GAP = 0.24
X0 = 0.95
YROW = 3.5


def base():
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.axis("off")
    ax.set_aspect("equal")
    ax.set_xlim(0, 12.8)
    ax.set_ylim(0, 7.2)
    return f, ax


def title(ax, main, sub):
    ax.text(6.4, 6.85, main, ha="center", va="center", fontsize=22,
            color=PRIMARY, fontweight="bold")
    ax.text(6.4, 6.34, sub, ha="center", va="center", fontsize=14.5, color=MUTED)


def item_box(ax, i, y=YROW, face=None, edge=None, sub=None):
    x = X0 + i * (BW + GAP)
    if i < len(ITEMS):
        name = ITEMS[i]
        face = face or (ORANGE_FILL if i in SF else PRIMARY_FILL)
        edge = edge or (ORANGE if i in SF else PRIMARY)
    else:
        name = "next?"
        face = face or "#fff"
        edge = edge or INK
    ax.add_patch(Rectangle((x, y), BW, BH, facecolor=face, edgecolor=edge,
                           linewidth=2.6, zorder=2, joinstyle="miter"))
    ax.text(x + BW / 2, y + BH / 2, name, ha="center", va="center", fontsize=15,
            color=INK, fontweight="bold", zorder=3)
    if sub:
        ax.text(x + BW / 2, y - 0.32, sub, ha="center", va="center",
                fontsize=11.5, color=MUTED, fontweight="bold")
    return x


def render_history():
    f, ax = base()
    title(ax, "a watch history is a sentence of items",
          "orange = SF titles the user watched — the last slot asks: what comes next?")
    for i in range(6):
        item_box(ax, i, sub=f"t = {i}" if i < 5 else "predict")
    ax.annotate("", xy=(12.1, 2.55), xytext=(0.95, 2.55),
                arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=2.0))
    ax.text(6.4, 2.2, "time order (old -> recent)", ha="center", va="center",
            fontsize=12.5, color=MUTED)
    ax.text(6.4, 1.25, "same shape as a text sequence — items instead of words",
            ha="center", va="center", fontsize=14.5, color=MUTED)
    f.savefig(OUT / "history.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered history.webp")


def render_as_tokens():
    f, ax = base()
    title(ax, "token = item embedding,  position = action order",
          "the LLM recipe, reused — nothing in the formula says 'word'")
    for i in range(6):
        x = item_box(ax, i, sub=f"+ pos {i}" if i < 5 else "+ pos 5")
        # small vector bars under each box
        for k, h in enumerate([0.34, 0.5, 0.28]):
            ax.add_patch(Rectangle((x + 0.32 + k * 0.4, 2.28), 0.26, h,
                                   facecolor=PRIMARY_FILL, edgecolor=PRIMARY,
                                   linewidth=1.6, zorder=2))
    ax.text(6.4, 1.7, "each item id -> embedding vector (lookup, exactly like word tokens)",
            ha="center", va="center", fontsize=13.5, color=MUTED)
    ax.text(6.4, 1.1, "causal mask fits naturally: predict the next item from the past only",
            ha="center", va="center", fontsize=13.5, color=MUTED)
    f.savefig(OUT / "as-tokens.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered as-tokens.webp")


def render_attention():
    f, ax = base()
    title(ax, "next?  attends to the recent SF titles",
          "attention weights of the prediction slot — recent SF gets 0.30 + 0.42")
    qx = item_box(ax, 5)
    for i in range(5):
        w = WNEXT[i]
        x = X0 + i * (BW + GAP)
        item_box(ax, i)
        # weight cell under each history item
        face = CMAP(min(w / 0.45, 1.0))
        tcol = "#ffffff" if w > 0.25 else INK
        ax.add_patch(Rectangle((x + BW / 2 - 0.55, 2.2), 1.1, 0.72,
                               facecolor=face, edgecolor=FAINT, linewidth=1.4,
                               zorder=2, joinstyle="miter"))
        ax.text(x + BW / 2, 2.56, f"{w:.2f}", ha="center", va="center",
                fontsize=13, color=tcol, fontweight="bold", zorder=3)
        # arrow from next? to item, thickness by weight
        ax.add_patch(FancyArrowPatch((qx + BW / 2, YROW + BH + 0.08),
                                     (x + BW / 2, YROW + BH + 0.08),
                                     connectionstyle=f"arc3,rad={0.24 + 0.05 * i}",
                                     arrowstyle="-|>", mutation_scale=13,
                                     color=ORANGE if i in SF else FAINT,
                                     lw=1.2 + 6.0 * w, zorder=5))
    ax.text(6.4, 1.35, "weights sum to 1 — 'what should I recommend?' = a weighted look at the past",
            ha="center", va="center", fontsize=14, color=MUTED)
    f.savefig(OUT / "attention.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered attention.webp")


if __name__ == "__main__":
    render_history()
    render_as_tokens()
    render_attention()

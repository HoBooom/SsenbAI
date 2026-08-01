#!/usr/bin/env python3
"""embedding-lookup-states — 토큰 번호가 계산값이 아니라 embedding table의 '주소'임을 3상태로.

8.1 md 설계 메모: 프레임1 토큰 문자열 -> 정수 id 표, 프레임2 id가 embedding table의
행을 가리키는 화살표, 프레임3 선택된 행들이 문장 순서대로 쌓인 행렬.
본문 결속: 토큰 id [2, 4, 2] · 5행 4열 테이블(본문 예시는 5행이며, 차원은 §1 코드의
PE(d=4) 값과 결속하기 위해 4열로 맞춤). 같은 토큰 2가 두 번 -> 같은 행이 두 번.
상태:
  tokens-to-ids : "the cat the" -> [2, 4, 2]
  table-lookup  : id가 테이블의 2번·4번 행을 가리킴(행 강조)
  stacked       : 꺼낸 행들이 순서대로 쌓인 3x4 행렬 — pos 0/2 행이 동일
3상태 공통 캔버스(xlim/ylim 고정, bbox_inches 미사용 — 크기 고정 1280x720). 프레임 안 한글 없음.
실행: tools/viz/.venv/bin/python _workspace/content/math/transformer-math/visualizations/src/embedding-lookup-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
from vizstyle import CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY, PRIMARY_FILL, sq

OUT = Path(__file__).resolve().parent.parent / "frames" / "embedding-lookup-states"
OUT.mkdir(parents=True, exist_ok=True)

TABLE = [
    [0.1, -0.4, 0.3, 0.2],
    [-0.7, 0.2, 0.5, -0.1],
    [0.5, -0.2, 0.8, 0.1],
    [0.4, 0.6, -0.5, 0.3],
    [-0.3, 0.9, 0.1, -0.6],
]
TOKENS = ["the", "cat", "the"]
IDS = [2, 4, 2]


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
    ax.text(6.4, 6.72, main, ha="center", va="center", fontsize=23,
            color=PRIMARY, fontweight="bold")
    ax.text(6.4, 6.18, sub, ha="center", va="center", fontsize=15, color=MUTED)


def arrow(ax, p0, p1, color=INK, lw=2.6):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=20,
                                 color=color, lw=lw, zorder=5))


def word_box(ax, x, y, w, h, text, edge=INK, face="#fff", tcol=INK, fs=19):
    from matplotlib.patches import Rectangle
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge,
                           linewidth=2.6, zorder=2, joinstyle="miter"))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            color=tcol, fontweight="bold", zorder=3)


def render_tokens_to_ids():
    f, ax = base()
    title(ax, "1)  tokens  ->  integer ids", "an id is an address, not a magnitude")
    xs = [3.0, 5.7, 8.4]
    for x, tok, tid in zip(xs, TOKENS, IDS):
        word_box(ax, x, 4.15, 1.6, 0.95, f'"{tok}"')
        arrow(ax, (x + 0.8, 4.0), (x + 0.8, 3.05))
        sq(ax, x + 0.3, 2.0, tid, s=1.0, face=PRIMARY_FILL if tid == 2 else ORANGE_FILL,
           edge=PRIMARY if tid == 2 else ORANGE, tcol=INK, fs=24)
    ax.text(6.4, 1.1, "same token  ->  same id   (id 4 is not 'bigger meaning' than id 2)",
            ha="center", va="center", fontsize=15, color=MUTED)
    f.savefig(OUT / "tokens-to-ids.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered tokens-to-ids.webp")


def draw_table(ax, x0, y0, s=0.8, hl=None):
    hl = hl or {}
    for r in range(5):
        y = y0 + (4 - r) * s
        face = hl[r][0] if r in hl else "#fff"
        edge = hl[r][1] if r in hl else FAINT
        tcol = INK if r in hl else MUTED
        ax.text(x0 - 0.42, y + s / 2, str(r), ha="center", va="center",
                fontsize=15, color=(hl[r][1] if r in hl else MUTED), fontweight="bold")
        for c in range(4):
            sq(ax, x0 + c * s, y, f"{TABLE[r][c]:g}", s=s, face=face, edge=edge,
               tcol=tcol, lw=2.6 if r in hl else 1.6, fs=14, bold=(r in hl))


def render_table_lookup():
    f, ax = base()
    title(ax, "2)  id  ->  table row lookup", "embedding table  (5 tokens x 4 dims)")
    # id column (left)
    ys = [4.6, 3.3, 2.0]
    for y, tid, tok in zip(ys, IDS, TOKENS):
        sq(ax, 1.7, y, tid, s=1.0, face=PRIMARY_FILL if tid == 2 else ORANGE_FILL,
           edge=PRIMARY if tid == 2 else ORANGE, tcol=INK, fs=24)
        ax.text(1.35, y + 0.5, f'"{tok}"', ha="right", va="center", fontsize=15, color=MUTED)
    # table (right)
    tx, ty = 7.2, 1.55
    draw_table(ax, tx, ty, s=0.8, hl={2: (PRIMARY_FILL, PRIMARY), 4: (ORANGE_FILL, ORANGE)})
    ax.text(tx + 1.6, 5.85, "row index", ha="center", va="center", fontsize=13, color=MUTED)
    # arrows id -> row
    row_y = lambda r: ty + (4 - r) * 0.8 + 0.4
    arrow(ax, (2.85, 5.1), (6.5, row_y(2)), color=PRIMARY, lw=3.0)
    arrow(ax, (2.85, 3.8), (6.5, row_y(4)), color=ORANGE, lw=3.0)
    arrow(ax, (2.85, 2.5), (6.5, row_y(2) - 0.12), color=PRIMARY, lw=3.0)
    ax.text(6.4, 0.75, "lookup = pick a row by address  (no arithmetic on the id)",
            ha="center", va="center", fontsize=15, color=MUTED)
    f.savefig(OUT / "table-lookup.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered table-lookup.webp")


def render_stacked():
    f, ax = base()
    title(ax, "3)  picked rows stacked in sentence order", "X = embeddings of [2, 4, 2]   (3 tokens x 4 dims)")
    s = 0.95
    x0, y0 = 4.9, 1.75
    rows = [TABLE[2], TABLE[4], TABLE[2]]
    cols = [(PRIMARY_FILL, PRIMARY), (ORANGE_FILL, ORANGE), (PRIMARY_FILL, PRIMARY)]
    for r, (row, (face, edge)) in enumerate(zip(rows, cols)):
        y = y0 + (2 - r) * s
        ax.text(x0 - 0.55, y + s / 2, f"pos {r}", ha="right", va="center",
                fontsize=16, color=INK, fontweight="bold")
        for c, v in enumerate(row):
            sq(ax, x0 + c * s, y, f"{v:g}", s=s, face=face, edge=edge, tcol=INK, fs=16)
    # identical-rows bracket
    bx = x0 + 4 * s + 0.35
    ax.annotate("", xy=(bx, y0 + 2 * s + s / 2), xytext=(bx, y0 + s / 2),
                arrowprops=dict(arrowstyle="<->", color=PRIMARY, lw=2.6))
    ax.text(bx + 0.25, y0 + 1.5 * s, "identical rows\n(pos 0 = pos 2)", ha="left",
            va="center", fontsize=15, color=PRIMARY, fontweight="bold")
    ax.text(6.4, 0.8, "position is NOT in these numbers yet  ->  positional encoding needed",
            ha="center", va="center", fontsize=15, color=MUTED)
    f.savefig(OUT / "stacked.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered stacked.webp")


if __name__ == "__main__":
    render_tokens_to_ids()
    render_table_lookup()
    render_stacked()

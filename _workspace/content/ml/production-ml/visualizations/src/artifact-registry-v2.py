"""ch17 viz src (self-contained, deterministic).
viz_id: artifact-registry-v2
title: Transaction source to feature snapshot lineage
states: ['source', 'customer-window', 'snapshot']
data: hardcoded below (VIZ). No network, no randomness.
run: python3 src/artifact-registry-v2.py  ->  writes ../frames/artifact-registry-v2/*.webp
"""
"""SsenbAI ch17 viz engine — deterministic schematic frame renderer.
Palette matches tools/viz/vizstyle.py. Frames are fixed 1280x720 (figsize 12.8x7.2, dpi 100,
NO bbox_inches so multi-state sizes stay identical). No Korean glyphs inside frames.
Coordinate space is fixed xlim 0..16, ylim 0..9 so every state shares the exact canvas.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, FancyBboxPatch
import numpy as np

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False

CANVAS = "#ffffff"; INK = "#1a1a1a"; PRIMARY = "#0066cc"; PRIMARY_FILL = "#dbe9fb"
ORANGE = "#e8730c"; ORANGE_FILL = "#fce4cf"; MUTED = "#6b7280"; FAINT = "#d3d8e0"
GREEN = "#2e7d32"; GREEN_FILL = "#d7ead9"; RED = "#c62828"; RED_FILL = "#f6d7d7"
YELLOW = "#b8860b"; YELLOW_FILL = "#f6ecc9"


def new_fig():
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.set_xlim(0, 16); ax.set_ylim(0, 9); ax.axis("off")
    return f, ax


def _box(ax, e):
    x, y, w, h = e["x"], e["y"], e["w"], e["h"]
    fill = e.get("fill", "#ffffff"); edge = e.get("edge", INK)
    lw = e.get("lw", 2.2); rnd = e.get("round", 0.0)
    if rnd:
        p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={rnd}",
                           facecolor=fill, edgecolor=edge, linewidth=lw, zorder=2)
    else:
        p = Rectangle((x, y), w, h, facecolor=fill, edgecolor=edge, linewidth=lw,
                      zorder=2, joinstyle="miter")
    ax.add_patch(p)
    s = e.get("s")
    if s:
        ax.text(x + w / 2, y + h / 2, s, ha=e.get("ha", "center"), va="center",
                fontsize=e.get("fs", 13), color=e.get("tc", INK),
                fontweight=e.get("fw", "bold"), zorder=3, linespacing=1.35)


def _arrow(ax, e):
    style = e.get("style", "-|>")
    ax.add_patch(FancyArrowPatch((e["x1"], e["y1"]), (e["x2"], e["y2"]),
                 arrowstyle=style, mutation_scale=e.get("ms", 16),
                 color=e.get("c", INK), lw=e.get("lw", 2.0),
                 shrinkA=e.get("sa", 2), shrinkB=e.get("sb", 2),
                 connectionstyle=e.get("cs", "arc3,rad=0"), zorder=1.5))


def _text(ax, e):
    ax.text(e["x"], e["y"], e["s"], ha=e.get("ha", "center"), va=e.get("va", "center"),
            fontsize=e.get("fs", 14), color=e.get("c", INK),
            fontweight=e.get("fw", "normal"), zorder=3, linespacing=1.35,
            family=e.get("family", "DejaVu Sans"))


def _line(ax, e):
    ax.plot([e["x1"], e["x2"]], [e["y1"], e["y2"]], color=e.get("c", INK),
            lw=e.get("lw", 1.8), ls=e.get("ls", "-"), zorder=e.get("z", 1.4),
            solid_capstyle="butt")


def _table(ax, e):
    """Grid table. e: x,y top-left, col_w list, row_h, rows (list of list of str),
    header (bool), cells fills via 'fills' (dict {(r,c):color}) and text colors 'tcols'."""
    x0, y0 = e["x"], e["y"]; col_w = e["col_w"]; rh = e["row_h"]
    rows = e["rows"]; header = e.get("header", False)
    fills = e.get("fills", {}); tcols = e.get("tcols", {})
    fs = e.get("fs", 12)
    total_w = sum(col_w)
    for r, row in enumerate(rows):
        y = y0 - r * rh
        cx = x0
        for c, val in enumerate(row):
            w = col_w[c]
            fill = fills.get((r, c), PRIMARY_FILL if (header and r == 0) else "#ffffff")
            ax.add_patch(Rectangle((cx, y - rh), w, rh, facecolor=fill, edgecolor=INK,
                         linewidth=1.4, zorder=2, joinstyle="miter"))
            fw = "bold" if (header and r == 0) else e.get("fw", "normal")
            tc = tcols.get((r, c), INK)
            ax.text(cx + w / 2, y - rh / 2, val, ha="center", va="center",
                    fontsize=fs, color=tc, fontweight=fw, zorder=3)
            cx += w
    return total_w


def _bars(ax, e):
    """Stacked vertical bars. e: x0, base_y, groups (list of {label, segs:[(val,color)]}),
    bar_w, gap, y_scale, max_label."""
    x = e["x0"]; base = e["base_y"]; bw = e["bar_w"]; gap = e["gap"]; sc = e["y_scale"]
    for g in e["groups"]:
        yy = base
        for val, col in g["segs"]:
            hh = val * sc
            ax.add_patch(Rectangle((x, yy), bw, hh, facecolor=col, edgecolor=INK,
                         linewidth=1.6, zorder=2, joinstyle="miter"))
            yy += hh
        ax.text(x + bw / 2, base - 0.35, g["label"], ha="center", va="top",
                fontsize=e.get("fs", 13), color=INK, fontweight="bold", zorder=3)
        if g.get("top"):
            ax.text(x + bw / 2, yy + 0.15, g["top"], ha="center", va="bottom",
                    fontsize=e.get("fs", 13), color=MUTED, zorder=3)
        x += bw + gap


def _step(ax, e):
    """Step CDF-like line. e: xs, ys, color."""
    ax.step(e["xs"], e["ys"], where=e.get("where", "post"), color=e.get("c", PRIMARY),
            lw=e.get("lw", 2.4), zorder=e.get("z", 2))
    if e.get("marker"):
        ax.plot(e["xs"], e["ys"], "o", color=e.get("c", PRIMARY), ms=4, zorder=2.5)


def _scatter(ax, e):
    ax.scatter(e["xs"], e["ys"], s=e.get("s", 120), c=e.get("c", PRIMARY),
               edgecolors=INK, linewidths=1.4, zorder=3, marker=e.get("marker", "o"))


DISPATCH = {"box": _box, "arrow": _arrow, "text": _text, "line": _line,
            "table": _table, "bars": _bars, "step": _step, "scatter": _scatter}


def draw_state(ax, title, elements):
    ax.text(8.0, 8.55, title, ha="center", va="center", fontsize=19,
            color=INK, fontweight="bold", zorder=4)
    for e in elements:
        DISPATCH[e["t"]](ax, e)


def render_viz(viz, outdir):
    import os
    vid = viz["id"]
    d = os.path.join(outdir, "frames", vid)
    os.makedirs(d, exist_ok=True)
    common = viz.get("common", [])
    for st in viz["states"]:
        f, ax = new_fig()
        draw_state(ax, viz["title"], common + st["elements"])
        if st.get("banner"):
            b = st["banner"]
            ax.text(8.0, 0.42, b["s"], ha="center", va="center", fontsize=14,
                    color=b.get("c", INK), fontweight="bold", zorder=4)
        path = os.path.join(d, st["id"] + ".webp")
        f.savefig(path, format="webp", dpi=100, facecolor=CANVAS)
        plt.close(f)
    return vid


VIZ = {'id': 'artifact-registry-v2',
 'title': 'Transaction source to feature snapshot lineage',
 'states': [{'id': 'source',
             'label': 'source node',
             'elements': [{'t': 'box',
                           'x': 1.2,
                           'y': 4.4,
                           'w': 2.0,
                           'h': 1.4,
                           's': 'UCI source',
                           'fill': '#fce4cf',
                           'edge': '#e8730c',
                           'fs': 12,
                           'tc': '#1a1a1a',
                           'lw': 2.2,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'arrow',
                           'x1': 3.2,
                           'y1': 5.1,
                           'x2': 3.6,
                           'y2': 5.1,
                           'c': '#6b7280',
                           'lw': 2.0,
                           'cs': 'arc3,rad=0',
                           'style': '-|>'},
                          {'t': 'box',
                           'x': 3.6,
                           'y': 4.4,
                           'w': 2.0,
                           'h': 1.4,
                           's': 'ingest',
                           'fill': '#ffffff',
                           'edge': '#1a1a1a',
                           'fs': 12,
                           'tc': '#1a1a1a',
                           'lw': 2.2,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'arrow',
                           'x1': 5.6,
                           'y1': 5.1,
                           'x2': 6.0,
                           'y2': 5.1,
                           'c': '#6b7280',
                           'lw': 2.0,
                           'cs': 'arc3,rad=0',
                           'style': '-|>'},
                          {'t': 'box',
                           'x': 6.0,
                           'y': 4.4,
                           'w': 2.0,
                           'h': 1.4,
                           's': 'clean',
                           'fill': '#ffffff',
                           'edge': '#1a1a1a',
                           'fs': 12,
                           'tc': '#1a1a1a',
                           'lw': 2.2,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'arrow',
                           'x1': 8.0,
                           'y1': 5.1,
                           'x2': 8.4,
                           'y2': 5.1,
                           'c': '#6b7280',
                           'lw': 2.0,
                           'cs': 'arc3,rad=0',
                           'style': '-|>'},
                          {'t': 'box',
                           'x': 8.4,
                           'y': 4.4,
                           'w': 2.0,
                           'h': 1.4,
                           's': 'customer\nwindow',
                           'fill': '#ffffff',
                           'edge': '#1a1a1a',
                           'fs': 12,
                           'tc': '#1a1a1a',
                           'lw': 2.2,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'arrow',
                           'x1': 10.4,
                           'y1': 5.1,
                           'x2': 10.8,
                           'y2': 5.1,
                           'c': '#6b7280',
                           'lw': 2.0,
                           'cs': 'arc3,rad=0',
                           'style': '-|>'},
                          {'t': 'box',
                           'x': 10.8,
                           'y': 4.4,
                           'w': 2.0,
                           'h': 1.4,
                           's': 'split',
                           'fill': '#ffffff',
                           'edge': '#1a1a1a',
                           'fs': 12,
                           'tc': '#1a1a1a',
                           'lw': 2.2,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'arrow',
                           'x1': 12.8,
                           'y1': 5.1,
                           'x2': 13.2,
                           'y2': 5.1,
                           'c': '#6b7280',
                           'lw': 2.0,
                           'cs': 'arc3,rad=0',
                           'style': '-|>'},
                          {'t': 'box',
                           'x': 13.2,
                           'y': 4.4,
                           'w': 2.0,
                           'h': 1.4,
                           's': 'feature\nsnapshot',
                           'fill': '#ffffff',
                           'edge': '#1a1a1a',
                           'fs': 12,
                           'tc': '#1a1a1a',
                           'lw': 2.2,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'table',
                           'x': 3.2,
                           'y': 3.4,
                           'col_w': [3.0, 3.0, 3.0],
                           'row_h': 0.7,
                           'rows': [['node', 'rows', 'hash'], ['UCI source', '1067371', 'src:a91f']],
                           'header': True,
                           'fills': {},
                           'tcols': {},
                           'fs': 12,
                           'fw': 'normal'}],
             'banner': {'s': 'DOI 10.24432/C5CG6D  CC BY 4.0  2009-2011', 'c': '#6b7280'}},
            {'id': 'customer-window',
             'label': 'customer window',
             'elements': [{'t': 'box',
                           'x': 1.2,
                           'y': 4.4,
                           'w': 2.0,
                           'h': 1.4,
                           's': 'UCI source',
                           'fill': '#ffffff',
                           'edge': '#1a1a1a',
                           'fs': 12,
                           'tc': '#1a1a1a',
                           'lw': 2.2,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'arrow',
                           'x1': 3.2,
                           'y1': 5.1,
                           'x2': 3.6,
                           'y2': 5.1,
                           'c': '#6b7280',
                           'lw': 2.0,
                           'cs': 'arc3,rad=0',
                           'style': '-|>'},
                          {'t': 'box',
                           'x': 3.6,
                           'y': 4.4,
                           'w': 2.0,
                           'h': 1.4,
                           's': 'ingest',
                           'fill': '#ffffff',
                           'edge': '#1a1a1a',
                           'fs': 12,
                           'tc': '#1a1a1a',
                           'lw': 2.2,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'arrow',
                           'x1': 5.6,
                           'y1': 5.1,
                           'x2': 6.0,
                           'y2': 5.1,
                           'c': '#6b7280',
                           'lw': 2.0,
                           'cs': 'arc3,rad=0',
                           'style': '-|>'},
                          {'t': 'box',
                           'x': 6.0,
                           'y': 4.4,
                           'w': 2.0,
                           'h': 1.4,
                           's': 'clean',
                           'fill': '#ffffff',
                           'edge': '#1a1a1a',
                           'fs': 12,
                           'tc': '#1a1a1a',
                           'lw': 2.2,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'arrow',
                           'x1': 8.0,
                           'y1': 5.1,
                           'x2': 8.4,
                           'y2': 5.1,
                           'c': '#6b7280',
                           'lw': 2.0,
                           'cs': 'arc3,rad=0',
                           'style': '-|>'},
                          {'t': 'box',
                           'x': 8.4,
                           'y': 4.4,
                           'w': 2.0,
                           'h': 1.4,
                           's': 'customer\nwindow',
                           'fill': '#fce4cf',
                           'edge': '#e8730c',
                           'fs': 12,
                           'tc': '#1a1a1a',
                           'lw': 2.2,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'arrow',
                           'x1': 10.4,
                           'y1': 5.1,
                           'x2': 10.8,
                           'y2': 5.1,
                           'c': '#6b7280',
                           'lw': 2.0,
                           'cs': 'arc3,rad=0',
                           'style': '-|>'},
                          {'t': 'box',
                           'x': 10.8,
                           'y': 4.4,
                           'w': 2.0,
                           'h': 1.4,
                           's': 'split',
                           'fill': '#ffffff',
                           'edge': '#1a1a1a',
                           'fs': 12,
                           'tc': '#1a1a1a',
                           'lw': 2.2,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'arrow',
                           'x1': 12.8,
                           'y1': 5.1,
                           'x2': 13.2,
                           'y2': 5.1,
                           'c': '#6b7280',
                           'lw': 2.0,
                           'cs': 'arc3,rad=0',
                           'style': '-|>'},
                          {'t': 'box',
                           'x': 13.2,
                           'y': 4.4,
                           'w': 2.0,
                           'h': 1.4,
                           's': 'feature\nsnapshot',
                           'fill': '#ffffff',
                           'edge': '#1a1a1a',
                           'fs': 12,
                           'tc': '#1a1a1a',
                           'lw': 2.2,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'table',
                           'x': 3.2,
                           'y': 3.4,
                           'col_w': [3.0, 3.0, 3.0],
                           'row_h': 0.7,
                           'rows': [['node', 'rows', 'hash'], ['customer window', '5878', 'win:7c02']],
                           'header': True,
                           'fills': {},
                           'tcols': {},
                           'fs': 12,
                           'fw': 'normal'}],
             'banner': {'s': 'recency / frequency / monetary at cutoff', 'c': '#6b7280'}},
            {'id': 'snapshot',
             'label': 'feature snapshot',
             'elements': [{'t': 'box',
                           'x': 1.2,
                           'y': 4.4,
                           'w': 2.0,
                           'h': 1.4,
                           's': 'UCI source',
                           'fill': '#ffffff',
                           'edge': '#1a1a1a',
                           'fs': 12,
                           'tc': '#1a1a1a',
                           'lw': 2.2,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'arrow',
                           'x1': 3.2,
                           'y1': 5.1,
                           'x2': 3.6,
                           'y2': 5.1,
                           'c': '#6b7280',
                           'lw': 2.0,
                           'cs': 'arc3,rad=0',
                           'style': '-|>'},
                          {'t': 'box',
                           'x': 3.6,
                           'y': 4.4,
                           'w': 2.0,
                           'h': 1.4,
                           's': 'ingest',
                           'fill': '#ffffff',
                           'edge': '#1a1a1a',
                           'fs': 12,
                           'tc': '#1a1a1a',
                           'lw': 2.2,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'arrow',
                           'x1': 5.6,
                           'y1': 5.1,
                           'x2': 6.0,
                           'y2': 5.1,
                           'c': '#6b7280',
                           'lw': 2.0,
                           'cs': 'arc3,rad=0',
                           'style': '-|>'},
                          {'t': 'box',
                           'x': 6.0,
                           'y': 4.4,
                           'w': 2.0,
                           'h': 1.4,
                           's': 'clean',
                           'fill': '#ffffff',
                           'edge': '#1a1a1a',
                           'fs': 12,
                           'tc': '#1a1a1a',
                           'lw': 2.2,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'arrow',
                           'x1': 8.0,
                           'y1': 5.1,
                           'x2': 8.4,
                           'y2': 5.1,
                           'c': '#6b7280',
                           'lw': 2.0,
                           'cs': 'arc3,rad=0',
                           'style': '-|>'},
                          {'t': 'box',
                           'x': 8.4,
                           'y': 4.4,
                           'w': 2.0,
                           'h': 1.4,
                           's': 'customer\nwindow',
                           'fill': '#ffffff',
                           'edge': '#1a1a1a',
                           'fs': 12,
                           'tc': '#1a1a1a',
                           'lw': 2.2,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'arrow',
                           'x1': 10.4,
                           'y1': 5.1,
                           'x2': 10.8,
                           'y2': 5.1,
                           'c': '#6b7280',
                           'lw': 2.0,
                           'cs': 'arc3,rad=0',
                           'style': '-|>'},
                          {'t': 'box',
                           'x': 10.8,
                           'y': 4.4,
                           'w': 2.0,
                           'h': 1.4,
                           's': 'split',
                           'fill': '#ffffff',
                           'edge': '#1a1a1a',
                           'fs': 12,
                           'tc': '#1a1a1a',
                           'lw': 2.2,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'arrow',
                           'x1': 12.8,
                           'y1': 5.1,
                           'x2': 13.2,
                           'y2': 5.1,
                           'c': '#6b7280',
                           'lw': 2.0,
                           'cs': 'arc3,rad=0',
                           'style': '-|>'},
                          {'t': 'box',
                           'x': 13.2,
                           'y': 4.4,
                           'w': 2.0,
                           'h': 1.4,
                           's': 'feature\nsnapshot',
                           'fill': '#fce4cf',
                           'edge': '#e8730c',
                           'fs': 12,
                           'tc': '#1a1a1a',
                           'lw': 2.2,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'table',
                           'x': 3.2,
                           'y': 3.4,
                           'col_w': [3.0, 3.0, 3.0],
                           'row_h': 0.7,
                           'rows': [['node', 'rows', 'hash'], ['feature snapshot', '4109', 'snap:d5e8']],
                           'header': True,
                           'fills': {},
                           'tcols': {},
                           'fs': 12,
                           'fw': 'normal'}],
             'banner': {'s': 'one filter change shifts downstream version', 'c': '#e8730c'}}],
 'common': []}

if __name__ == "__main__":
    import os as _os
    _outdir = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..")
    render_viz(VIZ, _outdir)
    print("rendered", VIZ["id"], "states:", [s["id"] for s in VIZ["states"]])

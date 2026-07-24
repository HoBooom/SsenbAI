"""ch17 viz src (self-contained, deterministic).
viz_id: rollout-security-v4
title: Rollback dependency graph
states: ['model-only', 'schema-breaking']
data: hardcoded below (VIZ). No network, no randomness.
run: python3 src/rollout-security-v4.py  ->  writes ../frames/rollout-security-v4/*.webp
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


VIZ = {'id': 'rollout-security-v4',
 'title': 'Rollback dependency graph',
 'states': [{'id': 'model-only',
             'label': 'model-only rollback',
             'elements': [{'t': 'box',
                           'x': 6.3,
                           'y': 6.4,
                           'w': 3.4,
                           'h': 0.9,
                           's': 'champion alias',
                           'fill': '#ffffff',
                           'edge': '#1a1a1a',
                           'fs': 11,
                           'tc': '#1a1a1a',
                           'lw': 1.8,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'box',
                           'x': 2.8,
                           'y': 4.8,
                           'w': 3.4,
                           'h': 0.9,
                           's': 'model',
                           'fill': '#ffffff',
                           'edge': '#1a1a1a',
                           'fs': 11,
                           'tc': '#1a1a1a',
                           'lw': 1.8,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'box',
                           'x': 6.3,
                           'y': 4.8,
                           'w': 3.4,
                           'h': 0.9,
                           's': 'preprocessor',
                           'fill': '#ffffff',
                           'edge': '#1a1a1a',
                           'fs': 11,
                           'tc': '#1a1a1a',
                           'lw': 1.8,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'box',
                           'x': 9.8,
                           'y': 4.8,
                           'w': 3.4,
                           'h': 0.9,
                           's': 'schema',
                           'fill': '#ffffff',
                           'edge': '#1a1a1a',
                           'fs': 11,
                           'tc': '#1a1a1a',
                           'lw': 1.8,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'box',
                           'x': 4.3,
                           'y': 3.0,
                           'w': 3.4,
                           'h': 0.9,
                           's': 'feature view',
                           'fill': '#ffffff',
                           'edge': '#1a1a1a',
                           'fs': 11,
                           'tc': '#1a1a1a',
                           'lw': 1.8,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'box',
                           'x': 8.3,
                           'y': 3.0,
                           'w': 3.4,
                           'h': 0.9,
                           's': 'policy',
                           'fill': '#ffffff',
                           'edge': '#1a1a1a',
                           'fs': 11,
                           'tc': '#1a1a1a',
                           'lw': 1.8,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'arrow',
                           'x1': 8.0,
                           'y1': 6.4,
                           'x2': 4.7,
                           'y2': 5.7,
                           'c': '#6b7280',
                           'lw': 2.0,
                           'cs': 'arc3,rad=0',
                           'style': '-|>'},
                          {'t': 'arrow',
                           'x1': 8.0,
                           'y1': 6.4,
                           'x2': 8.0,
                           'y2': 5.7,
                           'c': '#6b7280',
                           'lw': 2.0,
                           'cs': 'arc3,rad=0',
                           'style': '-|>'},
                          {'t': 'arrow',
                           'x1': 8.0,
                           'y1': 6.4,
                           'x2': 11.3,
                           'y2': 5.7,
                           'c': '#6b7280',
                           'lw': 2.0,
                           'cs': 'arc3,rad=0',
                           'style': '-|>'},
                          {'t': 'arrow',
                           'x1': 6.0,
                           'y1': 4.8,
                           'x2': 6.2,
                           'y2': 3.9,
                           'c': '#6b7280',
                           'lw': 2.0,
                           'cs': 'arc3,rad=0',
                           'style': '-|>'},
                          {'t': 'arrow',
                           'x1': 11.0,
                           'y1': 4.8,
                           'x2': 10.2,
                           'y2': 3.9,
                           'c': '#6b7280',
                           'lw': 2.0,
                           'cs': 'arc3,rad=0',
                           'style': '-|>'},
                          {'t': 'text',
                           'x': 8.0,
                           'y': 1.8,
                           's': 'compatible schema -> moving alias back restores service',
                           'fs': 13,
                           'c': '#1a1a1a',
                           'fw': 'bold',
                           'ha': 'center',
                           'va': 'center'},
                          {'t': 'text',
                           'x': 8.0,
                           'y': 1.1,
                           's': 'v7 last-known-good + compatibility matrix',
                           'fs': 12,
                           'c': '#6b7280',
                           'fw': 'normal',
                           'ha': 'center',
                           'va': 'center'}],
             'banner': {'s': 'rollback covers schema/feature/cache, not just model', 'c': '#6b7280'}},
            {'id': 'schema-breaking',
             'label': 'schema breaking',
             'elements': [{'t': 'box',
                           'x': 6.3,
                           'y': 6.4,
                           'w': 3.4,
                           'h': 0.9,
                           's': 'champion alias',
                           'fill': '#ffffff',
                           'edge': '#1a1a1a',
                           'fs': 11,
                           'tc': '#1a1a1a',
                           'lw': 1.8,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'box',
                           'x': 2.8,
                           'y': 4.8,
                           'w': 3.4,
                           'h': 0.9,
                           's': 'model',
                           'fill': '#ffffff',
                           'edge': '#1a1a1a',
                           'fs': 11,
                           'tc': '#1a1a1a',
                           'lw': 1.8,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'box',
                           'x': 6.3,
                           'y': 4.8,
                           'w': 3.4,
                           'h': 0.9,
                           's': 'preprocessor',
                           'fill': '#ffffff',
                           'edge': '#1a1a1a',
                           'fs': 11,
                           'tc': '#1a1a1a',
                           'lw': 1.8,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'box',
                           'x': 9.8,
                           'y': 4.8,
                           'w': 3.4,
                           'h': 0.9,
                           's': 'schema',
                           'fill': '#f6d7d7',
                           'edge': '#c62828',
                           'fs': 11,
                           'tc': '#1a1a1a',
                           'lw': 2.4,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'box',
                           'x': 4.3,
                           'y': 3.0,
                           'w': 3.4,
                           'h': 0.9,
                           's': 'feature view',
                           'fill': '#ffffff',
                           'edge': '#1a1a1a',
                           'fs': 11,
                           'tc': '#1a1a1a',
                           'lw': 1.8,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'box',
                           'x': 8.3,
                           'y': 3.0,
                           'w': 3.4,
                           'h': 0.9,
                           's': 'policy',
                           'fill': '#ffffff',
                           'edge': '#1a1a1a',
                           'fs': 11,
                           'tc': '#1a1a1a',
                           'lw': 1.8,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'arrow',
                           'x1': 8.0,
                           'y1': 6.4,
                           'x2': 4.7,
                           'y2': 5.7,
                           'c': '#6b7280',
                           'lw': 2.0,
                           'cs': 'arc3,rad=0',
                           'style': '-|>'},
                          {'t': 'arrow',
                           'x1': 8.0,
                           'y1': 6.4,
                           'x2': 8.0,
                           'y2': 5.7,
                           'c': '#6b7280',
                           'lw': 2.0,
                           'cs': 'arc3,rad=0',
                           'style': '-|>'},
                          {'t': 'arrow',
                           'x1': 8.0,
                           'y1': 6.4,
                           'x2': 11.3,
                           'y2': 5.7,
                           'c': '#6b7280',
                           'lw': 2.0,
                           'cs': 'arc3,rad=0',
                           'style': '-|>'},
                          {'t': 'arrow',
                           'x1': 6.0,
                           'y1': 4.8,
                           'x2': 6.2,
                           'y2': 3.9,
                           'c': '#6b7280',
                           'lw': 2.0,
                           'cs': 'arc3,rad=0',
                           'style': '-|>'},
                          {'t': 'arrow',
                           'x1': 11.0,
                           'y1': 4.8,
                           'x2': 10.2,
                           'y2': 3.9,
                           'c': '#6b7280',
                           'lw': 2.0,
                           'cs': 'arc3,rad=0',
                           'style': '-|>'},
                          {'t': 'text',
                           'x': 8.0,
                           'y': 1.8,
                           's': 'schema break -> alias rollback alone does not recover',
                           'fs': 13,
                           'c': '#1a1a1a',
                           'fw': 'bold',
                           'ha': 'center',
                           'va': 'center'},
                          {'t': 'text',
                           'x': 8.0,
                           'y': 1.1,
                           's': 'v7 last-known-good + compatibility matrix',
                           'fs': 12,
                           'c': '#6b7280',
                           'fw': 'normal',
                           'ha': 'center',
                           'va': 'center'}],
             'banner': {'s': 'practice rollback before deploy in a game day', 'c': '#c62828'}}],
 'common': []}

if __name__ == "__main__":
    import os as _os
    _outdir = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..")
    render_viz(VIZ, _outdir)
    print("rendered", VIZ["id"], "states:", [s["id"] for s in VIZ["states"]])

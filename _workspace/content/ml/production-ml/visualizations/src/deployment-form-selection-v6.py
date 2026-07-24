"""ch17 viz src (self-contained, deterministic).
viz_id: deployment-form-selection-v6
title: Cost stack of three deployment forms
states: ['low-traffic', 'high-traffic', 'many-devices']
data: hardcoded below (VIZ). No network, no randomness.
run: python3 src/deployment-form-selection-v6.py  ->  writes ../frames/deployment-form-selection-v6/*.webp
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


VIZ = {'id': 'deployment-form-selection-v6',
 'title': 'Cost stack of three deployment forms',
 'states': [{'id': 'low-traffic',
             'label': 'low traffic',
             'elements': [{'t': 'bars',
                           'x0': 4.0,
                           'base_y': 1.7,
                           'bar_w': 2.4,
                           'gap': 2.2,
                           'groups': [{'label': 'batch',
                                       'segs': [(1.2, '#dbe9fb'), (0.8, '#fce4cf'), (0.5, '#d3d8e0')],
                                       'top': ''},
                                      {'label': 'realtime',
                                       'segs': [(1.0, '#dbe9fb'), (0.6, '#fce4cf'), (2.6, '#d3d8e0')],
                                       'top': ''},
                                      {'label': 'edge',
                                       'segs': [(0.6, '#dbe9fb'), (0.5, '#fce4cf'), (2.2, '#d3d8e0')],
                                       'top': ''}],
                           'y_scale': 0.6,
                           'fs': 13},
                          {'t': 'text',
                           'x': 8.0,
                           'y': 7.7,
                           's': 'synthetic workload, versioned price snapshot',
                           'fs': 13,
                           'c': '#6b7280',
                           'fw': 'normal',
                           'ha': 'center',
                           'va': 'center'},
                          {'t': 'box',
                           'x': 0.7,
                           'y': 6.2,
                           'w': 0.42,
                           'h': 0.42,
                           's': '',
                           'fill': '#dbe9fb',
                           'edge': '#0066cc',
                           'fs': 13,
                           'tc': '#1a1a1a',
                           'lw': 1.6,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'text',
                           'x': 1.28,
                           'y': 6.41,
                           's': 'compute',
                           'fs': 11,
                           'c': '#1a1a1a',
                           'fw': 'normal',
                           'ha': 'left',
                           'va': 'center'},
                          {'t': 'box',
                           'x': 0.7,
                           'y': 5.6000000000000005,
                           'w': 0.42,
                           'h': 0.42,
                           's': '',
                           'fill': '#fce4cf',
                           'edge': '#e8730c',
                           'fs': 13,
                           'tc': '#1a1a1a',
                           'lw': 1.6,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'text',
                           'x': 1.28,
                           'y': 5.8100000000000005,
                           's': 'storage/net',
                           'fs': 11,
                           'c': '#1a1a1a',
                           'fw': 'normal',
                           'ha': 'left',
                           'va': 'center'},
                          {'t': 'box',
                           'x': 0.7,
                           'y': 5.0,
                           'w': 0.42,
                           'h': 0.42,
                           's': '',
                           'fill': '#d3d8e0',
                           'edge': '#6b7280',
                           'fs': 13,
                           'tc': '#1a1a1a',
                           'lw': 1.6,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'text',
                           'x': 1.28,
                           'y': 5.21,
                           's': 'fleet/on-call',
                           'fs': 11,
                           'c': '#1a1a1a',
                           'fw': 'normal',
                           'ha': 'left',
                           'va': 'center'}],
             'banner': {'s': 'realtime always-on cost stays even at low traffic', 'c': '#e8730c'}},
            {'id': 'high-traffic',
             'label': 'high traffic',
             'elements': [{'t': 'bars',
                           'x0': 4.0,
                           'base_y': 1.7,
                           'bar_w': 2.4,
                           'gap': 2.2,
                           'groups': [{'label': 'batch',
                                       'segs': [(3.0, '#dbe9fb'), (1.6, '#fce4cf'), (0.5, '#d3d8e0')],
                                       'top': ''},
                                      {'label': 'realtime',
                                       'segs': [(3.4, '#dbe9fb'), (1.2, '#fce4cf'), (2.8, '#d3d8e0')],
                                       'top': ''},
                                      {'label': 'edge',
                                       'segs': [(0.8, '#dbe9fb'), (0.6, '#fce4cf'), (2.4, '#d3d8e0')],
                                       'top': ''}],
                           'y_scale': 0.6,
                           'fs': 13},
                          {'t': 'text',
                           'x': 8.0,
                           'y': 7.7,
                           's': 'synthetic workload, versioned price snapshot',
                           'fs': 13,
                           'c': '#6b7280',
                           'fw': 'normal',
                           'ha': 'center',
                           'va': 'center'},
                          {'t': 'box',
                           'x': 0.7,
                           'y': 6.2,
                           'w': 0.42,
                           'h': 0.42,
                           's': '',
                           'fill': '#dbe9fb',
                           'edge': '#0066cc',
                           'fs': 13,
                           'tc': '#1a1a1a',
                           'lw': 1.6,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'text',
                           'x': 1.28,
                           'y': 6.41,
                           's': 'compute',
                           'fs': 11,
                           'c': '#1a1a1a',
                           'fw': 'normal',
                           'ha': 'left',
                           'va': 'center'},
                          {'t': 'box',
                           'x': 0.7,
                           'y': 5.6000000000000005,
                           'w': 0.42,
                           'h': 0.42,
                           's': '',
                           'fill': '#fce4cf',
                           'edge': '#e8730c',
                           'fs': 13,
                           'tc': '#1a1a1a',
                           'lw': 1.6,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'text',
                           'x': 1.28,
                           'y': 5.8100000000000005,
                           's': 'storage/net',
                           'fs': 11,
                           'c': '#1a1a1a',
                           'fw': 'normal',
                           'ha': 'left',
                           'va': 'center'},
                          {'t': 'box',
                           'x': 0.7,
                           'y': 5.0,
                           'w': 0.42,
                           'h': 0.42,
                           's': '',
                           'fill': '#d3d8e0',
                           'edge': '#6b7280',
                           'fs': 13,
                           'tc': '#1a1a1a',
                           'lw': 1.6,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'text',
                           'x': 1.28,
                           'y': 5.21,
                           's': 'fleet/on-call',
                           'fs': 11,
                           'c': '#1a1a1a',
                           'fw': 'normal',
                           'ha': 'left',
                           'va': 'center'}],
             'banner': {'s': 'compute dominates as request volume grows', 'c': '#6b7280'}},
            {'id': 'many-devices',
             'label': 'large device fleet',
             'elements': [{'t': 'bars',
                           'x0': 4.0,
                           'base_y': 1.7,
                           'bar_w': 2.4,
                           'gap': 2.2,
                           'groups': [{'label': 'batch',
                                       'segs': [(1.2, '#dbe9fb'), (0.8, '#fce4cf'), (0.5, '#d3d8e0')],
                                       'top': ''},
                                      {'label': 'realtime',
                                       'segs': [(1.0, '#dbe9fb'), (0.6, '#fce4cf'), (2.6, '#d3d8e0')],
                                       'top': ''},
                                      {'label': 'edge',
                                       'segs': [(0.8, '#dbe9fb'), (0.6, '#fce4cf'), (4.6, '#d3d8e0')],
                                       'top': ''}],
                           'y_scale': 0.6,
                           'fs': 13},
                          {'t': 'text',
                           'x': 8.0,
                           'y': 7.7,
                           's': 'synthetic workload, versioned price snapshot',
                           'fs': 13,
                           'c': '#6b7280',
                           'fw': 'normal',
                           'ha': 'center',
                           'va': 'center'},
                          {'t': 'box',
                           'x': 0.7,
                           'y': 6.2,
                           'w': 0.42,
                           'h': 0.42,
                           's': '',
                           'fill': '#dbe9fb',
                           'edge': '#0066cc',
                           'fs': 13,
                           'tc': '#1a1a1a',
                           'lw': 1.6,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'text',
                           'x': 1.28,
                           'y': 6.41,
                           's': 'compute',
                           'fs': 11,
                           'c': '#1a1a1a',
                           'fw': 'normal',
                           'ha': 'left',
                           'va': 'center'},
                          {'t': 'box',
                           'x': 0.7,
                           'y': 5.6000000000000005,
                           'w': 0.42,
                           'h': 0.42,
                           's': '',
                           'fill': '#fce4cf',
                           'edge': '#e8730c',
                           'fs': 13,
                           'tc': '#1a1a1a',
                           'lw': 1.6,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'text',
                           'x': 1.28,
                           'y': 5.8100000000000005,
                           's': 'storage/net',
                           'fs': 11,
                           'c': '#1a1a1a',
                           'fw': 'normal',
                           'ha': 'left',
                           'va': 'center'},
                          {'t': 'box',
                           'x': 0.7,
                           'y': 5.0,
                           'w': 0.42,
                           'h': 0.42,
                           's': '',
                           'fill': '#d3d8e0',
                           'edge': '#6b7280',
                           'fs': 13,
                           'tc': '#1a1a1a',
                           'lw': 1.6,
                           'fw': 'bold',
                           'round': 0},
                          {'t': 'text',
                           'x': 1.28,
                           'y': 5.21,
                           's': 'fleet/on-call',
                           'fs': 11,
                           'c': '#1a1a1a',
                           'fw': 'normal',
                           'ha': 'left',
                           'va': 'center'}],
             'banner': {'s': 'edge fleet + OTA support cost grows with devices', 'c': '#e8730c'}}],
 'common': []}

if __name__ == "__main__":
    import os as _os
    _outdir = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..")
    render_viz(VIZ, _outdir)
    print("rendered", VIZ["id"], "states:", [s["id"] for s in VIZ["states"]])

"""6.3 V2 · growth-control-levers — max_depth, min_samples_leaf, min_samples_split are
different growth gates. Each state applies one lever to the same full schematic tree and
greys out the branches that lever removes. Schematic (not fitted). ASCII text only.
"""
from _dtviz import diagram, save, box, label, INK, PRIMARY, PRIMARY_FILL, ORANGE, MUTED, FAINT

# schematic full tree node positions (depth 3)
NODES = {
    "r": (8, 7.6), "a": (4.5, 5.6), "b": (11.5, 5.6),
    "a1": (2.4, 3.6), "a2": (6.3, 3.6), "b1": (9.7, 3.6), "b2": (13.6, 3.6),
    "a1x": (1.4, 1.7), "a1y": (3.4, 1.7),
}
EDGES = [("r", "a"), ("r", "b"), ("a", "a1"), ("a", "a2"),
         ("b", "b1"), ("b", "b2"), ("a1", "a1x"), ("a1", "a1y")]
REMOVE = {
    "max-depth": ({"a1x", "a1y"}, "max_depth = 2  cuts the deepest question layer"),
    "min-samples-leaf": ({"a1x", "a1y", "b2"}, "min_samples_leaf trims tiny-evidence leaves"),
    "min-samples-split": ({"a1", "a1x", "a1y"}, "min_samples_split blocks splits on small nodes"),
}


def _state(sid, removed, caption):
    fig, ax = diagram()
    label(ax, 8, 8.6, caption, fs=16, bold=True)
    for a, b in EDGES:
        off = a in removed or b in removed
        ax.plot([NODES[a][0], NODES[b][0]], [NODES[a][1] - 0.45, NODES[b][1] + 0.45],
                color=(FAINT if off else PRIMARY), lw=(1.6 if off else 2.8), zorder=1)
    for nid, (x, yv) in NODES.items():
        off = nid in removed
        leaf = nid not in {"r", "a", "b", "a1"}
        box(ax, x - 0.9, yv - 0.45, 1.8, 0.9,
            face=("white" if leaf else PRIMARY_FILL),
            edge=(FAINT if off else (INK if leaf else PRIMARY)),
            lw=(1.4 if off else 2.2))
        ax.patches[-1].set_alpha(0.25 if off else 1.0)
        label(ax, x, yv, ("leaf" if leaf else "q"), fs=12,
              color=(MUTED if off else INK))
    label(ax, 8, 0.7, "Each lever removes a different part of the same tree.", fs=13, color=MUTED)
    save(fig, "growth-control-levers", sid)


def render():
    for sid, (removed, cap) in REMOVE.items():
        _state(sid, removed, cap)


if __name__ == "__main__":
    render()

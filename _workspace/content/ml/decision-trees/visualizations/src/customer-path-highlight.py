"""6.1 V3 · customer-path-highlight — global tree vs one row's local path.
Fixed tree from cell ml-06-01-tree-text. Row 6 path = nodes 0 -> 2 -> 4 (leaf, pred 1).
State 'global' = whole tree; state 'row6-path' = only the visited nodes are bold.
ASCII text only.
"""
from _dtviz import diagram, save, box, label, arrow, INK, PRIMARY, PRIMARY_FILL, MUTED, FAINT

POS = {0: (8, 7.4), 1: (4, 4.7), 2: (12, 4.7), 3: (9.5, 2.1), 4: (14.5, 2.1)}
NODES = {
    0: ("node 0", "balance <= 400", PRIMARY_FILL),
    1: ("leaf 1", "class 0  n=3", "white"),
    2: ("node 2", "prior <= 0", PRIMARY_FILL),
    3: ("leaf 3", "class 0  n=1", "white"),
    4: ("leaf 4", "class 1  n=4", "white"),
}
EDGES = [(0, 1, "<= 400"), (0, 2, "> 400"), (2, 3, "prior <= 0"), (2, 4, "prior > 0")]
PATH = {0, 2, 4}
W, H = 3.0, 1.35


def _draw(ax, highlight):
    for a, b, txt in EDGES:
        on = highlight and (a in PATH and b in PATH)
        ax.plot([POS[a][0], POS[b][0]], [POS[a][1] - H / 2, POS[b][1] + H / 2],
                color=(PRIMARY if on else FAINT), lw=(4.5 if on else 2.0), zorder=1)
        mx, my = (POS[a][0] + POS[b][0]) / 2, (POS[a][1] + POS[b][1]) / 2
        label(ax, mx, my, txt, fs=12, color=(PRIMARY if on else MUTED))
    for nid, (t, s, face) in NODES.items():
        on = (not highlight) or (nid in PATH)
        x, y = POS[nid]
        box(ax, x - W / 2, y - H / 2, W, H, face=(face if on else "white"),
            edge=(PRIMARY if (highlight and nid in PATH) else INK),
            lw=(3.2 if (highlight and nid in PATH) else 2.0))
        ax.patches[-1].set_alpha(1.0 if on else 0.3)
        label(ax, x, y + 0.28, t, fs=13, bold=True, color=(INK if on else MUTED))
        label(ax, x, y - 0.3, s, fs=13, color=(INK if on else MUTED))


def render():
    fig, ax = diagram()
    label(ax, 8, 8.6, "Global tree: every branch is present", fs=17, bold=True)
    _draw(ax, highlight=False)
    save(fig, "customer-path-highlight", "global")

    fig, ax = diagram()
    label(ax, 8, 8.6, "Row 6 path: only nodes 0 -> 2 -> 4 are used (pred = 1)", fs=17, bold=True)
    _draw(ax, highlight=True)
    save(fig, "customer-path-highlight", "row6-path")


if __name__ == "__main__":
    render()

"""6.3 V5 · one-label-changed-tree — one flipped label moves the root threshold.
Real from cell ml-06-04-instability: x in 0..7; flipping index 3 moves root x<=3.5 -> x<=2.5.
Two states. ASCII/mathtext only.
"""
from _dtviz import diagram, save, box, label, arrow, node, INK, PRIMARY, PRIMARY_FILL, ORANGE, MUTED


def _state(sid, thr, labels, changed, title):
    fig, ax = diagram()
    label(ax, 8, 8.5, title, fs=17, bold=True)
    # data row
    for i in range(8):
        x = 2.4 + i * 1.6
        hot = (sid == "one-row-changed" and i == 3)
        box(ax, x - 0.55, 5.9, 1.1, 1.0,
            face=(ORANGE if hot else (PRIMARY_FILL if labels[i] else "white")),
            edge=(ORANGE if hot else (PRIMARY if labels[i] else INK)), lw=2.2)
        label(ax, x, 6.55, f"x={i}", fs=12, color=MUTED)
        label(ax, x, 6.1, str(labels[i]), fs=15, bold=True, color=INK)
    if changed is not None:
        label(ax, 2.4 + 3 * 1.6, 7.25, "flipped", fs=12, color=ORANGE, bold=True)
    # root node
    node(ax, 8, 3.4, 5.0, 1.4, "root split", f"x <= {thr}", face=PRIMARY_FILL, edge=PRIMARY)
    label(ax, 8, 1.6, f"root threshold = {thr}", fs=16, bold=True,
          color=(ORANGE if sid == "one-row-changed" else INK))
    save(fig, "one-label-changed-tree", sid)


def render():
    _state("original", "3.5", [0, 0, 0, 0, 1, 1, 1, 1], None,
           "Original labels: root asks x <= 3.5")
    _state("one-row-changed", "2.5", [0, 0, 0, 1, 1, 1, 1, 1], 3,
           "Index 3 flipped to 1: root moves to x <= 2.5")


if __name__ == "__main__":
    render()

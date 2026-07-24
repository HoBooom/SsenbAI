"""6.2 V5 · tie-split-fan — equal gain does not guarantee one tree.
Two candidate roots with the same gain fan into different children depending on evaluation
order. Same predictions, different path sentences. Educational tie example. ASCII text only.
"""
from _dtviz import diagram, save, box, label, arrow, node, INK, PRIMARY, PRIMARY_FILL, MUTED


def _tree(ax, root_q, l_q, r_q, title):
    label(ax, 8, 8.5, title, fs=17, bold=True)
    node(ax, 8, 7.0, 4.6, 1.3, "root", root_q, face=PRIMARY_FILL, edge=PRIMARY)
    node(ax, 4.2, 4.2, 4.2, 1.3, "child L", l_q)
    node(ax, 11.8, 4.2, 4.2, 1.3, "child R", r_q)
    arrow(ax, 6.6, 6.5, 5.0, 4.85, color=PRIMARY)
    arrow(ax, 9.4, 6.5, 11.0, 4.85, color=PRIMARY)
    box(ax, 3.0, 1.4, 10, 1.4, face="white", edge=MUTED, lw=1.8)
    label(ax, 8, 2.1, "same predictions, different path sentence", fs=14, color=MUTED)


def render():
    fig, ax = diagram()
    _tree(ax, "feature A <= t", "leaf: 0", "feature B <= u",
          "Order A first: root asks feature A")
    save(fig, "tie-split-fan", "order-a")

    fig, ax = diagram()
    _tree(ax, "feature B <= u", "feature A <= t", "leaf: 1",
          "Order B first: root asks feature B (same gain)")
    save(fig, "tie-split-fan", "order-b")


if __name__ == "__main__":
    render()

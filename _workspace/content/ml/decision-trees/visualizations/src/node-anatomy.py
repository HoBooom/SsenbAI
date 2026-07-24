"""6.1 V1 · node-anatomy — one node's parts: question, samples, class counts, prediction.
Root node of the fixed 8-row fixture tree (cell ml-06-01-tree-text). ASCII text only.
"""
from _dtviz import diagram, save, box, label, arrow, INK, PRIMARY, PRIMARY_FILL, ORANGE, MUTED


def render():
    fig, ax = diagram()
    label(ax, 8, 8.5, "One node = a question, its samples, and where the prediction comes from",
          fs=17, bold=True)
    # big node card
    box(ax, 4.5, 2.6, 7, 4.6, face="white", edge=INK, lw=2.8)
    label(ax, 8, 6.5, "node 0", fs=15, color=MUTED)
    box(ax, 5.1, 5.4, 5.8, 0.9, face=PRIMARY_FILL, edge=PRIMARY)
    label(ax, 8, 5.85, "balance <= 400 ?", fs=20, bold=True, color=PRIMARY)
    label(ax, 8, 4.75, "samples = 8", fs=16)
    label(ax, 8, 4.05, "class counts = [4, 4]", fs=16)
    label(ax, 8, 3.35, "prediction = majority of leaf, not this text", fs=15, color=ORANGE)
    # annotations
    label(ax, 1.6, 5.85, "the question", fs=14, color=PRIMARY, ha="center")
    arrow(ax, 2.7, 5.85, 5.0, 5.85, color=PRIMARY)
    label(ax, 14.4, 4.4, "support:\nhow many\nrows agree", fs=13, color=MUTED, ha="center")
    arrow(ax, 13.2, 4.4, 11.1, 4.4, color=MUTED)
    label(ax, 8, 1.7, "A pure-looking ratio still needs its sample count next to it.",
          fs=14, color=INK)
    save(fig, "node-anatomy", "anatomy")


if __name__ == "__main__":
    render()

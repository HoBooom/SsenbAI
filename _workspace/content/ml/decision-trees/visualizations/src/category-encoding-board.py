"""6.4 V2 · category-encoding-board — ordinal integers vs one-hot for a nominal column.
Ordinal makes a fake ordered question (job <= 1.5); one-hot makes independent yes/no columns.
Two states. ASCII text only.
"""
from _dtviz import diagram, save, box, label, arrow, INK, PRIMARY, PRIMARY_FILL, ORANGE, MUTED

JOBS = ["admin", "tech", "service", "retired"]


def render():
    # ordinal
    fig, ax = diagram()
    label(ax, 8, 8.5, "Ordinal integers invent an order that does not exist", fs=16, bold=True)
    for i, j in enumerate(JOBS):
        x = 2.4 + i * 3.7
        box(ax, x - 1.4, 5.6, 2.8, 1.0, face="white", edge=INK, lw=2.0)
        label(ax, x, 6.1, f"{j} = {i}", fs=15, bold=True)
    box(ax, 4.5, 2.8, 7, 1.4, face=ORANGE, edge=ORANGE, lw=2.4)
    ax.patches[-1].set_alpha(0.25)
    label(ax, 8, 3.5, "tree can ask:  job <= 1.5 ?", fs=18, bold=True, color=INK)
    label(ax, 8, 1.9, "This treats retired > admin as if it were a size, which is false.",
          fs=13, color=ORANGE)
    save(fig, "category-encoding-board", "ordinal")

    # one-hot
    fig, ax = diagram()
    label(ax, 8, 8.5, "One-hot makes an independent yes/no column per category", fs=16, bold=True)
    for i, j in enumerate(JOBS):
        x = 2.4 + i * 3.7
        box(ax, x - 1.5, 5.4, 3.0, 1.2, face=PRIMARY_FILL, edge=PRIMARY, lw=2.2)
        label(ax, x, 6.15, f"is_{j}", fs=14, bold=True, color=INK)
        label(ax, x, 5.65, "0 / 1", fs=13, color=MUTED)
    label(ax, 8, 3.4, "tree asks:  is_tech == 1 ?   (no fake order)", fs=17, bold=True, color=PRIMARY)
    label(ax, 8, 1.9, "Choose encoding by business meaning, not by dtype.", fs=13, color=INK)
    save(fig, "category-encoding-board", "one-hot")


if __name__ == "__main__":
    render()

"""6.6 V3 · readability-budget-gauges — readability as a checkable constraint, not a feeling.
depth / leaves / path length / words gauges: budget vs actual. Actual depth=1, leaves=2 come
from the real policy tree (cell ml-06-06-policy-tree). Single state. ASCII text only.
"""
from _dtviz import diagram, save, box, label, INK, PRIMARY, PRIMARY_FILL, ORANGE, MUTED

# (name, actual, budget)
GAUGES = [("max depth", 1, 3), ("leaves", 2, 6), ("path length", 1, 3), ("words / rule", 6, 12)]


def render():
    fig, ax = diagram()
    label(ax, 8, 8.5, "Readability budget: computed from the artifact, not eyeballed", fs=16, bold=True)
    for i, (name, actual, budget) in enumerate(GAUGES):
        y = 6.6 - i * 1.55
        label(ax, 3.0, y, name, fs=15, bold=True, ha="left")
        # budget bar
        bx, bw = 6.0, 7.5
        box(ax, bx, y - 0.35, bw, 0.7, face="white", edge=MUTED, lw=1.8)
        frac = actual / budget
        box(ax, bx, y - 0.35, bw * frac, 0.7, face=PRIMARY_FILL, edge=PRIMARY, lw=2.0)
        label(ax, bx + bw + 0.7, y, f"{actual} / {budget}", fs=15, bold=True, color=INK, ha="left")
    label(ax, 8, 0.7, "When scores tie, prefer the tree that fits the budget.", fs=13, color=MUTED)
    save(fig, "readability-budget-gauges", "gauges")


if __name__ == "__main__":
    render()

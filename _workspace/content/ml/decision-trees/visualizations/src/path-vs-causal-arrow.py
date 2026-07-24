"""6.1 V4 · path-vs-causal-arrow — computation-path explanation vs causal claim.
State 'computation-path' = solid arrow (model chose this branch).
State 'causal-claim' = blocked dashed arrow (raising balance causes success) — not supported.
ASCII text only.
"""
from _dtviz import diagram, save, box, label, arrow, INK, PRIMARY, PRIMARY_FILL, ORANGE, MUTED


def _cards(ax):
    box(ax, 1.2, 3.6, 4.3, 1.8, face=PRIMARY_FILL, edge=PRIMARY, lw=2.4)
    label(ax, 3.35, 4.9, "condition", fs=14, color=PRIMARY, bold=True)
    label(ax, 3.35, 4.2, "balance > 400", fs=17, bold=True)
    box(ax, 10.5, 3.6, 4.3, 1.8, face="white", edge=INK, lw=2.4)
    label(ax, 12.65, 4.9, "model output", fs=14, color=MUTED, bold=True)
    label(ax, 12.65, 4.2, "went to pred = 1", fs=17, bold=True)


def render():
    # solid = valid computation explanation
    fig, ax = diagram()
    label(ax, 8, 8.4, "Computation path: what comparison the model ran", fs=17, bold=True)
    _cards(ax)
    arrow(ax, 5.7, 4.5, 10.3, 4.5, color=PRIMARY, lw=3.4)
    label(ax, 8, 5.1, "the model chose this branch", fs=15, color=PRIMARY)
    label(ax, 8, 2.3, "This reads a conditional pattern in observed data. It is allowed.",
          fs=14, color=INK)
    save(fig, "path-vs-causal-arrow", "computation-path")

    # dashed + blocked = causal claim, not supported
    fig, ax = diagram()
    label(ax, 8, 8.4, "Causal claim: raising balance would create success", fs=17, bold=True)
    _cards(ax)
    arrow(ax, 5.7, 4.5, 10.3, 4.5, color=ORANGE, lw=3.0, dashed=True)
    # block mark
    ax.plot([8, 8], [3.9, 5.1], color=ORANGE, lw=5, zorder=5)
    ax.plot([7.4, 8.6], [4.5, 4.5], color=ORANGE, lw=5, zorder=5)
    label(ax, 8, 5.6, "BLOCKED", fs=15, color=ORANGE, bold=True)
    label(ax, 8, 2.3, "An intervention effect needs a randomized experiment, not a path.",
          fs=14, color=ORANGE)
    save(fig, "path-vs-causal-arrow", "causal-claim")


if __name__ == "__main__":
    render()

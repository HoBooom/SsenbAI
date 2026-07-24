"""6.5 V3 · importance-causal-block — model dependence vs intervention effect.
State 'dependence' = allowed reading; state 'causal' = blocked claim. ASCII text only.
"""
from _dtviz import diagram, save, box, label, arrow, INK, PRIMARY, PRIMARY_FILL, ORANGE, MUTED


def _cards(ax):
    box(ax, 1.2, 3.7, 4.6, 1.7, face=PRIMARY_FILL, edge=PRIMARY, lw=2.4)
    label(ax, 3.5, 4.95, "importance", fs=14, bold=True, color=PRIMARY)
    label(ax, 3.5, 4.25, "balance is high", fs=16, bold=True)
    box(ax, 10.2, 3.7, 4.6, 1.7, face="white", edge=INK, lw=2.4)
    label(ax, 12.5, 4.95, "claim", fs=14, bold=True, color=MUTED)
    label(ax, 12.5, 4.25, "raise balance -> success", fs=15, bold=True)


def render():
    fig, ax = diagram()
    label(ax, 8, 8.4, "Allowed: the model depended on this column", fs=17, bold=True)
    _cards(ax)
    arrow(ax, 5.9, 4.55, 10.0, 4.55, color=PRIMARY, lw=3.2)
    label(ax, 8, 5.2, "dependence", fs=15, color=PRIMARY)
    label(ax, 8, 2.4, "This describes prediction reliance on observed patterns.", fs=14, color=INK)
    save(fig, "importance-causal-block", "dependence")

    fig, ax = diagram()
    label(ax, 8, 8.4, "Blocked: importance cannot fill the causal blank", fs=17, bold=True)
    _cards(ax)
    arrow(ax, 5.9, 4.55, 10.0, 4.55, color=ORANGE, lw=3.0, dashed=True)
    ax.plot([8, 8], [3.95, 5.15], color=ORANGE, lw=5, zorder=6)
    ax.plot([7.4, 8.6], [4.55, 4.55], color=ORANGE, lw=5, zorder=6)
    label(ax, 8, 5.7, "BLOCKED", fs=15, color=ORANGE, bold=True)
    label(ax, 8, 2.4, "Intervention needs a randomized or identified design, not a bar chart.",
          fs=14, color=ORANGE)
    save(fig, "importance-causal-block", "causal")


if __name__ == "__main__":
    render()

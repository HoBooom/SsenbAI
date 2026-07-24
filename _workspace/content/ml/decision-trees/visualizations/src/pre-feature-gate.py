"""6.1 V5 · pre-feature-gate — only features available before prediction time pass.
Timeline: before-call features (age, prior, balance) pass the gate; duration is known
only after the call and is blocked. ASCII text only.
"""
from _dtviz import diagram, save, box, label, arrow, INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT


def render():
    fig, ax = diagram()
    label(ax, 8, 8.5, "Availability gate: only pre-call features enter the tree", fs=17, bold=True)
    # prediction-time line
    ax.plot([8, 8], [1.2, 7.6], color=INK, lw=3, zorder=1)
    label(ax, 8, 7.9, "prediction time", fs=14, bold=True)
    label(ax, 4.4, 7.9, "before call", fs=14, color=PRIMARY)
    label(ax, 11.8, 7.9, "after call", fs=14, color=ORANGE)
    # pre-call cards (pass)
    for i, name in enumerate(["age", "prior_contacts", "balance"]):
        y = 6.0 - i * 1.5
        box(ax, 1.3, y - 0.55, 4.2, 1.1, face=PRIMARY_FILL, edge=PRIMARY, lw=2.2)
        label(ax, 3.4, y, name, fs=16, bold=True, color=INK)
        arrow(ax, 5.6, y, 7.85, y, color=PRIMARY, lw=2.6)
        label(ax, 6.7, y + 0.35, "pass", fs=12, color=PRIMARY)
    # post-call card (blocked)
    box(ax, 10.6, 3.9, 4.2, 1.1, face=ORANGE_FILL, edge=ORANGE, lw=2.4)
    label(ax, 12.7, 4.45, "duration", fs=16, bold=True, color=INK)
    ax.plot([8.15, 10.5], [4.45, 4.45], color=ORANGE, lw=2.6, ls=(0, (5, 4)), zorder=2)
    ax.plot([9.3, 9.3], [3.9, 5.0], color=ORANGE, lw=5, zorder=5)
    ax.plot([8.8, 9.8], [4.45, 4.45], color=ORANGE, lw=5, zorder=5)
    label(ax, 9.3, 5.4, "BLOCKED", fs=13, color=ORANGE, bold=True)
    label(ax, 8, 1.5, "Availability is checked before impurity gain, no matter how useful the column looks.",
          fs=13, color=INK)
    save(fig, "pre-feature-gate", "gate")


if __name__ == "__main__":
    render()

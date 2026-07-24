"""6.6 V4 · human-approval-rollback-rope — prediction does not go straight to action.
State chain predict -> review -> act -> appeal -> rollback with different owners.
Single state. ASCII text only.
"""
from _dtviz import diagram, save, box, label, arrow, INK, PRIMARY, PRIMARY_FILL, ORANGE, MUTED

STATES = [
    ("predict", "model", PRIMARY_FILL),
    ("review", "authorized person", "white"),
    ("act", "operator", "white"),
    ("appeal", "subject + reviewer", "white"),
    ("rollback", "on-call", ORANGE),
]


def render():
    fig, ax = diagram()
    label(ax, 8, 8.4, "Safe path: predict does not become act on its own", fs=16, bold=True)
    n = len(STATES)
    for i, (name, owner, face) in enumerate(STATES):
        x = 1.7 + i * 2.9
        box(ax, x - 1.25, 4.4, 2.5, 1.5,
            face=face, edge=(ORANGE if name == "rollback" else (PRIMARY if i == 0 else INK)), lw=2.4)
        if face == ORANGE:
            ax.patches[-1].set_alpha(0.3)
        label(ax, x, 5.35, name, fs=14, bold=True, color=INK)
        label(ax, x, 4.75, owner, fs=11, color=MUTED)
        if i < n - 1:
            arrow(ax, x + 1.3, 5.15, x + 1.6, 5.15, color=INK)
    # rollback loop back
    arrow(ax, 13.4, 4.3, 4.6, 3.2, color=ORANGE, dashed=True, lw=2.4)
    label(ax, 8, 2.6, "rollback returns to a previous approved version", fs=13, color=ORANGE)
    label(ax, 8, 1.5, "No single actor approves every state.", fs=13, color=INK)
    save(fig, "human-approval-rollback-rope", "rope")


if __name__ == "__main__":
    render()

"""6.6 V1 · model-to-policy-gate — simplification is a new artifact, not a copy.
Three versions (model / candidate policy / approved policy) diffed on the same rows.
Single state. ASCII/mathtext only.
"""
from _dtviz import diagram, save, box, label, arrow, INK, PRIMARY, PRIMARY_FILL, ORANGE, MUTED

VERS = [
    ("model tree", "age <= 36.5", PRIMARY_FILL, "learned threshold"),
    ("candidate policy", "age < 40", "white", "rounded for business"),
    ("approved policy", "age < 40 + review", "white", "signed, scoped"),
]


def render():
    fig, ax = diagram()
    label(ax, 8, 8.5, "Rewriting a threshold makes a new artifact to re-verify", fs=16, bold=True)
    for i, (name, rule, face, note) in enumerate(VERS):
        x = 3.0 + i * 5.0
        box(ax, x - 2.2, 4.4, 4.4, 2.0, face=face, edge=(PRIMARY if i == 0 else INK), lw=2.4)
        label(ax, x, 5.85, name, fs=14, bold=True, color=(PRIMARY if i == 0 else INK))
        label(ax, x, 5.15, rule, fs=16, bold=True)
        label(ax, x, 4.65, note, fs=12, color=MUTED)
        if i < 2:
            arrow(ax, x + 2.3, 5.4, x + 2.7, 5.4, color=ORANGE)
    label(ax, 8, 3.0, "diff on fixed holdout: some boundary rows flip prediction",
          fs=15, color=ORANGE, bold=True)
    label(ax, 8, 1.6, "The policy does not inherit the model's behavior automatically.",
          fs=13, color=INK)
    save(fig, "model-to-policy-gate", "gate")


if __name__ == "__main__":
    render()

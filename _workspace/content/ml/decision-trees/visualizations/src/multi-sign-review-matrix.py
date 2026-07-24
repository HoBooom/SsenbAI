"""6.6 V2 · multi-sign-review-matrix — 5 roles x 6 gates; each role sees a different failure.
Critical gates are vetoes, not averaged. Single state. ASCII text only.
"""
from _dtviz import diagram, save, box, label, INK, PRIMARY, PRIMARY_FILL, ORANGE, MUTED

ROLES = ["business", "data", "legal", "safety", "ops"]
GATES = ["action", "lineage", "fairness", "recovery", "metrics", "sign-off"]
# which gate each role primarily owns (marked)
OWN = {"business": {0}, "data": {1}, "legal": {2}, "safety": {3}, "ops": {4, 5}}


def render():
    fig, ax = diagram()
    label(ax, 8, 8.6, "Five signatures, six gates: no single accuracy sign-off", fs=16, bold=True)
    x0, dx = 4.6, 1.75
    y0, dy = 6.7, 1.15
    for g, gate in enumerate(GATES):
        label(ax, x0 + g * dx, y0 + 0.85, gate, fs=11, color=MUTED, ha="center")
    for r, role in enumerate(ROLES):
        y = y0 - r * dy
        label(ax, 2.5, y, role, fs=14, bold=True, ha="left")
        for g in range(len(GATES)):
            cx = x0 + g * dx
            own = g in OWN[role]
            box(ax, cx - 0.7, y - 0.45, 1.4, 0.9,
                face=(PRIMARY_FILL if own else "white"),
                edge=(PRIMARY if own else MUTED), lw=(2.2 if own else 1.4))
            if own:
                label(ax, cx, y, "veto", fs=11, bold=True, color=PRIMARY)
    label(ax, 8, 0.6, "A critical veto is an independent block, not a term in an average.",
          fs=13, color=MUTED)
    save(fig, "multi-sign-review-matrix", "matrix")


if __name__ == "__main__":
    render()

"""6.5 V5 · importance-review-checklist — high importance is not auto-approval.
Five gates (availability, legality, proxy, stability, actionability) across example features;
one critical fail holds the promotion. Single state. ASCII text only.
"""
from _dtviz import diagram, save, box, label, INK, PRIMARY, PRIMARY_FILL, ORANGE, MUTED

GATES = ["availability", "legality", "proxy", "stability", "actionability"]
# pass(True)/fail(False) per feature x gate  (educational example)
FEATS = {
    "balance": [True, True, True, True, True],
    "job":     [True, True, False, True, False],
    "noise_id": [True, False, True, False, True],
}


def render():
    fig, ax = diagram()
    label(ax, 8, 8.5, "One critical fail holds the promotion (no averaging)", fs=16, bold=True)
    x0 = 4.4
    dx = 2.25
    for g, gate in enumerate(GATES):
        label(ax, x0 + g * dx, 7.4, gate, fs=12, color=MUTED, ha="center")
    for r, (feat, marks) in enumerate(FEATS.items()):
        y = 6.4 - r * 1.5
        label(ax, 2.4, y, feat, fs=15, bold=True, color=INK, ha="left")
        for g, ok in enumerate(marks):
            cx = x0 + g * dx
            box(ax, cx - 0.7, y - 0.55, 1.4, 1.1,
                face=(PRIMARY_FILL if ok else ORANGE),
                edge=(PRIMARY if ok else ORANGE), lw=2.0)
            if not ok:
                ax.patches[-1].set_alpha(0.35)
            label(ax, cx, y, ("PASS" if ok else "VETO"), fs=12,
                  bold=True, color=(PRIMARY if ok else ORANGE))
    label(ax, 8, 0.7, "job (proxy, actionability) and noise_id (legality, stability) are held.",
          fs=13, color=MUTED)
    save(fig, "importance-review-checklist", "checklist")


if __name__ == "__main__":
    render()

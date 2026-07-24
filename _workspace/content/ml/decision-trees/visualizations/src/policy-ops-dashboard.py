"""6.6 V5 · policy-ops-dashboard — link input, human, path, outcome metrics.
Real from cell ml-06-06-monitor: requests 6, override_rate 0.333, invalid_rate 0.167, age_mean 42.5.
Single state metric cards with thresholds. ASCII text only.
"""
from _dtviz import diagram, save, box, label, INK, PRIMARY, PRIMARY_FILL, ORANGE, MUTED

# (name, value, threshold, over)
CARDS = [
    ("requests", "6", "-", False),
    ("override rate", "0.333", "> 0.20", True),
    ("invalid rate", "0.167", "> 0.10", True),
    ("input age mean", "42.5", "-", False),
]


def render():
    fig, ax = diagram()
    label(ax, 8, 8.5, "Metrics visible before outcome labels arrive", fs=17, bold=True)
    for i, (name, val, thr, over) in enumerate(CARDS):
        cx = 4.2 if i % 2 == 0 else 11.8
        cy = 6.0 if i < 2 else 2.9
        edge = ORANGE if over else PRIMARY
        box(ax, cx - 3.2, cy - 1.15, 6.4, 2.3, face=("white" if not over else PRIMARY_FILL),
            edge=edge, lw=2.4)
        label(ax, cx, cy + 0.55, name, fs=15, color=MUTED, bold=True)
        label(ax, cx, cy - 0.15, val, fs=26, bold=True, color=(ORANGE if over else INK))
        if thr != "-":
            label(ax, cx, cy - 0.8, f"alert threshold  {thr}", fs=12,
                  color=(ORANGE if over else MUTED))
    label(ax, 8, 0.7, "Override 0.333 and invalid 0.167 are reported apart from accuracy.",
          fs=13, color=MUTED)
    save(fig, "policy-ops-dashboard", "dashboard")


if __name__ == "__main__":
    render()

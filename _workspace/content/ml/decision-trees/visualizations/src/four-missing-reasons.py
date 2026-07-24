"""6.4 V1 · four-missing-reasons — one NaN can hide four different causes.
Cards: not collected / sensor failure / not applicable / withheld, each with a handling note.
Single state. ASCII text only.
"""
from _dtviz import diagram, save, box, label, INK, PRIMARY, PRIMARY_FILL, ORANGE, MUTED

CARDS = [
    ("not collected", "no question asked", "impute + indicator"),
    ("sensor failure", "collection broke", "watch channel rate"),
    ("not applicable", "item does not apply", "separate category"),
    ("withheld", "user did not share", "do not equate to failure"),
]


def render():
    fig, ax = diagram()
    label(ax, 8, 8.5, "Same NaN, four different generating causes", fs=17, bold=True)
    for i, (title, mean, act) in enumerate(CARDS):
        cx = 4.2 if i % 2 == 0 else 11.8
        cy = 6.0 if i < 2 else 2.9
        box(ax, cx - 3.3, cy - 1.1, 6.6, 2.2, face=PRIMARY_FILL, edge=PRIMARY, lw=2.2)
        label(ax, cx, cy + 0.6, f"NaN  ->  {title}", fs=16, bold=True, color=INK)
        label(ax, cx, cy - 0.05, mean, fs=14, color=MUTED)
        label(ax, cx, cy - 0.65, f"handling: {act}", fs=13, color=ORANGE)
    save(fig, "four-missing-reasons", "reasons")


if __name__ == "__main__":
    render()

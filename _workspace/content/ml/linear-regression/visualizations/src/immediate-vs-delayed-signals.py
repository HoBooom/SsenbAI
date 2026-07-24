"""4.7 V6 immediate-vs-delayed-signals. Two-rail timeline: at request time only proxy
signals (schema errors, missing rate, range violations, prediction distribution); real MAE
8.364 and coverage arrive only after labels. Single state: before labels you cannot know
the true error."""
from _lrviz import new_fig, blank, save1280, out_dir_for, box, txt, arrow, title, \
    INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT, GREEN

OUT = out_dir_for("immediate-vs-delayed-signals")


def render():
    fig, ax = new_fig(); blank(ax)
    title(ax, "immediate proxy signals vs delayed true error")
    # top rail: immediate
    ax.plot([12, 116], [50, 50], color=PRIMARY, linewidth=3.0, zorder=1)
    txt(ax, 64, 60, "REQUEST TIME : proxy signals only (available now)", fs=17, color=PRIMARY, weight="bold")
    imm = ["schema error rate", "missing rate", "range violation rate", "prediction distribution"]
    for i, s in enumerate(imm):
        x = 20 + i * 26
        box(ax, x - 11, 45, 22, 9, face=PRIMARY_FILL, edge=PRIMARY, radius=0.5)
        txt(ax, x, 49.5, s, fs=11.5, color=INK)
        if i < 3:
            arrow(ax, x + 11, 50, x + 15, 50, color=PRIMARY, lw=2.0)
    # divider / wait
    txt(ax, 64, 38, "... wait for strength-test labels to arrive ...", fs=14, color=MUTED, weight="bold")
    # bottom rail: delayed
    ax.plot([12, 116], [24, 24], color=ORANGE, linewidth=3.0, linestyle="--", zorder=1)
    txt(ax, 64, 32, "AFTER LABELS : true error (delayed)", fs=17, color=ORANGE, weight="bold")
    dl = [("batch MAE", "8.364"), ("coverage", "check vs interval"), ("slice MAE", "by age / mix")]
    for i, (s, v) in enumerate(dl):
        x = 30 + i * 34
        box(ax, x - 13, 18, 26, 9.5, face=ORANGE_FILL, edge=ORANGE, radius=0.5)
        txt(ax, x, 24.2, s, fs=12.5, color=INK)
        txt(ax, x, 20.3, v, fs=13, color=ORANGE, weight="bold")
    txt(ax, 64, 9, "before labels arrive you cannot know the real error - only proxy signals",
        fs=15, color=INK, weight="bold")
    txt(ax, 64, 4, "MAE 8.364 is a code-path check value, not an operational threshold", fs=13, color=MUTED)
    save1280(fig, OUT, "timeline")


render()

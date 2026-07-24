"""4.5 V5 coef-vs-prediction-stability. Two very different axes: coefficients swing to
about +-1070 between the exact and jittered binder models, while predictions on the same
20 rows differ by at most 9.611 MPa. Single state - warn the scales are not the same."""
from _lrviz import new_fig, blank, save1280, out_dir_for, box, txt, arrow, title, \
    INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT

OUT = out_dir_for("coef-vs-prediction-stability")


def render():
    fig, ax = new_fig(); blank(ax)
    title(ax, "coefficients explode, predictions barely move")
    ax.plot([64, 64], [8, 58], color=FAINT, linewidth=1.6, linestyle="--")
    # left : coefficient axis +-1070
    txt(ax, 31, 60, "COEFFICIENT axis", fs=17, color=ORANGE, weight="bold")
    cx = 31; base = 33
    ax.plot([cx, cx], [base - 22, base + 22], color=INK, linewidth=2.0)
    ax.plot([cx - 14, cx + 14], [base, base], color=FAINT, linewidth=1.2)
    for v, lab in [(1070, "+1070"), (-1070, "-1070")]:
        yy = base + 20 * v / 1200
        ax.scatter([cx], [yy], s=150, color=ORANGE, zorder=4)
        txt(ax, cx + 3, yy, lab, fs=15, color=ORANGE, ha="left", weight="bold")
    ax.scatter([cx], [base + 20 * 0.1 / 1200], s=90, color=PRIMARY, zorder=4)
    txt(ax, cx - 3, base, "exact ~ 0.04 .. 0.10", fs=12, color=PRIMARY, ha="right")
    txt(ax, cx, base - 25, "scale : +-1200", fs=13, color=MUTED)
    # right : prediction axis +-10
    txt(ax, 97, 60, "PREDICTION axis", fs=17, color=PRIMARY, weight="bold")
    px = 97
    ax.plot([px, px], [base - 22, base + 22], color=INK, linewidth=2.0)
    ax.plot([px - 14, px + 14], [base, base], color=FAINT, linewidth=1.2)
    yy = base + 20 * 9.611 / 12
    ax.scatter([px], [yy], s=150, color=PRIMARY, zorder=4)
    txt(ax, px + 3, yy, "max diff 9.611 MPa", fs=15, color=PRIMARY, ha="left", weight="bold")
    ax.scatter([px], [base], s=90, color=PRIMARY, zorder=4)
    txt(ax, px, base - 25, "scale : +-12", fs=13, color=MUTED)
    # warning (placed in the empty center gap, above the markers)
    box(ax, 38, 44, 52, 7, face=ORANGE_FILL, edge=ORANGE, lw=2.0, radius=0.5)
    txt(ax, 64, 47.5, "DIFFERENT SCALES", fs=15, color=INK, weight="bold")
    txt(ax, 64, 44.6, "coef range ~100x prediction range", fs=11.5, color=INK)
    txt(ax, 64, 5.5, "rank 3 of 4 (exact binder) ; a tiny jitter reshuffles coefficients but not the fit",
        fs=13, color=MUTED)
    save1280(fig, OUT, "stability")


render()

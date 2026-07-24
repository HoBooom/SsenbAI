import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

# V9-2-3 · Missing default direction, learned per split.
# 8 rows: 3 known-left, 3 known-right, 2 missing. lambda=1.
#   known-left  : sum G=-6, sum H=4  (3 rows)
#   known-right : sum G= 3, sum H=4  (3 rows)
#   missing     : sum G=-4, sum H=2  (2 rows)
VIZ = "ml-09-02-missing-direction"
LAM = 1.0
GKL, HKL = -6.0, 4.0
GKR, HKR = 3.0, 4.0
GM, HM = -4.0, 2.0


def s(g, h):
    return g * g / (h + LAM)


def gain(gl, hl, gr, hr):
    gp, hp = gl + gr, hl + hr
    return 0.5 * (s(gl, hl) + s(gr, hr) - s(gp, hp))


# routing missing -> left / right
GAIN_L = gain(GKL + GM, HKL + HM, GKR, HKR)   # 5.8156
GAIN_R = gain(GKL, HKL, GKR + GM, HKR + HM)   # 1.4442


def render(state):
    left = state == "missing-left"
    f, ax = new_fig()
    title(ax, "Missing rows route per split (learned)",
          sub=r"$\lambda=1$;  each split learns where NaN rows go")

    # group legend (top)
    legs = [
        ("known-left  (3)", r"$\Sigma G=-6,\ \Sigma H=4$", PRIMARY),
        ("known-right (3)", r"$\Sigma G= 3,\ \Sigma H=4$", INK),
        ("missing     (2)", r"$\Sigma G=-4,\ \Sigma H=2$", ORANGE),
    ]
    lw = 38.0
    x0 = (W - 3 * lw - 2 * 2) / 2
    for i, (name, sub, col) in enumerate(legs):
        x = x0 + i * (lw + 2)
        box(ax, x, 49, lw, 5.4, face=CANVAS, edge=col, lw=2.4)
        text(ax, x + lw / 2, 52.6, name, size=12.5, color=col, mono=True)
        text(ax, x + lw / 2, 50.4, sub, size=12.5, color=INK)

    # threshold node
    box(ax, 54, 40, 20, 5.6, face=FAINT_FILL, edge=INK, lw=2.6)
    text(ax, 64, 42.8, r"feature $<\ t$", size=15, color=INK)

    # children boxes
    if left:
        lg, lh, lc = GKL + GM, HKL + HM, 5
        rg, rh, rc = GKR, HKR, 3
    else:
        lg, lh, lc = GKL, HKL, 3
        rg, rh, rc = GKR + GM, HKR + HM, 5
    # left child
    box(ax, 10, 24, 34, 10, face=PRIMARY_FILL if left else CANVAS,
        edge=PRIMARY, lw=2.8 if left else 2.2)
    text(ax, 27, 31.5, "left child", size=14, color=PRIMARY)
    text(ax, 27, 28.2, rf"$\Sigma G={lg:.0f},\ \Sigma H={lh:.0f}$", size=14, color=INK)
    text(ax, 27, 25.4, f"{lc} rows", size=12.5, color=MUTED)
    # right child
    box(ax, 84, 24, 34, 10, face=ORANGE_FILL if not left else CANVAS,
        edge=ORANGE if not left else MUTED, lw=2.8 if not left else 2.2)
    text(ax, 101, 31.5, "right child", size=14,
         color=ORANGE if not left else MUTED)
    text(ax, 101, 28.2, rf"$\Sigma G={rg:.0f},\ \Sigma H={rh:.0f}$", size=14, color=INK)
    text(ax, 101, 25.4, f"{rc} rows", size=12.5, color=MUTED)

    # branch arrows threshold -> children
    arrow(ax, 58, 40, 40, 34, color=INK, lw=2.4)
    arrow(ax, 70, 40, 88, 34, color=INK, lw=2.4)

    # missing card + routing arrow
    box(ax, 54, 34.5, 20, 4.4, face=ORANGE_FILL, edge=ORANGE, lw=2.4)
    text(ax, 64, 36.7, "missing (NaN) x2", size=12.5, color=ORANGE)
    if left:
        arrow(ax, 54, 36.7, 44, 29, color=ORANGE, lw=3)
        text(ax, 48, 34.5, "route L", size=12.5, color=ORANGE)
    else:
        arrow(ax, 74, 36.7, 84, 29, color=ORANGE, lw=3)
        text(ax, 80, 34.5, "route R", size=12.5, color=ORANGE)

    # candidate gains
    box(ax, 20, 13, 40, 6.2, face=PRIMARY_FILL if left else CANVAS,
        edge=PRIMARY, lw=2.8 if left else 2.0)
    text(ax, 40, 17.3, r"missing $\to$ L", size=12.5, color=PRIMARY)
    text(ax, 40, 14.6, f"gain = {GAIN_L:.4f}", size=14,
         color=PRIMARY, mono=True)
    box(ax, 68, 13, 40, 6.2, face=ORANGE_FILL if not left else CANVAS,
        edge=ORANGE if not left else MUTED, lw=2.8 if not left else 2.0)
    text(ax, 88, 17.3, r"missing $\to$ R", size=12.5,
         color=ORANGE if not left else MUTED)
    text(ax, 88, 14.6, f"gain = {GAIN_R:.4f}", size=14, color=INK, mono=True)

    winner = "L" if GAIN_L > GAIN_R else "R"
    badge(ax, 64, 8.4, f"chosen route: missing -> {winner}  (higher gain)",
          face=INK, size=13, pad_w=70)
    caption(ax, "Missing direction is learned per split, not a global average.")
    save(f, VIZ, state)


if __name__ == "__main__":
    render("missing-left")
    render("missing-right")

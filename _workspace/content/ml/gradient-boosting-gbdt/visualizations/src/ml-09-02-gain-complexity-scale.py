import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

# V9-2-1 · Gain vs complexity: the deliberation scale.
# Fixed: GL=-6, HL=4, GR=2, HR=3, lambda=2, gamma=0.5 (same as practice 1).
VIZ = "ml-09-02-gain-complexity-scale"
GL, HL, GR, HR = -6.0, 4.0, 2.0, 3.0


def scores(lam, gam):
    sL = GL * GL / (HL + lam)
    sR = GR * GR / (HR + lam)
    sP = (GL + GR) ** 2 / (HL + HR + lam)
    gain = 0.5 * (sL + sR - sP) - gam
    return sL, sR, sP, gain


def draw_scale(ax, deg, children_val, cost_val):
    # fulcrum stand
    box(ax, 54, 20, 20, 3, face=FAINT_FILL, edge=INK, lw=2.4)
    hairline(ax, 60, 23, 64, 50, color=MUTED, lw=3)
    hairline(ax, 68, 23, 64, 50, color=MUTED, lw=3)
    # beam
    th = np.radians(deg)
    Lh = 25.0
    lx, ly = 64 - Lh * np.cos(th), 50 - Lh * np.sin(th)
    rx, ry = 64 + Lh * np.cos(th), 50 + Lh * np.sin(th)
    hairline(ax, lx, ly, rx, ry, color=INK, lw=4)
    # left pan (children leaf scores)
    hairline(ax, lx, ly, lx, ly - 5, color=INK, lw=2)
    box(ax, lx - 9, ly - 8.5, 18, 3.4, face=PRIMARY_FILL, edge=PRIMARY, lw=2.6)
    text(ax, lx, ly - 6.8, f"{children_val:.4f}", size=15, color=PRIMARY)
    text(ax, lx, ly - 10.8, "L + R leaf score", size=12.5, color=MUTED)
    # right pan (parent + gamma cost)
    hairline(ax, rx, ry, rx, ry - 5, color=INK, lw=2)
    box(ax, rx - 9, ry - 8.5, 18, 3.4, face=ORANGE_FILL, edge=ORANGE, lw=2.6)
    text(ax, rx, ry - 6.8, f"{cost_val:.4f}", size=15, color=ORANGE)
    text(ax, rx, ry - 10.8, r"parent + $\gamma$", size=12.5, color=MUTED)


def terms_strip(ax, sL, sR, sP, gam, gain):
    labels = ["left score", "right score", "parent", r"$\gamma$ cost", "gain"]
    vals = [f"{sL:.4f}", f"{sR:.4f}", f"{sP:.4f}", f"{gam:.4f}", f"{gain:.4f}"]
    w, gap = 21.0, 1.5
    total = 5 * w + 4 * gap
    x0 = (W - total) / 2
    for i, (lab, val) in enumerate(zip(labels, vals)):
        x = x0 + i * (w + gap)
        hot = i == 4
        box(ax, x, 9.5, w, 6.2, face=CANVAS,
            edge=PRIMARY if hot else INK, lw=2.8 if hot else 2.2)
        text(ax, x + w / 2, 14.0, lab, size=12.5, color=MUTED)
        text(ax, x + w / 2, 11.2, val, size=15,
             color=PRIMARY if hot else INK, mono=True)


def render(state, deg, lam, gam):
    f, ax = new_fig()
    title(ax, "Gain vs Complexity: the split scale",
          sub=r"$G_L=-6,\ H_L=4,\ G_R=2,\ H_R=3,\ \lambda=2,\ \gamma=0.5$")
    sL, sR, sP, gain = scores(lam, gam)
    draw_scale(ax, deg, sL + sR, sP + gam)
    badge(ax, 33, 55, "no-regularization" if lam == 0 else "with-regularization",
          face=INK if lam == 0 else PRIMARY, size=13, pad_w=46)
    badge(ax, 99, 55, "SPLIT KEPT", face=PRIMARY, size=13, pad_w=26)
    terms_strip(ax, sL, sR, sP, gam, gain)
    caption(ax, r"Regularization ($\lambda,\gamma$) lifts the cost pan: a split must clear the complexity price.")
    save(f, VIZ, state)


if __name__ == "__main__":
    render("no-regularization", deg=9.5, lam=0.0, gam=0.0)
    render("with-regularization", deg=4.5, lam=2.0, gam=0.5)

#!/usr/bin/env python3
"""ml-09-03-order-vs-set (V9-3-5) — number order vs category set.

Left  = fake ordered number line 1 < 2 < 3 (codes as if numeric -> false order).
Right = category card set {payg, contract} + unknown token ('no order').
Fixed mapping: payg->1, contract->2, unknown->3. States as-numeric / as-category
change the possible splits: ordered thresholds (2) vs category subsets (3).
The middle category (contract) cannot be isolated under a false numeric order.
All frame text ASCII/mathtext. Numbers/mapping hardcoded (deterministic).
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

VIZ = "ml-09-03-order-vs-set"

CATS = [("payg", 1), ("contract", 2), ("unknown", 3)]


def render(state):
    numeric = state == "as-numeric"
    f, ax = new_fig()
    title(ax, "number order vs category set",
          sub="Tariff Plan code:  payg=1  contract=2  unknown=3")

    la = PRIMARY if numeric else MUTED       # left accent
    ra = MUTED if numeric else PRIMARY        # right accent
    lface = PRIMARY_FILL if numeric else FAINT_FILL
    rface = FAINT_FILL if numeric else PRIMARY_FILL

    # panel frames
    box(ax, 4, 30, 58, 26, face=CANVAS, edge=la, lw=(3.0 if numeric else 1.8))
    box(ax, 66, 30, 58, 26, face=CANVAS, edge=ra, lw=(3.0 if not numeric else 1.8))
    text(ax, 33, 53, "AS NUMERIC CODE", size=14, color=la)
    text(ax, 95, 53, "AS CATEGORY SET", size=14, color=ra)

    # ---- left: number line 1 < 2 < 3 ----
    hairline(ax, 12, 42, 54, 42, color=(INK if numeric else FAINT), lw=2.2)
    xs = [18, 33, 48]
    for (name, code), xt in zip(CATS, xs):
        hairline(ax, xt, 41, xt, 43, color=(INK if numeric else FAINT), lw=2.0)
        box(ax, xt - 5, 44, 10, 6, face=lface, edge=la, lw=2.0)
        text(ax, xt, 47.6, str(code), size=15, color=(INK if numeric else MUTED))
        text(ax, xt, 39.2, name, size=11, color=(INK if numeric else MUTED))
    text(ax, 33, 51.0, r"$1 < 2 < 3$", size=15, color=la)
    # threshold cuts
    for cx, lab in [(25.5, "cut 1.5"), (40.5, "cut 2.5")]:
        hairline(ax, cx, 37, cx, 50, color=la, lw=2.0, dashed=True)
        text(ax, cx, 35.4, lab, size=10, color=la)
    text(ax, 33, 32.4, "distance implies order (false)", size=11,
         color=(ORANGE if numeric else MUTED))

    # ---- right: category set (no order) ----
    cxs = [76, 95, 114]
    for (name, code), cx in zip(CATS, cxs):
        box(ax, cx - 8, 42, 16, 9, face=rface, edge=ra, lw=2.0)
        text(ax, cx, 47.6, name, size=12, color=(INK if not numeric else MUTED))
        tag = f"code {code}" if code < 3 else "code 3 / unseen"
        text(ax, cx, 44.2, tag, size=9, color=MUTED)
    text(ax, 95, 53.0 - 15.0, "{ payg, contract, unknown }  -- no order", size=11,
         color=(ORANGE if not numeric else MUTED))
    text(ax, 95, 35.0, "any subset can split", size=11,
         color=(PRIMARY if not numeric else MUTED))

    # ---- possible splits list ----
    hairline(ax, 8, 27, 120, 27, color=FAINT, lw=1.6)
    if numeric:
        text(ax, 8, 24, "possible splits: ordered thresholds (2)", size=14,
             color=PRIMARY, ha="left")
        rows = ["payg  |  contract, unknown      (code <= 1.5)",
                "payg, contract  |  unknown      (code <= 2.5)"]
        for r, ry in zip(rows, [19.5, 15.5]):
            text(ax, 12, ry, r, size=12, color=INK, ha="left", mono=True)
        text(ax, 12, 11.0,
             "contract cannot be isolated -- false order hides a split", size=12,
             color=ORANGE, ha="left")
    else:
        text(ax, 8, 24, "possible splits: category subsets (3)", size=14,
             color=PRIMARY, ha="left")
        rows = ["{payg}      |  {contract, unknown}",
                "{contract}  |  {payg, unknown}    <- not orderable",
                "{unknown}   |  {payg, contract}"]
        for r, ry in zip(rows, [20.0, 16.0, 12.0]):
            hi = "not orderable" in r
            text(ax, 12, ry, r, size=12, color=(ORANGE if hi else INK),
                 ha="left", mono=True)

    if numeric:
        caption(ax, "reading code distance as business order invents a ranking")
    else:
        caption(ax, "category set has no order -- splits are subsets, not thresholds")
    save(f, VIZ, state)


if __name__ == "__main__":
    render("as-numeric")
    render("as-category")

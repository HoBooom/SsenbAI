import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

VIZ = "ml-09-04-prefix-counter-receipt"

# payg category across its 3 occurrences (rows 1,3,5 of the fixture): labels 1,0,1
# Each state = one payg encounter. Current label enters the counter only AFTER CTR.
STEPS = {
    # state : (P_before, N_before, y, CTR, P_after, N_after)
    "row-1": (0, 0, 1, 0.500, 1, 1),
    "row-2": (1, 1, 0, 0.750, 1, 2),
    "row-3": (1, 2, 1, 0.500, 2, 3),
}
ORDER = ["row-1", "row-2", "row-3"]
LEDGER = [(1, 1, 0.500), (2, 0, 0.750), (3, 1, 0.500)]  # step, y, CTR


def cross(ax, cx, cy, s=1.6, color=ORANGE, lw=3.0):
    hairline(ax, cx - s, cy - s, cx + s, cy + s, color=color, lw=lw)
    hairline(ax, cx - s, cy + s, cx + s, cy - s, color=color, lw=lw)


def render(state):
    step = ORDER.index(state)
    P0, N0, y, ctr, P1, N1 = STEPS[state]
    f, ax = new_fig()
    title(ax, "Prefix counter receipt -- payg category",
          sub="current label enters the counter only AFTER its CTR is computed")

    # current-row chip
    box(ax, 8, 47, 48, 6.5, face=PRIMARY_FILL, lw=2.4)
    text(ax, 32, 50.2, f"step {step + 1}/3   category=payg   y={y}", size=15)

    # ---- left receipt: BEFORE -> COMPUTE -> AFTER ----
    lx, lw = 8, 48
    # BEFORE
    by = 37.5
    box(ax, lx, by, lw, 7.5, lw=2.4)
    text(ax, 12, by + 5.4, "1. BEFORE", size=12, color=MUTED, ha="left")
    text(ax, 32, by + 2.6, f"positive_so_far = {P0}    count_so_far = {N0}",
         size=13, mono=True)
    # arrow down
    arrow(ax, 32, by - 0.3, 32, by - 3.0, color=INK, lw=2.2, ms=13)
    # COMPUTE
    cy = 26.0
    box(ax, lx, cy, lw, 8.2, face=PRIMARY_FILL, edge=PRIMARY, lw=2.8)
    text(ax, 12, cy + 6.0, "2. COMPUTE CTR", size=12, color=PRIMARY, ha="left")
    text(ax, 32, cy + 3.4, f"CTR = ({P0} + 0.5) / ({N0} + 1)", size=13,
         mono=True, color=PRIMARY)
    text(ax, 32, cy + 0.9, f"    = {ctr:.3f}   (current y NOT counted)",
         size=13, mono=True, color=PRIMARY)
    # arrow down with 'now add label'
    arrow(ax, 32, cy - 0.3, 32, cy - 3.2, color=ORANGE, lw=2.4, ms=13)
    text(ax, 34, cy - 1.9, f"now add current y={y}", size=11, color=ORANGE,
         ha="left")
    # AFTER
    ay = 13.5
    box(ax, lx, ay, lw, 7.5, face=ORANGE_FILL, edge=ORANGE, lw=2.6)
    text(ax, 12, ay + 5.4, "3. AFTER UPDATE", size=12, color=ORANGE, ha="left")
    text(ax, 32, ay + 2.6, f"positive_so_far = {P1}    count_so_far = {N1}",
         size=13, mono=True)

    # ---- right ledger table (fills as we advance) ----
    rx = 70
    cols_w = [16, 14, 22]  # step, y, CTR
    headers = ["step", "y", "CTR"]
    rh = 7.0
    top = 44.0
    cx = rx
    for w, h in zip(cols_w, headers):
        box(ax, cx, top - rh, w, rh, face=FAINT_FILL, lw=2.4)
        text(ax, cx + w / 2, top - rh / 2, h, size=13)
        cx += w
    for r, (s, ly, lc) in enumerate(LEDGER):
        rowtop = top - rh * (r + 2)
        done = r <= step
        cur = r == step
        cx = rx
        cells = [str(s), str(ly), f"{lc:.3f}"]
        for k, (w, val) in enumerate(zip(cols_w, cells)):
            if not done:
                fc, tc = CANVAS, FAINT
            elif cur:
                fc, tc = PRIMARY_FILL, INK
            else:
                fc, tc = CANVAS, MUTED
            box(ax, cx, rowtop, w, rh, face=fc, lw=2.2 if done else 1.6,
                edge=INK if done else FAINT)
            text(ax, cx + w / 2, rowtop + rh / 2, val if done else "-",
                 size=13, mono=True, color=tc)
            cx += w
    text(ax, rx, top + 3.2, "receipt ledger", size=13, color=MUTED, ha="left")
    # forbidden: current label into the BEFORE counter
    cross(ax, 62, by + 3.7)
    text(ax, 62, by + 8.0, "y not in", size=10.5, color=ORANGE)
    text(ax, 62, by + 5.8, "counter yet", size=10.5, color=ORANGE)

    caption(ax, f"CTR = (positive_so_far + 0.5)/(count_so_far + 1) = {ctr:.3f}  BEFORE adding this row's y")
    save(f, VIZ, state)


for s in ORDER:
    render(s)

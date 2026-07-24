import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

VIZ = "ml-09-07-canary-rollback"

STAGES = [
    ("champion", "bundle v11"),
    ("shadow",   "bundle v12"),
    ("canary",   "bundle v12"),
    ("promote",  "bundle v12"),
]
SW, SH, SY = 22.0, 13.0, 45.0
SX0, SGAP = 6.0, 8.0
CENTERS = [SX0 + SW / 2 + i * (SW + SGAP) for i in range(4)]

GATES = ["schema", "latency", "score", "label-ready"]

STATES = {
    "promote": {
        "traffic": ["100%", "0% mirror", "5%", "100%"],
        "gate_state": ["PASS", "PASS", "PASS", "PENDING"],
        "evidence": "evidence: schema + latency + score pass",
        "sub": "forward promotion path; canary labels still pending",
        "cap": "operational-stability pass is not a performance promotion",
        "rollback": False,
    },
    "rollback": {
        "traffic": ["100%", "0% mirror", "0%", "-"],
        "gate_state": ["PASS", "PASS", "FAIL", "PENDING"],
        "evidence": "incident: reason + time + cohort + bundle",
        "sub": "score gate fails -> return to the previous bundle",
        "cap": "rollback restores the whole bundle v11, not just the model file",
        "rollback": False,
    },
}


def gate_color(g):
    return {"PASS": PRIMARY, "FAIL": ORANGE, "PENDING": MUTED}[g]


def frame(state):
    fig, ax = new_fig()
    spec = STATES[state]
    is_rb = state == "rollback"
    title(ax, "canary promotion and full-bundle rollback", sub=spec["sub"])

    fwd_col = MUTED if is_rb else PRIMARY
    # forward arrows
    for i in range(3):
        arrow(ax, CENTERS[i] + SW / 2, SY + SH / 2,
              CENTERS[i + 1] - SW / 2, SY + SH / 2, color=fwd_col, lw=2.8,
              dashed=is_rb)

    # stage boxes
    for i, (name, ver) in enumerate(STAGES):
        cx = CENTERS[i]
        if is_rb:
            active = (i == 0)
            edge = ORANGE if i == 0 else FAINT
            face = ORANGE_FILL if i == 0 else FAINT_FILL
        else:
            active = True
            edge = PRIMARY
            face = PRIMARY_FILL if i == 3 else CANVAS
        box(ax, cx - SW / 2, SY, SW, SH, face=face, edge=edge, lw=3.0)
        tc = INK if active else MUTED
        text(ax, cx, SY + 8.6, name, size=13, color=tc)
        text(ax, cx, SY + 4.0, ver, size=10.5, color=tc if active else MUTED,
             mono=True)
        text(ax, cx, SY - 2.4, "traffic " + spec["traffic"][i], size=10.5,
             color=MUTED, mono=True)

    # rollback arrow: promote/canary path back to champion (previous bundle)
    rb_col = ORANGE if is_rb else FAINT
    arrow(ax, CENTERS[2], SY - 5.0, CENTERS[0], SY - 5.0, color=rb_col,
          lw=3.0 if is_rb else 2.0, dashed=True)
    text(ax, (CENTERS[0] + CENTERS[2]) / 2, SY - 7.8,
         "rollback -> previous bundle v11", size=11,
         color=ORANGE if is_rb else MUTED)

    # promotion gates strip
    box(ax, 6.0, 23.0, 116.0, 12.0, face=CANVAS, edge=INK, lw=2.4)
    text(ax, 12.0, 31.6, "gates", size=12, color=MUTED, ha="left")
    gw = 26.0
    for k, g in enumerate(GATES):
        gx = 20.0 + k * gw
        st = spec["gate_state"][k]
        gc = gate_color(st)
        box(ax, gx, 25.4, gw - 3.0, 7.2, face=CANVAS, edge=gc, lw=2.2)
        text(ax, gx + (gw - 3.0) / 2, 30.4, g, size=10.5, color=INK)
        text(ax, gx + (gw - 3.0) / 2, 27.0, st, size=10.5, color=gc, mono=True)

    badge(ax, W / 2, 10.0, spec["evidence"],
          face=ORANGE if is_rb else PRIMARY, size=14,
          pad_w=1.22 * len(spec["evidence"]) + 3.0)
    caption(ax, spec["cap"])
    save(fig, VIZ, state)


for s in ("promote", "rollback"):
    frame(s)

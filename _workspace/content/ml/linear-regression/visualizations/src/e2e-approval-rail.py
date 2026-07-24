"""4.7 V3 e2e-approval-rail. Ten-stage approval rail from purpose to serve+monitor, each
stage carrying artifact / evidence / owner / fail-action. Single state: a license HOLD or a
schema FAIL cannot be covered by a good RMSE."""
from _lrviz import new_fig, blank, save1280, out_dir_for, box, txt, arrow, title, \
    INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT, GREEN, RED

OUT = out_dir_for("e2e-approval-rail")
# stage, status, fail-action
STAGES = [
    ("purpose", "pass", "reject scope"),
    ("contract", "pass", "reject payload"),
    ("license", "pass", "hold data"),
    ("split", "pass", "re-split"),
    ("prep", "pass", "block leak"),
    ("fit", "pass", "retune"),
    ("calib", "pass", "revise band"),
    ("test", "pass", "no overclaim"),
    ("artifact", "pass", "reject bundle"),
    ("monitor", "pending", "probe drift"),
]
SC = {"pass": GREEN, "hold": RED, "pending": ORANGE}


def render():
    fig, ax = new_fig(); blank(ax)
    title(ax, "regression E2E approval rail : evidence at every stage")
    ax.plot([8, 120], [46, 46], color=FAINT, linewidth=3.0, zorder=1)
    n = len(STAGES); w = 10.4; x0 = 8.5
    for i, (name, status, fail) in enumerate(STAGES):
        x = x0 + i * 11.2
        c = SC[status]
        box(ax, x, 40, w, 12, face="#ffffff", edge=c, lw=2.4, radius=0.5)
        txt(ax, x + w / 2, 49.6, str(i + 1), fs=12, color=c, weight="bold")
        txt(ax, x + w / 2, 45.8, name, fs=9, color=INK)
        txt(ax, x + w / 2, 42, status.upper(), fs=8.5, color=c, weight="bold")
        # fail action below
        txt(ax, x + w / 2, 35, "fail:", fs=8, color=MUTED)
        txt(ax, x + w / 2, 32, fail, fs=8, color=INK)
        if i < n - 1:
            ax.plot([x + w, x + 11.2], [46, 46], color=c, linewidth=2.0, zorder=2)
    # callout
    box(ax, 30, 16, 68, 8, face=ORANGE_FILL, edge=ORANGE, lw=2.2, radius=0.5)
    txt(ax, 64, 20, "a license HOLD or schema FAIL cannot be covered by a good RMSE", fs=15,
        color=INK, weight="bold")
    txt(ax, 64, 8, "stage 3 (license) is a precondition ; stage 10 stays pending until labels arrive",
        fs=13, color=MUTED)
    save1280(fig, OUT, "rail")


render()

"""4.5 V1 coef-says-not-says. Same cement coefficient 0.12; what a sentence may claim
depends on the study design. States observational / experimental flip the allowed
sentences. Left = model view (hold columns fixed); right = reality (mix co-varies)."""
from _lrviz import new_fig, blank, save1280, out_dir_for, box, txt, title, \
    INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT, GREEN, RED

OUT = out_dir_for("coef-says-not-says")


def render(sid):
    fig, ax = new_fig(); blank(ax)
    title(ax, "what a coefficient says depends on the study design")
    # shared coefficient card
    box(ax, 48, 58, 32, 8, face="#eef2f7", edge=INK, lw=2.4, radius=0.6)
    txt(ax, 64, 62, "cement coef = 0.12  (same number in both cases)", fs=15, color=INK, weight="bold")
    # two views
    box(ax, 8, 40, 50, 13, face=PRIMARY_FILL, edge=PRIMARY, radius=0.8)
    txt(ax, 33, 49.5, "MODEL VIEW", fs=15, color=PRIMARY, weight="bold")
    txt(ax, 33, 45, "other columns held fixed", fs=13, color=INK)
    txt(ax, 33, 42, "inside the fitted equation", fs=13, color=INK)
    box(ax, 70, 40, 50, 13, face=ORANGE_FILL, edge=ORANGE, radius=0.8)
    txt(ax, 95, 49.5, "REALITY", fs=15, color=ORANGE, weight="bold")
    txt(ax, 95, 45, "mix and process co-vary", fs=13, color=INK)
    txt(ax, 95, 42, "columns rarely stay fixed", fs=13, color=INK)
    # assumption toggle
    obs = sid == "observational"
    label = "assumption : OBSERVATIONAL association" if obs else "assumption : CONTROLLED experiment"
    box(ax, 30, 31, 68, 6.5, face="#ffffff", edge=INK, lw=2.2, radius=0.5)
    txt(ax, 64, 34.2, label, fs=16, color=INK, weight="bold")
    # sentence verdicts
    rows = [
        ("higher cement is associated with higher predicted strength", True, True),
        ("holding water and age fixed, prediction rises 0.12 MPa / (kg/m3)", True, True),
        ("raising cement WILL cause strength to rise", False, True),
    ]
    for i, (s, ok_obs, ok_exp) in enumerate(rows):
        yv = 24 - i * 6.5
        ok = ok_obs if obs else ok_exp
        mark = "OK  " if ok else "NO  "
        col = GREEN if ok else RED
        box(ax, 12, yv - 2.6, 104, 5.4, face="#ffffff", edge=col, lw=1.8, radius=0.4)
        txt(ax, 17, yv, mark, fs=15, color=col, weight="bold")
        txt(ax, 22, yv, s, fs=13.5, color=INK, ha="left")
    txt(ax, 64, 3, "the coefficient number is identical - only a study design can license a causal claim",
        fs=13, color=MUTED)
    save1280(fig, OUT, sid)


for sid in ("observational", "experimental"):
    render(sid)

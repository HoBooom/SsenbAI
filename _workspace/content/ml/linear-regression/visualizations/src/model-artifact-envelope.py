"""4.7 V5 model-artifact-envelope. The deployable unit is a bundle, not just the estimator:
schema.json, pipeline, model card, metrics, license evidence, version lock. Single state:
without a feature-order card, a shape-correct payload can still produce wrong predictions."""
from _lrviz import new_fig, blank, save1280, out_dir_for, box, txt, title, \
    INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT, GREEN

OUT = out_dir_for("model-artifact-envelope")
CARDS = [
    ("schema.json", "8 feature names + order + units + ranges", "wrong order -> wrong prediction"),
    ("pipeline", "StandardScaler + Ridge(alpha=1.0)", "raw estimator loses preprocessing"),
    ("model card", "purpose, data, limits, owner", "unknown intended use"),
    ("metrics", "test RMSE / MAE / coverage", "no quality baseline"),
    ("license evidence", "CC BY 4.0 URL + checked date", "redistribution blocked"),
    ("version lock", "sklearn 1.6.1, data v1, git sha", "irreproducible results"),
]


def render():
    fig, ax = new_fig(); blank(ax)
    title(ax, "model artifact envelope : a bundle, not a bare estimator")
    # envelope outline
    box(ax, 6, 8, 116, 52, face="#fbfdff", edge=INK, lw=2.6, radius=1.0)
    txt(ax, 64, 56, "concrete-reg-v1  deployment bundle", fs=15, color=INK, weight="bold")
    xs = [10, 48, 86]; ys = [34, 12]
    for i, (name, detail, fail) in enumerate(CARDS):
        cx = xs[i % 3]; cy = ys[i // 3]
        hot = name == "schema.json"
        box(ax, cx, cy, 34, 18, face=PRIMARY_FILL if hot else "#ffffff",
            edge=PRIMARY if hot else INK, lw=2.6 if hot else 1.8, radius=0.6)
        txt(ax, cx + 17, cy + 14, name, fs=14, color=PRIMARY if hot else INK, weight="bold")
        txt(ax, cx + 17, cy + 9.5, detail, fs=10, color=INK)
        txt(ax, cx + 17, cy + 4, "missing -> %s" % fail, fs=9.5, color=ORANGE)
    txt(ax, 64, 4, "feature-order card missing -> shape is fine but predictions are wrong",
        fs=14, color=INK, weight="bold")
    save1280(fig, OUT, "envelope")


render()

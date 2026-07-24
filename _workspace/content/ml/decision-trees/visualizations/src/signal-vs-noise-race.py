"""6.5 V2 · signal-vs-noise-race — MDI can rank ID noise near real signal; permutation does not.
Real from cell ml-06-05-importance: MDI signal 0.501 / noise_id 0.499; perm 0.236 / 0.041.
Two states (metric toggle). ASCII text only.
"""
from _dtviz import plot, save, INK, PRIMARY, ORANGE, MUTED

MDI = {"signal": 0.501, "noise_id": 0.499}
PERM = {"signal": 0.236, "noise_id": 0.041}


def _bars(values, title, sid, note):
    fig, ax = plot()
    names = list(values.keys())
    vals = [values[n] for n in names]
    colors = [PRIMARY, ORANGE]
    ax.bar(names, vals, color=colors, width=0.5, zorder=3)
    for i, v in enumerate(vals):
        ax.text(i, v + 0.012, f"{v:.3f}", ha="center", fontsize=16, color=INK, fontweight="bold")
    ax.set_ylim(0, 0.6)
    ax.set_ylabel("importance", fontsize=16, color=INK)
    ax.set_title(title, fontsize=16, color=INK)
    ax.text(0.5, 0.55, note, ha="center", fontsize=13, color=MUTED, transform=ax.transData)
    save(fig, "signal-vs-noise-race", sid)


def render():
    _bars(MDI, "MDI: noise_id looks almost as important as signal", "mdi",
          "high-cardinality ID gets many split chances")
    _bars(PERM, "Permutation on holdout: noise_id collapses", "permutation",
          "signal 0.236 vs noise_id 0.041")


if __name__ == "__main__":
    render()

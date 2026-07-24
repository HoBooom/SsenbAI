"""6.4 V5 · data-quality-dashboard — early signals visible before outcome labels.
Deterministic synthetic operational series for missing / unknown / invalid rates with a
warning threshold. Single state. ASCII text only.
"""
from _dtviz import plot, save, INK, PRIMARY, ORANGE, MUTED, FAINT

HOURS = list(range(1, 13))
MISSING = [.04, .05, .04, .06, .05, .07, .06, .08, .07, .09, .08, .10]
UNKNOWN = [.02, .02, .03, .03, .04, .05, .07, .11, .14, .18, .21, .24]
INVALID = [.00, .01, .00, .01, .01, .02, .02, .03, .03, .04, .05, .06]
THRESH = 0.15


def render():
    fig, ax = plot()
    ax.plot(HOURS, MISSING, color=PRIMARY, lw=2.8, marker="o", label="missing rate")
    ax.plot(HOURS, UNKNOWN, color=ORANGE, lw=2.8, marker="s", label="unknown rate")
    ax.plot(HOURS, INVALID, color=MUTED, lw=2.4, marker="^", label="invalid schema rate")
    ax.axhline(THRESH, color=INK, lw=1.6, ls=(0, (6, 4)))
    ax.text(1.1, THRESH + 0.005, "warning threshold = 0.15", fontsize=13, color=INK)
    ax.set_xlim(1, 12)
    ax.set_ylim(0, 0.28)
    ax.set_xlabel("time window (hour)", fontsize=15, color=INK)
    ax.set_ylabel("rate", fontsize=15, color=INK)
    ax.set_title("Unknown rate crosses threshold before any outcome label arrives",
                 fontsize=15, color=INK)
    ax.legend(loc="upper left", fontsize=13, frameon=True)
    save(fig, "data-quality-dashboard", "dashboard")


if __name__ == "__main__":
    render()

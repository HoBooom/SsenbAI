"""6.4 V5 · data-quality-dashboard — early signals visible before outcome labels.
Deterministic synthetic operational series for missing / unknown / invalid rates with a
warning threshold. Single state.
"""
from _dtviz import plot, save, L, INK, PRIMARY, ORANGE, MUTED, FAINT

HOURS = list(range(1, 13))
MISSING = [.04, .05, .04, .06, .05, .07, .06, .08, .07, .09, .08, .10]
UNKNOWN = [.02, .02, .03, .03, .04, .05, .07, .11, .14, .18, .21, .24]
INVALID = [.00, .01, .00, .01, .01, .02, .02, .03, .03, .04, .05, .06]
THRESH = 0.15


def render():
    fig, ax = plot()
    ax.plot(HOURS, MISSING, color=PRIMARY, lw=2.8, marker="o",
            label=L("결측률(missing)", "missing rate"))
    ax.plot(HOURS, UNKNOWN, color=ORANGE, lw=2.8, marker="s",
            label=L("unknown 비율", "unknown rate"))
    ax.plot(HOURS, INVALID, color=MUTED, lw=2.4, marker="^",
            label=L("스키마 위반율", "invalid schema rate"))
    ax.axhline(THRESH, color=INK, lw=1.6, ls=(0, (6, 4)))
    ax.text(1.1, THRESH + 0.005, L("경고 임계값 = 0.15", "warning threshold = 0.15"),
            fontsize=13, color=INK)
    ax.set_xlim(1, 12)
    ax.set_ylim(0, 0.28)
    ax.set_xlabel(L("시간 창(시간)", "time window (hour)"), fontsize=15, color=INK)
    ax.set_ylabel(L("비율", "rate"), fontsize=15, color=INK)
    ax.set_title(L("결과 라벨이 도착하기 전에 unknown 비율이 먼저 임계값을 넘습니다",
                   "Unknown rate crosses threshold before any outcome label arrives"),
                 fontsize=15, color=INK)
    ax.legend(loc="upper left", fontsize=13, frameon=True)
    save(fig, "data-quality-dashboard", "dashboard")


if __name__ == "__main__":
    render()

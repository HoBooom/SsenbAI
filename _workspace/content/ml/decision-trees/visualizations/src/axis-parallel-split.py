"""6.1 V2 · axis-parallel-split — tree geometry is axis-parallel rectangles.
age x balance scatter; a vertical split then a horizontal split; a diagonal that one
question cannot express. Illustrative synthetic 8-row fixture.
분기 조건(age = 42 / balance = 700)과 열 이름은 원문 유지.
"""
from _dtviz import plot, save, L, INK, PRIMARY, ORANGE, MUTED, FAINT

# synthetic 8 rows in age x balance (illustrative concept figure, not the fitted tree)
AGE = [25, 35, 45, 55, 30, 40, 50, 60]
BAL = [100, 900, 200, 1200, 300, 1500, 500, 1800]
LAB = [0, 0, 0, 1, 0, 1, 1, 1]
BAL_T = 700   # vertical split (balance)
AGE_T = 42    # horizontal split (age)


def _scatter(ax):
    for a, b, l in zip(AGE, BAL, LAB):
        ax.scatter(a, b, s=180, zorder=3, linewidth=2.2,
                   marker=("o" if l == 0 else "s"),
                   facecolor=("white" if l == 0 else PRIMARY),
                   edgecolor=(INK if l == 0 else PRIMARY))
    ax.set_xlim(20, 65)
    ax.set_ylim(0, 2000)
    ax.set_xlabel("age", fontsize=18, color=INK)
    ax.set_ylabel("balance", fontsize=18, color=INK)


def render():
    # state 1: one split
    fig, ax = plot()
    _scatter(ax)
    ax.axvline(AGE_T, color=PRIMARY, lw=3, zorder=2)
    ax.text(AGE_T + 0.4, 1880, "age = 42", fontsize=15, color=PRIMARY)
    ax.set_title(L("축에 평행한 질문 하나가 평면을 두 쪽으로 가릅니다",
                   "One axis-parallel question splits the plane into two half-planes"),
                 fontsize=16, color=INK)
    save(fig, "axis-parallel-split", "one-split")

    # state 2: two splits -> rectangles, plus a diagonal that needs many steps
    fig, ax = plot()
    _scatter(ax)
    ax.axvline(AGE_T, color=PRIMARY, lw=3, zorder=2)
    ax.plot([AGE_T, 65], [BAL_T, BAL_T], color=PRIMARY, lw=3, zorder=2)
    ax.text(AGE_T + 0.4, 1880, "age = 42", fontsize=15, color=PRIMARY)
    ax.text(52, BAL_T + 60, "balance = 700", fontsize=15, color=PRIMARY)
    ax.plot([20, 65], [200, 1900], color=ORANGE, lw=2.6, ls=(0, (6, 4)), zorder=2)
    ax.text(45, 250, L("대각선 경계는\n잘게 쪼갠 계단이 필요합니다",
                       "a diagonal needs\nmany small steps"), fontsize=14, color=ORANGE)
    ax.set_title(L("직각 분기를 쌓으면 직사각형이 됩니다 — 대각선은 질문 하나로 표현할 수 없습니다",
                   "Stacked axis-parallel splits make rectangles; a diagonal cannot be one question"),
                 fontsize=15, color=INK)
    save(fig, "axis-parallel-split", "two-splits")


if __name__ == "__main__":
    render()

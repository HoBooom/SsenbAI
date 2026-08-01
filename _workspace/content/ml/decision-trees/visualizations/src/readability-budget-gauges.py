"""6.6 V3 · readability-budget-gauges — readability as a checkable constraint, not a feeling.
depth / leaves / path length / words gauges: budget vs actual. Actual depth=1, leaves=2 come
from the real policy tree (cell ml-06-06-policy-tree).
"""
from _dtviz import diagram, save, box, label, L, INK, PRIMARY, PRIMARY_FILL, ORANGE, MUTED

# (name, actual, budget)
GAUGES = [(L("최대 깊이(depth)", "max depth"), 1, 3), (L("잎(leaf) 수", "leaves"), 2, 6),
          (L("경로 길이", "path length"), 1, 3), (L("규칙당 단어 수", "words / rule"), 6, 12)]


def render():
    fig, ax = diagram()
    label(ax, 8, 8.5, L("가독성 예산: 느낌이 아니라 산출물에서 계산합니다",
                        "Readability budget: computed from the artifact, not eyeballed"),
          fs=16, bold=True)
    for i, (name, actual, budget) in enumerate(GAUGES):
        y = 6.6 - i * 1.55
        label(ax, 2.2, y, name, fs=15, bold=True, ha="left")
        # budget bar
        bx, bw = 6.0, 7.5
        box(ax, bx, y - 0.35, bw, 0.7, face="white", edge=MUTED, lw=1.8)
        frac = actual / budget
        box(ax, bx, y - 0.35, bw * frac, 0.7, face=PRIMARY_FILL, edge=PRIMARY, lw=2.0)
        label(ax, bx + bw + 0.7, y, f"{actual} / {budget}", fs=15, bold=True, color=INK, ha="left")
    label(ax, 8, 0.7, L("점수가 비슷하면 예산 안에 들어오는 트리를 고릅니다.",
                        "When scores tie, prefer the tree that fits the budget."),
          fs=13, color=MUTED)
    save(fig, "readability-budget-gauges", "gauges")


if __name__ == "__main__":
    render()

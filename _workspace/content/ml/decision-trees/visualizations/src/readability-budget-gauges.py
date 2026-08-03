"""6.6 V3 · readability-budget-gauges — readability as a checkable constraint, not a feeling.
Three gauges == the three checks the policy cell actually prints (cell ml-06-06-policy-tree):
  depth=2 budget=3 pass=True / leaves=3 budget=6 pass=True / smallest_leaf=2 budget=2 pass=True
`smallest_leaf` is a LOWER bound (actual >= budget) while the other two are upper bounds, so the
rule is spelled out per row and the threshold line is drawn at a fixed 62.5% of every track —
a bar ending left of the line passes an upper bound, right of (or on) the line passes a lower one.
Keep these three rows in sync with the cell's BUDGET dict and printed output.
"""
from _dtviz import diagram, save, box, label, L, INK, PRIMARY, PRIMARY_FILL, MUTED

# (name, actual, budget, rule_text) — rule_text states the pass direction in words.
GAUGES = [
    (L("최대 깊이(depth)", "max depth"), 2, 3, L("3 이하여야 통과", "pass if <= 3")),
    (L("잎(leaf) 수", "leaves"), 3, 6, L("6 이하여야 통과", "pass if <= 6")),
    (L("잎 하나의 최소 건수", "smallest leaf"), 2, 2, L("2 이상이어야 통과", "pass if >= 2")),
]
MARK = 0.625  # 기준선은 모든 트랙에서 같은 자리 — 막대 끝이 선의 어느 쪽인지만 읽으면 된다


def render():
    fig, ax = diagram()
    label(ax, 8, 8.4, L("가독성 예산: 느낌이 아니라 산출물에서 계산합니다",
                        "Readability budget: computed from the artifact, not eyeballed"),
          fs=16, bold=True)
    label(ax, 8, 7.5, L("학습된 정책 트리의 실제 값과 예산을 나란히 놓았습니다.",
                        "The trained policy tree's actual values beside its budget."),
          fs=13, color=MUTED)

    bx, bw = 6.3, 6.2
    label(ax, bx + bw + 0.5, 6.5, L("실제 / 기준", "actual / budget"),
          fs=13, color=MUTED, ha="left")
    label(ax, bx + bw * MARK, 6.5, L("기준", "budget"), fs=13, color=MUTED)

    for i, (name, actual, budget, rule) in enumerate(GAUGES):
        y = 5.5 - i * 1.7
        label(ax, 1.0, y + 0.18, name, fs=15, bold=True, ha="left")
        label(ax, 1.0, y - 0.5, rule, fs=12, color=MUTED, ha="left")

        box(ax, bx, y - 0.35, bw, 0.7, face="white", edge=MUTED, lw=1.8)
        box(ax, bx, y - 0.35, bw * MARK * (actual / budget), 0.7,
            face=PRIMARY_FILL, edge=PRIMARY, lw=2.0)
        mx = bx + bw * MARK
        ax.plot([mx, mx], [y - 0.62, y + 0.62], color=INK, lw=2.4, zorder=5)

        label(ax, bx + bw + 0.5, y, f"{actual} / {budget}", fs=15, bold=True,
              color=INK, ha="left")
        label(ax, bx + bw + 2.0, y, L("통과", "pass"), fs=14, bold=True,
              color=PRIMARY, ha="left")

    label(ax, 8, 0.7, L("점수가 비슷하면 예산 안에 들어오는 트리를 고릅니다.",
                        "When scores tie, prefer the tree that fits the budget."),
          fs=13, color=MUTED)
    save(fig, "readability-budget-gauges", "gauges")


if __name__ == "__main__":
    render()

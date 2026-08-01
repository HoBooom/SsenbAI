"""6.3 V4 · performance-complexity-pareto — compare candidates by nodes and validation,
not by score alone. Real candidate points from cells ml-06-03-depth and ml-06-03-prune.
후보 라벨(depth=1, alpha=.03)은 인자 표기이므로 원문 유지 — 강조 판정도 이 라벨 기준.
"""
from _dtviz import plot, save, L, INK, PRIMARY, ORANGE, MUTED

# (nodes, test_score, label, review_hint)  — measured values
PTS = [
    (3, 0.764, "depth=1", L("저렴", "cheap")),
    (15, 0.833, "depth=3", L("보통", "medium")),
    (47, 0.833, "alpha=0", L("과중", "heavy")),
    (27, 0.819, "alpha=.01", L("보통", "medium")),
    (9, 0.875, "alpha=.03", L("저렴", "cheap")),
]


def render():
    fig, ax = plot()
    for nodes, score, lab, hint in PTS:
        best = lab == "alpha=.03"
        ax.scatter([nodes], [score], s=(230 if best else 150),
                   color=(ORANGE if best else PRIMARY), zorder=3)
        ax.annotate(f"{lab}\n({hint})", (nodes, score), (nodes + 1.2, score + 0.004),
                    fontsize=12, color=INK)
    ax.set_xlabel(L("노드 수  (오른쪽으로 갈수록 심의 비용 증가)",
                    "node count  (review cost grows to the right)"), fontsize=15, color=INK)
    ax.set_ylabel(L("검증/테스트 정확도", "validation / test accuracy"), fontsize=15, color=INK)
    ax.set_xlim(0, 54)
    ax.set_ylim(0.74, 0.90)
    ax.set_title(L("가장 높은 점수가 항상 운용 가능한 트리는 아닙니다 (주황 = 최소 노드·최고 점수)",
                   "Highest score is not always the operable tree (orange = fewest nodes, best score)"),
                 fontsize=14, color=INK)
    save(fig, "performance-complexity-pareto", "pareto")


if __name__ == "__main__":
    render()

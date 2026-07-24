"""6.3 V4 · performance-complexity-pareto — compare candidates by nodes and validation,
not by score alone. Real candidate points from cells ml-06-03-depth and ml-06-03-prune.
Single state. ASCII text only.
"""
from _dtviz import plot, save, INK, PRIMARY, ORANGE, MUTED

# (nodes, test_score, label, review_hint)  — measured values
PTS = [
    (3, 0.764, "depth=1", "cheap"),
    (15, 0.833, "depth=3", "medium"),
    (47, 0.833, "alpha=0", "heavy"),
    (27, 0.819, "alpha=.01", "medium"),
    (9, 0.875, "alpha=.03", "cheap"),
]


def render():
    fig, ax = plot()
    for nodes, score, lab, hint in PTS:
        best = lab == "alpha=.03"
        ax.scatter([nodes], [score], s=(230 if best else 150),
                   color=(ORANGE if best else PRIMARY), zorder=3)
        ax.annotate(f"{lab}\n({hint})", (nodes, score), (nodes + 1.2, score + 0.004),
                    fontsize=12, color=INK)
    ax.set_xlabel("node count  (review cost grows to the right)", fontsize=15, color=INK)
    ax.set_ylabel("validation / test accuracy", fontsize=15, color=INK)
    ax.set_xlim(0, 54)
    ax.set_ylim(0.74, 0.90)
    ax.set_title("Highest score is not always the operable tree (orange = fewest nodes, best score)",
                 fontsize=14, color=INK)
    save(fig, "performance-complexity-pareto", "pareto")


if __name__ == "__main__":
    render()

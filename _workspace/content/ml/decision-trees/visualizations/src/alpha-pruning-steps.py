"""6.3 V3 · alpha-pruning-steps — larger ccp_alpha removes weak branches in order.
Real stats from cell ml-06-03-prune: nodes 47->27->9, depth 7->5->3, test .833/.819/.875.
Canopy leaf-tick count = real leaf count ((nodes+1)/2 = 24, 14, 5). Three states.
화면 문자열은 L()로 한국어 기본 · VIZ_LANG=en이면 영어 원문.
"""
from _dtviz import diagram, save, box, label, L, INK, PRIMARY, PRIMARY_FILL, ORANGE, MUTED

STATES = [
    ("alpha-0", 0.00, 47, 7, 0.833),
    ("alpha-0.01", 0.01, 27, 5, 0.819),
    ("alpha-0.03", 0.03, 9, 3, 0.875),
]


def _state(sid, alpha, nodes, depth, test):
    leaves = (nodes + 1) // 2
    fig, ax = diagram()
    label(ax, 8, 8.5, f"ccp_alpha = {alpha:.2f}", fs=20, bold=True, color=PRIMARY)
    # triangle canopy
    apex = (8, 7.2)
    base_y = 2.8
    half = 5.6
    ax.plot([apex[0], 8 - half], [apex[1], base_y], color=PRIMARY, lw=2.6)
    ax.plot([apex[0], 8 + half], [apex[1], base_y], color=PRIMARY, lw=2.6)
    ax.plot([8 - half, 8 + half], [base_y, base_y], color=PRIMARY, lw=2.6)
    box(ax, apex[0] - 0.45, apex[1] - 0.1, 0.9, 0.5, face=PRIMARY_FILL, edge=PRIMARY, lw=2)
    # leaf ticks along base
    xs = [8 - half + 0.35 + i * ((2 * half - 0.7) / max(leaves - 1, 1)) for i in range(leaves)]
    for x in xs:
        ax.plot([x, x], [base_y, base_y - 0.5], color=INK, lw=2.2)
    label(ax, 8, 1.9, L("잎(leaf) %d개", "leaves = %d") % leaves, fs=15, color=INK)
    box(ax, 3.0, 0.3, 10, 1.1, face="white", edge=MUTED, lw=1.8)
    label(ax, 8,
          0.85,
          L("노드 %d개    깊이 %d    테스트 정확도 %.3f",
            "nodes = %d    depth = %d    test = %.3f") % (nodes, depth, test),
          fs=16, bold=True, color=INK)
    save(fig, "alpha-pruning-steps", sid)


def render():
    for sid, a, n, d, t in STATES:
        _state(sid, a, n, d, t)


if __name__ == "__main__":
    render()

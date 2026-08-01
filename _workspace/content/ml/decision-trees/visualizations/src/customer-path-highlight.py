"""6.1 V3 · customer-path-highlight — global tree vs one row's local path.
Fixed tree from cell ml-06-01-tree-text. Row 6 path = nodes 0 -> 2 -> 4 (leaf, pred 1).
분기 조건(balance <= 400 / prior <= 0)과 노드·잎 번호는 원문 유지 — 좁은 상자.
"""
from _dtviz import diagram, save, box, label, arrow, L, INK, PRIMARY, PRIMARY_FILL, MUTED, FAINT

POS = {0: (8, 7.4), 1: (4, 4.7), 2: (12, 4.7), 3: (9.5, 2.1), 4: (14.5, 2.1)}
NODES = {
    0: ("node 0", "balance <= 400", PRIMARY_FILL),
    1: ("leaf 1", L("클래스 0  n=3", "class 0  n=3"), "white"),
    2: ("node 2", "prior <= 0", PRIMARY_FILL),
    3: ("leaf 3", L("클래스 0  n=1", "class 0  n=1"), "white"),
    4: ("leaf 4", L("클래스 1  n=4", "class 1  n=4"), "white"),
}
EDGES = [(0, 1, "<= 400"), (0, 2, "> 400"), (2, 3, "prior <= 0"), (2, 4, "prior > 0")]
PATH = {0, 2, 4}
W, H = 3.0, 1.35


def _draw(ax, highlight):
    for a, b, txt in EDGES:
        on = highlight and (a in PATH and b in PATH)
        ax.plot([POS[a][0], POS[b][0]], [POS[a][1] - H / 2, POS[b][1] + H / 2],
                color=(PRIMARY if on else FAINT), lw=(4.5 if on else 2.0), zorder=1)
        # 강조된 경로선이 두꺼워 간선 라벨을 덮으므로 선의 법선 방향으로 살짝 띄운다(좌표만 조정)
        mx, my = (POS[a][0] + POS[b][0]) / 2, (POS[a][1] + POS[b][1]) / 2
        vx, vy = POS[b][0] - POS[a][0], POS[b][1] - POS[a][1]
        n = (vx ** 2 + vy ** 2) ** 0.5
        label(ax, mx - 0.42 * (-vy / n), my - 0.42 * (vx / n), txt,
              fs=12, color=(PRIMARY if on else MUTED))
    for nid, (t, s, face) in NODES.items():
        on = (not highlight) or (nid in PATH)
        x, y = POS[nid]
        box(ax, x - W / 2, y - H / 2, W, H, face=(face if on else "white"),
            edge=(PRIMARY if (highlight and nid in PATH) else INK),
            lw=(3.2 if (highlight and nid in PATH) else 2.0))
        ax.patches[-1].set_alpha(1.0 if on else 0.3)
        label(ax, x, y + 0.28, t, fs=13, bold=True, color=(INK if on else MUTED))
        label(ax, x, y - 0.3, s, fs=13, color=(INK if on else MUTED))


def render():
    fig, ax = diagram()
    label(ax, 8, 8.6, L("전역 트리: 모든 가지가 존재합니다",
                        "Global tree: every branch is present"), fs=17, bold=True)
    _draw(ax, highlight=False)
    save(fig, "customer-path-highlight", "global")

    fig, ax = diagram()
    label(ax, 8, 8.6, L("행 6의 경로: node 0 → 2 → 4 만 사용됩니다 (예측 = 1)",
                        "Row 6 path: only nodes 0 -> 2 -> 4 are used (pred = 1)"),
          fs=17, bold=True)
    _draw(ax, highlight=True)
    save(fig, "customer-path-highlight", "row6-path")


if __name__ == "__main__":
    render()

"""6.2 V5 · tie-split-fan — equal gain does not guarantee one tree.
Two candidate roots with the same gain fan into different children depending on evaluation
order. Same predictions, different path sentences. Educational tie example.
분기 조건(feature A <= t / feature B <= u)은 그림의 핵심이므로 원문 유지.
"""
from _dtviz import diagram, save, box, label, arrow, node, L, INK, PRIMARY, PRIMARY_FILL, MUTED


def _tree(ax, root_q, l_q, r_q, title):
    label(ax, 8, 8.5, title, fs=17, bold=True)
    node(ax, 8, 7.0, 4.6, 1.3, L("루트", "root"), root_q, face=PRIMARY_FILL, edge=PRIMARY)
    node(ax, 4.2, 4.2, 4.2, 1.3, L("왼쪽 자식", "child L"), l_q)
    node(ax, 11.8, 4.2, 4.2, 1.3, L("오른쪽 자식", "child R"), r_q)
    arrow(ax, 6.6, 6.5, 5.0, 4.85, color=PRIMARY)
    arrow(ax, 9.4, 6.5, 11.0, 4.85, color=PRIMARY)
    box(ax, 3.0, 1.4, 10, 1.4, face="white", edge=MUTED, lw=1.8)
    label(ax, 8, 2.1, L("예측은 같지만, 경로 문장이 다릅니다",
                        "same predictions, different path sentence"), fs=14, color=MUTED)


def render():
    fig, ax = diagram()
    _tree(ax, "feature A <= t", L("잎: 0", "leaf: 0"), "feature B <= u",
          L("A를 먼저 평가: 루트가 feature A 를 묻습니다",
            "Order A first: root asks feature A"))
    save(fig, "tie-split-fan", "order-a")

    fig, ax = diagram()
    _tree(ax, "feature B <= u", "feature A <= t", L("잎: 1", "leaf: 1"),
          L("B를 먼저 평가: 루트가 feature B 를 묻습니다 (이득 동일)",
            "Order B first: root asks feature B (same gain)"))
    save(fig, "tie-split-fan", "order-b")


if __name__ == "__main__":
    render()

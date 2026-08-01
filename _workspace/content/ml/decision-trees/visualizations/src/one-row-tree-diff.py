"""6.4 V4 · one-row-tree-diff — before/after trees side by side when one row's label changes.
Real from cell ml-06-04-instability: root x<=3.5 (before) vs x<=2.5 (after flipping index 3).
분기 조건(x <= 3.5 / x <= 2.5)은 원문 유지.
"""
from _dtviz import diagram, save, box, label, arrow, node, L, INK, PRIMARY, PRIMARY_FILL, ORANGE, MUTED


def _mini(ax, cx, thr, labels, title, hot):
    label(ax, cx, 8.2, title, fs=15, bold=True)
    for i in range(8):
        x = cx - 2.8 + i * 0.8
        on = hot and i == 3
        box(ax, x - 0.32, 6.2, 0.64, 0.7,
            face=(ORANGE if on else (PRIMARY_FILL if labels[i] else "white")),
            edge=(ORANGE if on else (PRIMARY if labels[i] else INK)), lw=1.8)
        label(ax, x, 6.55, str(labels[i]), fs=11, color=INK)
    node(ax, cx, 4.2, 4.2, 1.2, L("루트", "root"), f"x <= {thr}",
         face=PRIMARY_FILL, edge=(ORANGE if hot else PRIMARY))
    label(ax, cx, 2.7, L("임계값 = %s", "threshold = %s") % thr, fs=15, bold=True,
          color=(ORANGE if hot else INK))


def render():
    fig, ax = diagram()
    label(ax, 8, 8.7, L("행 하나가 뒤집히자 루트 질문이 다시 쓰였습니다",
                        "One flipped row re-writes the root question"), fs=17, bold=True)
    _mini(ax, 4.0, "3.5", [0, 0, 0, 0, 1, 1, 1, 1], L("이전", "before"), False)
    _mini(ax, 12.0, "2.5", [0, 0, 0, 1, 1, 1, 1, 1],
          L("이후 (index 3 → 1)", "after (index 3 -> 1)"), True)
    arrow(ax, 6.4, 4.2, 9.6, 4.2, color=ORANGE, lw=3.0)
    label(ax, 8, 4.7, "diff", fs=13, color=ORANGE, bold=True)
    label(ax, 8, 1.4, L("정확도는 비슷하지만, 정책 문장이 달라졌습니다.",
                        "Accuracy is similar, but the policy sentence changed."),
          fs=13, color=MUTED)
    save(fig, "one-row-tree-diff", "diff")


if __name__ == "__main__":
    render()

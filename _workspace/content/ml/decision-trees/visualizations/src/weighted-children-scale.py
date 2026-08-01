"""6.2 V3 · weighted-children-scale — child size is the weight in weighted impurity.
Fixture y=[0,0,0,1,1,1]. cutoff 2 (weighted gini 0.250) vs cutoff 3 (weighted gini 0.000).
수식 변수명(w_left·gini_left)과 gini 표기는 원문 유지.
"""
from _dtviz import diagram, save, box, label, L, INK, PRIMARY, PRIMARY_FILL, ORANGE, MUTED, FAINT

Y = [0, 0, 0, 1, 1, 1]


def _basket(ax, cx, top, items, name):
    n = len(items)
    box(ax, cx - 1.9, top - 1.1, 3.8, 1.1, face="white", edge=INK, lw=2.2)
    for i, v in enumerate(items):
        x = cx - 1.6 + i * 0.62
        box(ax, x, top - 0.85, 0.5, 0.6, face=(PRIMARY_FILL if v else "white"),
            edge=(PRIMARY if v else INK), lw=1.8)
        label(ax, x + 0.25, top - 0.55, str(v), fs=13, color=INK)
    label(ax, cx, top - 1.4, f"{name}: n={n}", fs=13, color=MUTED)


def _gini(items):
    n = len(items)
    p1 = sum(items) / n
    return 1 - (p1 ** 2 + (1 - p1) ** 2)


def _state(cut, weighted, sid):
    fig, ax = diagram()
    left, right = Y[:cut], Y[cut:]
    label(ax, 8, 8.5, L("cutoff %d 에서 분기: 부모 n=6", "Split at cutoff %d: parent n=6") % cut,
          fs=17, bold=True)
    _basket(ax, 4.2, 6.6, left, L("왼쪽", "left"))
    _basket(ax, 11.8, 6.6, right, L("오른쪽", "right"))
    gl, gr = _gini(left), _gini(right)
    wl, wr = len(left) / 6, len(right) / 6
    label(ax, 4.2, 4.4, L("gini=%.3f  가중치=%.2f", "gini=%.3f  weight=%.2f") % (gl, wl),
          fs=14, color=INK)
    label(ax, 11.8, 4.4, L("gini=%.3f  가중치=%.2f", "gini=%.3f  weight=%.2f") % (gr, wr),
          fs=14, color=INK)
    box(ax, 4.5, 2.1, 7, 1.5, face=PRIMARY_FILL, edge=PRIMARY, lw=2.4)
    label(ax, 8, 3.05, L("가중 불순도 = w_left*gini_left + w_right*gini_right",
                         "weighted = w_left*gini_left + w_right*gini_right"),
          fs=14, color=PRIMARY)
    label(ax, 8, 2.5, f"= {wl:.2f}*{gl:.3f} + {wr:.2f}*{gr:.3f} = {weighted:.3f}",
          fs=16, bold=True, color=INK)
    label(ax, 8, 1.3, L("작고 순수한 자식은 가중 합을 거의 움직이지 못합니다.",
                        "A small pure child barely moves the weighted sum."), fs=13, color=MUTED)
    save(fig, "weighted-children-scale", sid)


def render():
    _state(2, 0.250, "cutoff-2")
    _state(3, 0.000, "cutoff-3")


if __name__ == "__main__":
    render()

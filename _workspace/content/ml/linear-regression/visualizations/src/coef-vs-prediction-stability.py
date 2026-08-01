"""4.5 V5 coef-vs-prediction-stability. Two very different axes: coefficients swing to
about +-1070 between the exact and jittered binder models, while predictions on the same
20 rows differ by at most 9.611 MPa. Single state - warn the scales are not the same."""
from _lrviz import new_fig, blank, save1280, out_dir_for, box, txt, arrow, title, L, \
    INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT

OUT = out_dir_for("coef-vs-prediction-stability")


def render():
    fig, ax = new_fig(); blank(ax)
    title(ax, L("계수는 크게 튀고, 예측은 거의 움직이지 않습니다",
                "coefficients explode, predictions barely move"))
    ax.plot([64, 64], [8, 58], color=FAINT, linewidth=1.6, linestyle="--")
    # left : coefficient axis +-1070
    txt(ax, 31, 60, L("계수 축", "COEFFICIENT axis"), fs=17, color=ORANGE, weight="bold")
    cx = 31; base = 33
    ax.plot([cx, cx], [base - 22, base + 22], color=INK, linewidth=2.0)
    ax.plot([cx - 14, cx + 14], [base, base], color=FAINT, linewidth=1.2)
    for v, lab in [(1070, "+1070"), (-1070, "-1070")]:
        yy = base + 20 * v / 1200
        ax.scatter([cx], [yy], s=150, color=ORANGE, zorder=4)
        txt(ax, cx + 3, yy, lab, fs=15, color=ORANGE, ha="left", weight="bold")
    ax.scatter([cx], [base + 20 * 0.1 / 1200], s=90, color=PRIMARY, zorder=4)
    txt(ax, cx - 3, base, L("정확 조합 ~ 0.04 .. 0.10", "exact ~ 0.04 .. 0.10"), fs=12, color=PRIMARY, ha="right")
    txt(ax, cx, base - 25, L("축척 : ±1200", "scale : +-1200"), fs=13, color=MUTED)
    # right : prediction axis +-10
    txt(ax, 97, 60, L("예측 축", "PREDICTION axis"), fs=17, color=PRIMARY, weight="bold")
    px = 97
    ax.plot([px, px], [base - 22, base + 22], color=INK, linewidth=2.0)
    ax.plot([px - 14, px + 14], [base, base], color=FAINT, linewidth=1.2)
    yy = base + 20 * 9.611 / 12
    ax.scatter([px], [yy], s=150, color=PRIMARY, zorder=4)
    txt(ax, px + 3, yy, L("최대 차이 9.611 MPa", "max diff 9.611 MPa"), fs=15, color=PRIMARY, ha="left", weight="bold")
    ax.scatter([px], [base], s=90, color=PRIMARY, zorder=4)
    txt(ax, px, base - 25, L("축척 : ±12", "scale : +-12"), fs=13, color=MUTED)
    # warning: y=44 는 +1070 라벨(y≈50.8)과 같은 높이라 겹쳤다 — 비어 있는 중앙 아래로 내린다.
    box(ax, 38, 22, 52, 7, face=ORANGE_FILL, edge=ORANGE, lw=2.0, radius=0.5)
    txt(ax, 64, 25.5, L("축척이 다릅니다", "DIFFERENT SCALES"), fs=15, color=INK, weight="bold")
    txt(ax, 64, 22.6, L("계수 범위가 예측 범위의 약 100배", "coef range ~100x prediction range"), fs=11.5, color=INK)
    txt(ax, 64, 3.5, L("rank 3 of 4 (정확한 binder) ; 아주 작은 흔들림이 계수는 뒤섞어도 적합은 바꾸지 않습니다",
                       "rank 3 of 4 (exact binder) ; a tiny jitter reshuffles coefficients but not the fit"),
        fs=13, color=MUTED)
    save1280(fig, OUT, "stability")


render()

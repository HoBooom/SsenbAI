"""4.6 V4 unit-penalty-distortion. Same physical effect written as (x in m, coef 2) vs
(x in mm, coef 0.002) makes the same prediction but very different L1/L2 penalties. Single
state: the penalty gap comes from the unit choice, not from information importance."""
from _lrviz import new_fig, blank, save1280, out_dir_for, box, txt, title, L, \
    INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT, GREEN

OUT = out_dir_for("unit-penalty-distortion")
# card: (label, x value, unit, coef, contribution, L1, L2)
CARDS = [
    (L("x 를 미터(m)로 잴 때", "x in metres"), "1.5 m", 2.0, "3.0", "|2| = 2.000", "2^2 = 4.000000", PRIMARY, PRIMARY_FILL),
    (L("x 를 밀리미터(mm)로 잴 때", "x in millimetres"), "1500 mm", 0.002, "3.0", "|0.002| = 0.002", "0.002^2 = 0.000004", ORANGE, ORANGE_FILL),
]


def render():
    fig, ax = new_fig(); blank(ax)
    title(ax, L("예측은 같은데 벌점은 다릅니다 : 단위가 L1 / L2를 왜곡합니다",
                "same prediction, different penalty : units distort L1 / L2"))
    for i, (lab, xv, coef, contrib, l1, l2) in enumerate([(c[0], c[1], c[2], c[3], c[4], c[5]) for c in CARDS]):
        col, fill = CARDS[i][6], CARDS[i][7]
        y0 = 40 - i * 24
        box(ax, 10, y0, 108, 20, face=fill, edge=col, lw=2.4, radius=0.8)
        txt(ax, 30, y0 + 16, lab, fs=17, color=col, weight="bold")
        txt(ax, 30, y0 + 10.5, L("특성 값  %s", "feature value  %s") % xv, fs=14, color=INK)
        txt(ax, 30, y0 + 6, L("계수  %.3f", "coefficient  %.3f") % coef, fs=14, color=INK)
        txt(ax, 64, y0 + 13, L("예측 기여분", "prediction contribution"), fs=13, color=MUTED)
        txt(ax, 64, y0 + 8, "= %s MPa" % contrib, fs=18, color=GREEN, weight="bold")
        txt(ax, 95, y0 + 13, L("L1 벌점  %s", "L1 penalty  %s") % l1, fs=14, color=col, weight="bold")
        txt(ax, 95, y0 + 7, L("L2 벌점  %s", "L2 penalty  %s") % l2, fs=14, color=col, weight="bold")
    txt(ax, 64, 12, L("예측은 똑같습니다 (3.0 MPa) — 벌점만 1000배 / 1,000,000배 달라졌습니다",
                      "prediction is identical (3.0 MPa) - only the penalty changed by 1000x / 1,000,000x"),
        fs=15, color=INK, weight="bold")
    txt(ax, 64, 6, L("Pipeline 안에서 표준화해야 벌점이 단위가 아니라 정보량을 반영합니다",
                     "standardize inside the Pipeline so the penalty reflects information, not unit choice"),
        fs=13, color=MUTED)
    save1280(fig, OUT, "distortion")


render()

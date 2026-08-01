"""4.5 V2 raw-coef-translation. Unit-cancellation card for each raw coefficient:
feature unit x coef unit = MPa. raw coef [0.1178, -0.6456, 0.2276] for cement/water/age.
States cement / water / age change the 1-unit and 10-unit sentences."""
from _lrviz import new_fig, blank, save1280, out_dir_for, box, txt, arrow, title, L, \
    INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT

OUT = out_dir_for("raw-coef-translation")
FEAT = {
    "cement": (0.1178, "kg/m3"),
    "water": (-0.6456, "kg/m3"),
    "age": (0.2276, "day"),
}


def render(sid):
    coef, unit = FEAT[sid]
    pos = coef >= 0
    col = PRIMARY if pos else ORANGE
    fill = PRIMARY_FILL if pos else ORANGE_FILL
    fig, ax = new_fig(); blank(ax)
    title(ax, L("원단위 계수를 단위와 함께 읽습니다",
                "reading a raw coefficient with its units attached"))
    # unit-cancellation row
    box(ax, 8, 46, 26, 12, face="#ffffff", edge=INK, radius=0.6)
    txt(ax, 21, 52.5, "1 %s" % unit, fs=17, color=INK, weight="bold")
    txt(ax, 21, 48.5, L("특성 변화량", "feature change"), fs=12, color=MUTED)
    txt(ax, 39, 52, "x", fs=22, color=INK)
    box(ax, 44, 46, 30, 12, face=fill, edge=col, radius=0.6)
    txt(ax, 59, 52.5, "%+.4f MPa/%s" % (coef, unit), fs=16, color=col, weight="bold")
    txt(ax, 59, 48.5, L("%s 계수", "%s coefficient") % sid, fs=12, color=MUTED)
    txt(ax, 79, 52, "=", fs=22, color=INK)
    box(ax, 84, 46, 34, 12, face="#eef2f7", edge=INK, lw=2.4, radius=0.6)
    txt(ax, 101, 52.5, "%+.4f MPa" % coef, fs=17, color=col, weight="bold")
    txt(ax, 101, 48.5, L("예측 변화량", "predicted change"), fs=12, color=MUTED)
    # sentences
    box(ax, 16, 30, 96, 8, face="#ffffff", edge=col, lw=1.8, radius=0.5)
    txt(ax, 64, 34, L("+1 %s 만큼 %s 를 바꾸면  →  예측이 %+.4f MPa 변합니다",
                      "+1 %s of %s  ->  prediction changes by %+.4f MPa") % (unit, sid, coef),
        fs=16, color=INK)
    box(ax, 16, 19, 96, 8, face="#ffffff", edge=col, lw=1.8, radius=0.5)
    txt(ax, 64, 23, L("+10 %s 만큼 %s 를 바꾸면  →  예측이 %+.4f MPa 변합니다",
                      "+10 %s of %s  ->  prediction changes by %+.4f MPa") % (unit, sid, coef * 10),
        fs=16, color=INK)
    txt(ax, 64, 10, L("단위가 다릅니다 (kg/m3 vs day) — 원단위 계수의 크기는 그대로 비교할 수 없습니다",
                      "units differ (kg/m3 vs day) - raw coefficient magnitudes are NOT directly comparable"),
        fs=14, color=MUTED)
    txt(ax, 64, 5.5, L("특성 : %s", "feature : %s") % sid, fs=15, color=col, weight="bold")
    save1280(fig, OUT, sid)


for sid in FEAT:
    render(sid)

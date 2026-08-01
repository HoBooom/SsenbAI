"""4.5 V4 same-prediction-coef-swap. When binder = cement+slag+fly_ash, weight can move
between the parts and the sum column while the total prediction contribution stays fixed.
Three states show different coefficient allocations with the same total. Schematic /
illustrative of the multicollinearity mechanism (not a fitted number)."""
from _lrviz import new_fig, blank, save1280, out_dir_for, box, txt, title, L, \
    INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT, GREEN

OUT = out_dir_for("same-prediction-coef-swap")
TOTAL = 40.0
# each allocation of contributions (cement, slag, fly_ash, binder) sums to TOTAL
STATES = {
    "alloc-a": [15.0, 8.0, 5.0, 12.0],
    "alloc-b": [25.0, 13.0, 9.0, -7.0],
    "alloc-c": [5.0, 2.0, 1.0, 32.0],
}
NAMES = ["cement", "slag", "fly_ash", "binder"]


def render(sid):
    vals = STATES[sid]
    fig, ax = new_fig(); blank(ax)
    title(ax, L("상관된 특성 : 기여분은 서로 교환되고, 합계는 그대로입니다",
                "correlated features : contributions swap, the total holds"))
    # contribution bars
    base = 22
    xs = [22, 44, 66, 88]
    scale = 0.9
    for nm, v, x in zip(NAMES, vals, xs):
        col = PRIMARY if v >= 0 else ORANGE
        fill = PRIMARY_FILL if v >= 0 else ORANGE_FILL
        h = v * scale
        box(ax, x - 7, base if v >= 0 else base + h, 14, abs(h), face=fill, edge=col, lw=2.0)
        txt(ax, x, (base + h + 2) if v >= 0 else (base + h - 2), "%+.0f" % v,
            fs=16, color=col, weight="bold", va="bottom" if v >= 0 else "top")
        txt(ax, x, base - 3, nm, fs=13, color=INK)
    ax.plot([12, 98], [base, base], color=INK, linewidth=1.4)
    # total plate (balance) - stays level
    box(ax, 104, base - 2, 18, TOTAL * scale, face="#eef2f7", edge=INK, lw=2.6)
    txt(ax, 113, base + TOTAL * scale / 2, L("합계", "TOTAL"), fs=14, color=INK, weight="bold")
    txt(ax, 113, base - 5, "%.0f MPa" % TOTAL, fs=15, color=GREEN, weight="bold")
    txt(ax, 64, 58, L("네 기여분의 합 = %.1f MPa  (어떤 배분에서도 동일합니다)",
                      "sum of the four contributions = %.1f MPa  (identical in every allocation)") % TOTAL,
        fs=16, color=INK, weight="bold")
    txt(ax, 64, 8, L("개별 계수는 크게 움직였지만 예측은 거의 그대로입니다 — 공선성의 개념도입니다",
                     "individual coefficients moved a lot ; the prediction barely changed - schematic of collinearity"),
        fs=13, color=MUTED)
    txt(ax, 64, 4, L("배분 : %s", "allocation : %s") % sid.split("-")[1].upper(),
        fs=14, color=PRIMARY, weight="bold")
    save1280(fig, OUT, sid)


for sid in STATES:
    render(sid)

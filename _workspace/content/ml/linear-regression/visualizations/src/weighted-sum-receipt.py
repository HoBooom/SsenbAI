"""V4 (4.1) weighted-sum-receipt. One row's prediction as a receipt: input x coef = contribution,
plus intercept, summed. Cumulative reveal in 4 states. Values from body: x=[300,180,28],
coef=[0.10,-0.20,0.30], b=50 -> 30 - 36 + 8.4 + 50 = 52.4 MPa."""
from _lrviz import new_fig, blank, save1280, out_dir_for, box, txt, title, L, INK, PRIMARY, ORANGE, PRIMARY_FILL, ORANGE_FILL, MUTED, FAINT

OUT = out_dir_for("weighted-sum-receipt")
LINES = [
    ("cement", 300, 0.10, 30.0),
    ("water", 180, -0.20, -36.0),
    ("age", 28, 0.30, 8.4),
]
INTERCEPT = 50.0
# reveal counts: 1 line, 2 lines, 3 lines, then total
STATES = ["step-1", "step-2", "step-3", "total"]


def render(sid, k):
    fig, ax = new_fig(); blank(ax)
    title(ax, L("예측 한 건의 영수증 : 특성 x 계수를 더하고, 마지막에 + b",
                "one prediction receipt : sum of feature x coef, then + b"))
    xL, top, rh = 20, 52, 8.0
    txt(ax, 50, top + 10, L("특성 x 계수", "feature x coef"), fs=17, color=INK, weight="bold")
    txt(ax, 96, top + 10, L("기여분", "contribution"), fs=17, color=INK, weight="bold")
    running = 0.0
    for i, (nm, x, c, contrib) in enumerate(LINES):
        y = top - i * (rh + 1.2)
        revealed = i < k
        face = PRIMARY_FILL if contrib >= 0 else ORANGE_FILL
        edge = PRIMARY if contrib >= 0 else ORANGE
        box(ax, xL, y, 60, rh, face=face if revealed else "#f4f4f4", edge=edge if revealed else FAINT)
        box(ax, 84, y, 24, rh, face="#ffffff", edge=edge if revealed else FAINT)
        if revealed:
            txt(ax, xL + 30, y + rh / 2, f"{nm}: {x} x {c:+.2f}", fs=16, color=INK)
            txt(ax, 96, y + rh / 2, f"{contrib:+.1f}", fs=18, color=edge, weight="bold")
            running += contrib
        else:
            txt(ax, xL + 30, y + rh / 2, "----", fs=16, color=MUTED)
    # intercept row
    yb = top - 3 * (rh + 1.2)
    box(ax, xL, yb, 60, rh, face="#eef2f7", edge=INK)
    box(ax, 84, yb, 24, rh, face="#ffffff", edge=INK)
    txt(ax, xL + 30, yb + rh / 2, L("절편 b  (곱하지 않습니다)", "intercept b  (not multiplied)"), fs=15, color=INK)
    txt(ax, 96, yb + rh / 2, f"{INTERCEPT:+.1f}", fs=18, color=INK, weight="bold")
    # total
    yt = yb - rh - 3
    if sid == "total":
        box(ax, xL, yt, 88, rh + 1, face="#ffffff", edge=PRIMARY, lw=3.0)
        txt(ax, xL + 20, yt + (rh + 1) / 2, L("y-hat 합계", "y-hat total"), fs=18, color=INK, weight="bold")
        txt(ax, 96, yt + (rh + 1) / 2, "52.4 MPa", fs=22, color=PRIMARY, weight="bold")
        txt(ax, 64, 6, L("음의 기여분도 그대로 더합니다 ; b는 더하는 값이지 곱하는 값이 아닙니다",
                         "negative contribution counts too ; b is added, not multiplied"), fs=15, color=MUTED)
    else:
        txt(ax, xL + 44, yt + rh / 2, L("누적 합: %+.1f", "running sum: %+.1f") % (running + INTERCEPT),
            fs=17, color=PRIMARY, weight="bold")
    save1280(fig, OUT, sid)


for i, sid in enumerate(STATES):
    render(sid, i + 1 if sid != "total" else 3)

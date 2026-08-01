"""V1 (4.2) residual-bars-cancellation. Two residuals [+8,-8]: signed sum=0, abs sum=16,
squared sum=128. Each state emphasises one aggregate. 3 states."""
from _lrviz import new_fig, blank, save1280, out_dir_for, box, txt, title, L, INK, PRIMARY, ORANGE, PRIMARY_FILL, ORANGE_FILL, MUTED, GREEN

OUT = out_dir_for("residual-bars-cancellation")
STATES = {
    "signed-sum": (L("부호 있는 합 = (+8) + (-8) = 0", "signed sum = (+8) + (-8) = 0"), "0", ORANGE,
                   L("합이 두 오차를 모두 가립니다", "sum hides both errors")),
    "absolute-sum": (L("절댓값 합 = |+8| + |-8| = 16", "absolute sum = |+8| + |-8| = 16"), "16", PRIMARY,
                     L("오차 크기가 그대로 남습니다", "error size preserved")),
    "squared-sum": (L("제곱 합 = 8^2 + 8^2 = 128", "squared sum = 8^2 + 8^2 = 128"), "128", PRIMARY,
                    L("큰 오차에 더 큰 가중치가 실립니다", "large errors weighted more")),
}


def render(sid):
    line, val, col, note = STATES[sid]
    fig, ax = new_fig(); blank(ax)
    title(ax, L("잔차(residual) 합이 0이라고 완벽한 예측은 아닙니다",
                "residual sum = 0 does not mean perfect prediction"))
    # zero baseline at y=36
    base = 36
    ax.plot([18, 78], [base, base], color=INK, linewidth=1.8, zorder=2)
    txt(ax, 14, base, "0", fs=16, color=INK, ha="right")
    # +8 bar (over-prediction low) up, -8 bar down
    box(ax, 30, base, 12, 16, face=PRIMARY_FILL, edge=PRIMARY)
    txt(ax, 36, base + 8, "+8", fs=22, color=PRIMARY, weight="bold")
    txt(ax, 36, base + 18, L("과소예측", "under-predict"), fs=13, color=MUTED)
    box(ax, 54, base - 16, 12, 16, face=ORANGE_FILL, edge=ORANGE)
    txt(ax, 60, base - 8, "-8", fs=22, color=ORANGE, weight="bold")
    txt(ax, 60, base - 18, L("과대예측", "over-predict"), fs=13, color=MUTED)
    # aggregate panel
    box(ax, 88, 26, 34, 20, face="#ffffff", edge=col, lw=3.0)
    txt(ax, 105, 40, L("집계값", "aggregate"), fs=16, color=INK, weight="bold")
    txt(ax, 105, 33, val, fs=34, color=col, weight="bold")
    txt(ax, 64, 12, line, fs=19, color=INK, weight="bold")
    txt(ax, 64, 6, note, fs=15, color=MUTED)
    save1280(fig, OUT, sid)


for sid in STATES:
    render(sid)

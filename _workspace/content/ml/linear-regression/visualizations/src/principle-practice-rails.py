"""4.3 V5 principle-practice-rails. Left rail = observe one gradient step; right rail =
split -> Pipeline -> fit -> predict -> metric (RMSE 6.729, R2 0.929). Single state:
the two are different learning tools, not competing implementations."""
from _lrviz import new_fig, blank, save1280, out_dir_for, box, txt, arrow, title, L, \
    INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT

OUT = out_dir_for("principle-practice-rails")


def render():
    fig, ax = new_fig(); blank(ax)
    title(ax, L("원리 레일 vs 실무 레일 : 도구는 둘, 계약은 하나",
                "principle rail vs practice rail : two tools, one contract"))
    # divider
    ax.plot([64, 64], [8, 60], color=FAINT, linewidth=1.6, linestyle="--", zorder=1)
    # left rail (principle)
    txt(ax, 31, 62, L("원리 : 한 스텝을 눈으로 봅니다", "PRINCIPLE : observe one step"),
        fs=18, color=PRIMARY, weight="bold")
    left = [(L("x, y 표준화", "standardize x, y"), "w=b=0, lr=0.2"),
            ("loss = mean(err^2)", "loss = 1.0000"),
            ("w -= lr*2*mean(err*xs)", L("-경사 스텝", "-gradient step")),
            (L("w : 0.0000 → 0.1570", "w : 0.0000 -> 0.1570"),
             L("손실 → 0.9015", "loss -> 0.9015"))]
    for i, (a, b) in enumerate(left):
        yv = 52 - i * 11
        box(ax, 8, yv - 4, 46, 8.4, face=PRIMARY_FILL, edge=PRIMARY, radius=0.6)
        txt(ax, 31, yv + 1.6, a, fs=14, color=INK)
        txt(ax, 31, yv - 2.4, b, fs=12, color=PRIMARY, weight="bold")
        if i < 3:
            arrow(ax, 31, yv - 4.2, 31, yv - 7.0, color=PRIMARY, lw=2.0)
    # right rail (practice)
    txt(ax, 97, 62, L("실무 : sklearn Pipeline", "PRACTICE : sklearn Pipeline"),
        fs=18, color=ORANGE, weight="bold")
    right = ["train_test_split(random_state=42)",
             "make_pipeline(StandardScaler, LinearRegression)",
             L(".fit(X_train, y_train)  ← 학습 데이터에만", ".fit(X_train, y_train)  <- train only"),
             ".predict(X_test)",
             L("지표 : RMSE 6.729   R2 0.929", "metric : RMSE 6.729   R2 0.929")]
    for i, a in enumerate(right):
        yv = 52 - i * 9.2
        last = (i == 4)
        box(ax, 72, yv - 3.4, 50, 7.2, face="#ffffff" if not last else ORANGE_FILL,
            edge=ORANGE, lw=2.8 if last else 2.0, radius=0.6)
        txt(ax, 97, yv, a, fs=12.5, color=ORANGE if last else INK,
            weight="bold" if last else "normal")
        if i < 4:
            arrow(ax, 97, yv - 3.6, 97, yv - 5.9, color=ORANGE, lw=2.0)
    txt(ax, 64, 4.5, L("실무 코드는 전처리·분할·평가를 책임집니다 — 해법을 다시 구현하지 않습니다",
                       "operational code owns preprocessing, split and evaluation - it does not re-implement the solver"),
        fs=13, color=MUTED)
    save1280(fig, OUT, "rails")


render()

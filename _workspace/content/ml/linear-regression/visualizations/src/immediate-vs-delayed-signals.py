"""4.7 V6 immediate-vs-delayed-signals. Two-rail timeline: at request time only proxy
signals (schema errors, missing rate, range violations, prediction distribution); real MAE
8.364 and coverage arrive only after labels. Single state: before labels you cannot know
the true error."""
from _lrviz import new_fig, blank, save1280, out_dir_for, box, txt, arrow, title, L, \
    INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT, GREEN

OUT = out_dir_for("immediate-vs-delayed-signals")


def render():
    fig, ax = new_fig(); blank(ax)
    title(ax, L("즉시 얻는 대리 신호 vs 지연되는 진짜 오차",
                "immediate proxy signals vs delayed true error"))
    # top rail: immediate
    ax.plot([12, 116], [50, 50], color=PRIMARY, linewidth=3.0, zorder=1)
    txt(ax, 64, 60, L("요청 시점 : 대리 신호만 (지금 볼 수 있는 것)",
                      "REQUEST TIME : proxy signals only (available now)"), fs=17, color=PRIMARY, weight="bold")
    imm = [L("schema 오류율", "schema error rate"), L("결측률", "missing rate"),
           L("범위 위반율", "range violation rate"), L("예측 분포", "prediction distribution")]
    for i, s in enumerate(imm):
        x = 20 + i * 26
        box(ax, x - 11, 45, 22, 9, face=PRIMARY_FILL, edge=PRIMARY, radius=0.5)
        txt(ax, x, 49.5, s, fs=11.5, color=INK)
        if i < 3:
            arrow(ax, x + 11, 50, x + 15, 50, color=PRIMARY, lw=2.0)
    # divider / wait
    txt(ax, 64, 38, L("... 강도 시험 라벨이 도착할 때까지 기다립니다 ...",
                      "... wait for strength-test labels to arrive ..."), fs=14, color=MUTED, weight="bold")
    # bottom rail: delayed
    ax.plot([12, 116], [24, 24], color=ORANGE, linewidth=3.0, linestyle="--", zorder=1)
    txt(ax, 64, 32, L("라벨 도착 후 : 진짜 오차 (지연)", "AFTER LABELS : true error (delayed)"),
        fs=17, color=ORANGE, weight="bold")
    dl = [(L("배치 MAE", "batch MAE"), "8.364"),
          (L("커버리지", "coverage"), L("구간과 대조", "check vs interval")),
          (L("구간별 MAE", "slice MAE"), L("age / 배합 기준", "by age / mix"))]
    for i, (s, v) in enumerate(dl):
        x = 30 + i * 34
        box(ax, x - 13, 18, 26, 9.5, face=ORANGE_FILL, edge=ORANGE, radius=0.5)
        txt(ax, x, 24.2, s, fs=12.5, color=INK)
        txt(ax, x, 20.3, v, fs=13, color=ORANGE, weight="bold")
    txt(ax, 64, 9, L("라벨이 도착하기 전에는 진짜 오차를 알 수 없습니다 — 대리 신호뿐입니다",
                     "before labels arrive you cannot know the real error - only proxy signals"),
        fs=15, color=INK, weight="bold")
    txt(ax, 64, 4, L("MAE 8.364는 코드 경로 확인용 값이지 운영 기준치가 아닙니다",
                     "MAE 8.364 is a code-path check value, not an operational threshold"),
        fs=13, color=MUTED)
    save1280(fig, OUT, "timeline")


render()

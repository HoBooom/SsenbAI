"""6.6 V2 · multi-sign-review-matrix — 5 roles x 6 gates; each role sees a different failure.
Critical gates are vetoes, not averaged. 행·열 라벨은 좁으므로 짧은 한국어만.
"""
from _dtviz import diagram, save, box, label, L, INK, PRIMARY, PRIMARY_FILL, ORANGE, MUTED

ROLES = [L("사업", "business"), L("데이터", "data"), L("법무", "legal"),
         L("안전", "safety"), L("운영", "ops")]
GATES = [L("조치", "action"), L("계보", "lineage"), L("공정성", "fairness"),
         L("복구", "recovery"), L("지표", "metrics"), L("서명", "sign-off")]
# which gate each role primarily owns (marked) — index-based, language independent
OWN = {0: {0}, 1: {1}, 2: {2}, 3: {3}, 4: {4, 5}}


def render():
    fig, ax = diagram()
    label(ax, 8, 8.6, L("다섯 서명, 여섯 관문: 정확도 한 줄로 끝나는 승인은 없습니다",
                        "Five signatures, six gates: no single accuracy sign-off"),
          fs=16, bold=True)
    x0, dx = 4.6, 1.75
    y0, dy = 6.7, 1.15
    for g, gate in enumerate(GATES):
        label(ax, x0 + g * dx, y0 + 0.85, gate, fs=11, color=MUTED, ha="center")
    for r, role in enumerate(ROLES):
        y = y0 - r * dy
        label(ax, 2.5, y, role, fs=14, bold=True, ha="left")
        for g in range(len(GATES)):
            cx = x0 + g * dx
            own = g in OWN[r]
            box(ax, cx - 0.7, y - 0.45, 1.4, 0.9,
                face=(PRIMARY_FILL if own else "white"),
                edge=(PRIMARY if own else MUTED), lw=(2.2 if own else 1.4))
            if own:
                label(ax, cx, y, L("거부권", "veto"), fs=11, bold=True, color=PRIMARY)
    label(ax, 8, 0.6, L("치명적 거부권은 평균의 한 항이 아니라 독립적인 차단입니다.",
                        "A critical veto is an independent block, not a term in an average."),
          fs=13, color=MUTED)
    save(fig, "multi-sign-review-matrix", "matrix")


if __name__ == "__main__":
    render()

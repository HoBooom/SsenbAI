"""6.6 V5 · policy-ops-dashboard — link input, human, path, outcome metrics.
Real from cell ml-06-06-monitor: requests 6, override_rate 0.333, invalid_rate 0.167, age_mean 42.5.
수치·임계 표기(> 0.20)는 원문 유지.
"""
from _dtviz import diagram, save, box, label, L, INK, PRIMARY, PRIMARY_FILL, ORANGE, MUTED

# (name, value, threshold, over)
CARDS = [
    (L("요청 수", "requests"), "6", "-", False),
    (L("사람이 뒤집은 비율", "override rate"), "0.333", "> 0.20", True),
    (L("스키마 위반율", "invalid rate"), "0.167", "> 0.10", True),
    (L("입력 age 평균", "input age mean"), "42.5", "-", False),
]


def render():
    fig, ax = diagram()
    label(ax, 8, 8.5, L("결과 라벨이 도착하기 전에 볼 수 있는 지표들",
                        "Metrics visible before outcome labels arrive"), fs=17, bold=True)
    for i, (name, val, thr, over) in enumerate(CARDS):
        cx = 4.2 if i % 2 == 0 else 11.8
        cy = 6.0 if i < 2 else 2.9
        edge = ORANGE if over else PRIMARY
        box(ax, cx - 3.2, cy - 1.15, 6.4, 2.3, face=("white" if not over else PRIMARY_FILL),
            edge=edge, lw=2.4)
        label(ax, cx, cy + 0.55, name, fs=15, color=MUTED, bold=True)
        label(ax, cx, cy - 0.15, val, fs=26, bold=True, color=(ORANGE if over else INK))
        if thr != "-":
            label(ax, cx, cy - 0.8, L("경보 임계값  %s", "alert threshold  %s") % thr, fs=12,
                  color=(ORANGE if over else MUTED))
    label(ax, 8, 0.7, L("뒤집힘 0.333과 위반 0.167은 정확도와 따로 보고합니다.",
                        "Override 0.333 and invalid 0.167 are reported apart from accuracy."),
          fs=13, color=MUTED)
    save(fig, "policy-ops-dashboard", "dashboard")


if __name__ == "__main__":
    render()

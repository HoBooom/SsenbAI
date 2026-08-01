"""6.5 V3 · importance-causal-block — model dependence vs intervention effect.
State 'dependence' = allowed reading; state 'causal' = blocked claim. 열 이름 balance 는 원문 유지.
"""
from _dtviz import diagram, save, box, label, arrow, L, INK, PRIMARY, PRIMARY_FILL, ORANGE, MUTED


def _cards(ax):
    box(ax, 1.2, 3.7, 4.6, 1.7, face=PRIMARY_FILL, edge=PRIMARY, lw=2.4)
    label(ax, 3.5, 4.95, L("중요도(importance)", "importance"), fs=14, bold=True, color=PRIMARY)
    label(ax, 3.5, 4.25, L("balance 가 높다", "balance is high"), fs=16, bold=True)
    box(ax, 10.2, 3.7, 4.6, 1.7, face="white", edge=INK, lw=2.4)
    label(ax, 12.5, 4.95, L("주장", "claim"), fs=14, bold=True, color=MUTED)
    label(ax, 12.5, 4.25, L("balance 를 올리면 → 성공", "raise balance -> success"),
          fs=15, bold=True)


def render():
    fig, ax = diagram()
    label(ax, 8, 8.4, L("허용: 모델이 이 열에 의존했다",
                        "Allowed: the model depended on this column"), fs=17, bold=True)
    _cards(ax)
    arrow(ax, 5.9, 4.55, 10.0, 4.55, color=PRIMARY, lw=3.2)
    label(ax, 8, 5.2, L("의존(dependence)", "dependence"), fs=15, color=PRIMARY)
    label(ax, 8, 2.4, L("이는 관측된 패턴에 대한 예측의 의존을 서술할 뿐입니다.",
                        "This describes prediction reliance on observed patterns."),
          fs=14, color=INK)
    save(fig, "importance-causal-block", "dependence")

    fig, ax = diagram()
    label(ax, 8, 8.4, L("차단: 중요도는 인과의 빈칸을 채울 수 없습니다",
                        "Blocked: importance cannot fill the causal blank"), fs=17, bold=True)
    _cards(ax)
    arrow(ax, 5.9, 4.55, 10.0, 4.55, color=ORANGE, lw=3.0, dashed=True)
    ax.plot([8, 8], [3.95, 5.15], color=ORANGE, lw=5, zorder=6)
    ax.plot([7.4, 8.6], [4.55, 4.55], color=ORANGE, lw=5, zorder=6)
    label(ax, 8, 5.7, L("차단됨", "BLOCKED"), fs=15, color=ORANGE, bold=True)
    label(ax, 8, 2.4, L("개입 효과는 막대 그래프가 아니라 무작위 배정이나 식별된 설계가 필요합니다.",
                        "Intervention needs a randomized or identified design, not a bar chart."),
          fs=14, color=ORANGE)
    save(fig, "importance-causal-block", "causal")


if __name__ == "__main__":
    render()

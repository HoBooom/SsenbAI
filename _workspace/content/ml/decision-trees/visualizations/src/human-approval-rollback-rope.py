"""6.6 V4 · human-approval-rollback-rope — prediction does not go straight to action.
State chain predict -> review -> act -> appeal -> rollback with different owners.
상태 상자는 좁으므로 짧은 한국어만 사용.
"""
from _dtviz import diagram, save, box, label, arrow, L, INK, PRIMARY, PRIMARY_FILL, ORANGE, MUTED

STATES = [
    ("predict", L("예측", "predict"), L("모델", "model"), PRIMARY_FILL),
    ("review", L("검토", "review"), L("승인 권한자", "authorized person"), "white"),
    ("act", L("집행", "act"), L("운영 담당", "operator"), "white"),
    ("appeal", L("이의 제기", "appeal"), L("당사자 + 검토자", "subject + reviewer"), "white"),
    ("rollback", L("되돌리기", "rollback"), L("온콜 담당", "on-call"), ORANGE),
]


def render():
    fig, ax = diagram()
    label(ax, 8, 8.4, L("안전한 경로: 예측이 저절로 집행이 되지는 않습니다",
                        "Safe path: predict does not become act on its own"), fs=16, bold=True)
    n = len(STATES)
    for i, (key, name, owner, face) in enumerate(STATES):
        x = 1.7 + i * 2.9
        box(ax, x - 1.25, 4.4, 2.5, 1.5,
            face=face, edge=(ORANGE if key == "rollback" else (PRIMARY if i == 0 else INK)), lw=2.4)
        if face == ORANGE:
            ax.patches[-1].set_alpha(0.3)
        label(ax, x, 5.35, name, fs=14, bold=True, color=INK)
        label(ax, x, 4.75, owner, fs=11, color=MUTED)
        if i < n - 1:
            arrow(ax, x + 1.3, 5.15, x + 1.6, 5.15, color=INK)
    # rollback loop back
    arrow(ax, 13.4, 4.3, 4.6, 3.2, color=ORANGE, dashed=True, lw=2.4)
    label(ax, 8, 2.6, L("되돌리기는 이전에 승인된 버전으로 복귀합니다",
                        "rollback returns to a previous approved version"), fs=13, color=ORANGE)
    label(ax, 8, 1.5, L("어떤 한 사람도 모든 단계를 혼자 승인하지 않습니다.",
                        "No single actor approves every state."), fs=13, color=INK)
    save(fig, "human-approval-rollback-rope", "rope")


if __name__ == "__main__":
    render()

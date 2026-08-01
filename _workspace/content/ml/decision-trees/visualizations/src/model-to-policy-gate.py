"""6.6 V1 · model-to-policy-gate — simplification is a new artifact, not a copy.
Three versions (model / candidate policy / approved policy) diffed on the same rows.
분기 조건(age <= 36.5 / age < 40)은 그림의 핵심이므로 원문 유지.
"""
from _dtviz import diagram, save, box, label, arrow, L, INK, PRIMARY, PRIMARY_FILL, ORANGE, MUTED

VERS = [
    (L("모델 트리", "model tree"), "age <= 36.5", PRIMARY_FILL,
     L("학습된 임계값", "learned threshold")),
    (L("정책 후보", "candidate policy"), "age < 40", "white",
     L("업무용으로 반올림", "rounded for business")),
    (L("승인된 정책", "approved policy"), "age < 40 + 검토", "white",
     L("서명·적용범위 확정", "signed, scoped")),
]


def render():
    fig, ax = diagram()
    label(ax, 8, 8.5, L("임계값을 고쳐 쓰면 다시 검증해야 할 새 산출물이 생깁니다",
                        "Rewriting a threshold makes a new artifact to re-verify"),
          fs=16, bold=True)
    for i, (name, rule, face, note) in enumerate(VERS):
        x = 3.0 + i * 5.0
        box(ax, x - 2.2, 4.4, 4.4, 2.0, face=face, edge=(PRIMARY if i == 0 else INK), lw=2.4)
        label(ax, x, 5.85, name, fs=14, bold=True, color=(PRIMARY if i == 0 else INK))
        label(ax, x, 5.15, rule, fs=16, bold=True)
        label(ax, x, 4.65, note, fs=12, color=MUTED)
        if i < 2:
            arrow(ax, x + 2.3, 5.4, x + 2.7, 5.4, color=ORANGE)
    label(ax, 8, 3.0, L("고정 홀드아웃에서 diff: 경계에 걸친 일부 행의 예측이 뒤집힙니다",
                        "diff on fixed holdout: some boundary rows flip prediction"),
          fs=15, color=ORANGE, bold=True)
    label(ax, 8, 1.6, L("정책은 모델의 행동을 자동으로 물려받지 않습니다.",
                        "The policy does not inherit the model's behavior automatically."),
          fs=13, color=INK)
    save(fig, "model-to-policy-gate", "gate")


if __name__ == "__main__":
    render()

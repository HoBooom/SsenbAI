"""6.4 V3 · one-pipeline-train-serve — transforms and model version move together.
raw schema -> imputer -> encoder -> tree -> log; serving reuses the same fitted artifact.
단계 상자는 좁으므로 짧은 한국어만.
"""
from _dtviz import diagram, save, box, label, arrow, L, INK, PRIMARY, PRIMARY_FILL, ORANGE, MUTED

STAGES = [L("원본 스키마", "raw schema"), L("결측 대치", "imputer"),
          L("인코더", "encoder"), L("트리", "tree"), L("로그", "log")]


def render():
    fig, ax = diagram()
    label(ax, 8, 8.4, L("하나의 학습된 산출물: 학습에서 fit, 서빙에서는 transform만",
                        "One fitted artifact: fit on train, transform-only on serving"),
          fs=16, bold=True)
    n = len(STAGES)
    for i, s in enumerate(STAGES):
        x = 1.6 + i * 2.85
        box(ax, x - 1.15, 4.5, 2.3, 1.4, face=PRIMARY_FILL, edge=PRIMARY, lw=2.2)
        label(ax, x, 5.2, s, fs=14, bold=True, color=INK)
        if i < n - 1:
            arrow(ax, x + 1.2, 5.2, x + 1.6, 5.2, color=INK)
    # fit stats fitted on train
    label(ax, 8, 3.5, L("fit 대상: 중앙값, 범주 사전, 열 순서  (학습 폴드에서만)",
                        "fit: median, category dictionary, column order  (from train fold only)"),
          fs=13, color=MUTED)
    box(ax, 2.5, 1.5, 11, 1.2, face="white", edge=ORANGE, lw=2.2)
    label(ax, 8, 2.1, L("서빙에서는 대치기를 다시 fit 하지 않습니다 → 학습-서빙 괴리 없음",
                        "serving does NOT re-fit the imputer -> no training-serving skew"),
          fs=15, bold=True, color=ORANGE)
    save(fig, "one-pipeline-train-serve", "pipe")


if __name__ == "__main__":
    render()

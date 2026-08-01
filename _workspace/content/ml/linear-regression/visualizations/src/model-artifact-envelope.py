"""4.7 V5 model-artifact-envelope. The deployable unit is a bundle, not just the estimator:
schema.json, pipeline, model card, metrics, license evidence, version lock. Single state:
without a feature-order card, a shape-correct payload can still produce wrong predictions."""
from _lrviz import new_fig, blank, save1280, out_dir_for, box, txt, title, L, \
    INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT, GREEN

OUT = out_dir_for("model-artifact-envelope")
CARDS = [
    ("schema.json", L("특성 이름 8개 + 순서 + 단위 + 범위", "8 feature names + order + units + ranges"),
     L("예측이 틀립니다", "wrong order -> wrong prediction")),
    ("pipeline", "StandardScaler + Ridge(alpha=1.0)",
     L("전처리를 잃습니다", "raw estimator loses preprocessing")),
    (L("모델 카드", "model card"), L("목적·데이터·한계·담당", "purpose, data, limits, owner"),
     L("의도된 용도를 알 수 없습니다", "unknown intended use")),
    (L("지표", "metrics"), L("테스트 RMSE / MAE / 커버리지", "test RMSE / MAE / coverage"),
     L("품질 기준선이 없습니다", "no quality baseline")),
    (L("라이선스 근거", "license evidence"), L("CC BY 4.0 URL + 확인 날짜", "CC BY 4.0 URL + checked date"),
     L("재배포가 막힙니다", "redistribution blocked")),
    (L("버전 잠금", "version lock"), L("sklearn 1.6.1, 데이터 v1, git sha", "sklearn 1.6.1, data v1, git sha"),
     L("결과를 재현할 수 없습니다", "irreproducible results")),
]


def render():
    fig, ax = new_fig(); blank(ax)
    title(ax, L("모델 artifact 봉투 : 추정기 하나가 아니라 묶음입니다",
                "model artifact envelope : a bundle, not a bare estimator"))
    # envelope outline
    box(ax, 6, 8, 116, 52, face="#fbfdff", edge=INK, lw=2.6, radius=1.0)
    txt(ax, 64, 56, L("concrete-reg-v1  배포 번들", "concrete-reg-v1  deployment bundle"),
        fs=15, color=INK, weight="bold")
    xs = [10, 48, 86]; ys = [34, 12]
    for i, (name, detail, fail) in enumerate(CARDS):
        cx = xs[i % 3]; cy = ys[i // 3]
        hot = name == "schema.json"
        box(ax, cx, cy, 34, 18, face=PRIMARY_FILL if hot else "#ffffff",
            edge=PRIMARY if hot else INK, lw=2.6 if hot else 1.8, radius=0.6)
        txt(ax, cx + 17, cy + 14, name, fs=14, color=PRIMARY if hot else INK, weight="bold")
        txt(ax, cx + 17, cy + 9.5, detail, fs=10, color=INK)
        txt(ax, cx + 17, cy + 4, L("빠지면 → %s", "missing -> %s") % fail, fs=9.5, color=ORANGE)
    txt(ax, 64, 4, L("특성 순서 카드가 없으면 → shape은 맞아도 예측은 틀립니다",
                     "feature-order card missing -> shape is fine but predictions are wrong"),
        fs=14, color=INK, weight="bold")
    save1280(fig, OUT, "envelope")


render()

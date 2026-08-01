"""4.5 V1 coef-says-not-says. Same cement coefficient 0.12; what a sentence may claim
depends on the study design. States observational / experimental flip the allowed
sentences. Left = model view (hold columns fixed); right = reality (mix co-varies)."""
from _lrviz import new_fig, blank, save1280, out_dir_for, box, txt, title, L, \
    INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT, GREEN, RED

OUT = out_dir_for("coef-says-not-says")


def render(sid):
    fig, ax = new_fig(); blank(ax)
    title(ax, L("계수가 무엇을 말하는지는 연구 설계에 달려 있습니다",
                "what a coefficient says depends on the study design"))
    # shared coefficient card
    # 한 줄 문안이 상자보다 넓어 좌우로 넓힌다(한글·영어 모두 32단위로는 넘쳤다).
    box(ax, 36, 58, 56, 8, face="#eef2f7", edge=INK, lw=2.4, radius=0.6)
    txt(ax, 64, 62, L("cement 계수 = 0.12  (두 경우 모두 같은 숫자)",
                      "cement coef = 0.12  (same number in both cases)"), fs=15, color=INK, weight="bold")
    # two views
    box(ax, 8, 40, 50, 13, face=PRIMARY_FILL, edge=PRIMARY, radius=0.8)
    txt(ax, 33, 49.5, L("모델의 시야", "MODEL VIEW"), fs=15, color=PRIMARY, weight="bold")
    txt(ax, 33, 45, L("다른 열은 고정한 채로", "other columns held fixed"), fs=13, color=INK)
    txt(ax, 33, 42, L("적합된 식 안에서", "inside the fitted equation"), fs=13, color=INK)
    box(ax, 70, 40, 50, 13, face=ORANGE_FILL, edge=ORANGE, radius=0.8)
    txt(ax, 95, 49.5, L("현실", "REALITY"), fs=15, color=ORANGE, weight="bold")
    txt(ax, 95, 45, L("배합과 공정이 함께 움직입니다", "mix and process co-vary"), fs=13, color=INK)
    txt(ax, 95, 42, L("열이 고정되는 일은 드뭅니다", "columns rarely stay fixed"), fs=13, color=INK)
    # assumption toggle
    obs = sid == "observational"
    label = L("가정 : 관측(observational) 연관", "assumption : OBSERVATIONAL association") if obs \
        else L("가정 : 통제된(controlled) 실험", "assumption : CONTROLLED experiment")
    box(ax, 30, 31, 68, 6.5, face="#ffffff", edge=INK, lw=2.2, radius=0.5)
    txt(ax, 64, 34.2, label, fs=16, color=INK, weight="bold")
    # sentence verdicts
    rows = [
        (L("cement가 높을수록 예측 강도도 높게 연관됩니다",
           "higher cement is associated with higher predicted strength"), True, True),
        (L("water와 age를 고정하면 예측이 0.12 MPa / (kg/m3) 만큼 오릅니다",
           "holding water and age fixed, prediction rises 0.12 MPa / (kg/m3)"), True, True),
        (L("cement를 올리면 강도가 오르게 됩니다 (인과 주장)",
           "raising cement WILL cause strength to rise"), False, True),
    ]
    for i, (s, ok_obs, ok_exp) in enumerate(rows):
        yv = 24 - i * 6.5
        ok = ok_obs if obs else ok_exp
        mark = L("가능", "OK  ") if ok else L("불가", "NO  ")
        col = GREEN if ok else RED
        box(ax, 12, yv - 2.6, 104, 5.4, face="#ffffff", edge=col, lw=1.8, radius=0.4)
        txt(ax, 17, yv, mark, fs=15, color=col, weight="bold")
        txt(ax, 22, yv, s, fs=13.5, color=INK, ha="left")
    txt(ax, 64, 3, L("계수 숫자는 똑같습니다 — 인과 주장을 허락하는 것은 연구 설계뿐입니다",
                     "the coefficient number is identical - only a study design can license a causal claim"),
        fs=13, color=MUTED)
    save1280(fig, OUT, sid)


for sid in ("observational", "experimental"):
    render(sid)

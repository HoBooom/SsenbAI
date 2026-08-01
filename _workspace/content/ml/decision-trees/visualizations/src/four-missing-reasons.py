"""6.4 V1 · four-missing-reasons — one NaN can hide four different causes.
Cards: not collected / sensor failure / not applicable / withheld, each with a handling note.
NaN 은 값 리터럴이므로 원문 유지.
"""
from _dtviz import diagram, save, box, label, L, INK, PRIMARY, PRIMARY_FILL, ORANGE, MUTED

CARDS = [
    (L("미수집", "not collected"), L("애초에 묻지 않음", "no question asked"),
     L("대치 + 결측 표시 열", "impute + indicator")),
    (L("센서 고장", "sensor failure"), L("수집 경로가 끊김", "collection broke"),
     L("채널별 발생률 감시", "watch channel rate")),
    (L("해당 없음", "not applicable"), L("항목이 적용되지 않음", "item does not apply"),
     L("별도 범주로 분리", "separate category")),
    (L("응답 거부", "withheld"), L("사용자가 알리지 않음", "user did not share"),
     L("고장과 동일시하지 않기", "do not equate to failure")),
]


def render():
    fig, ax = diagram()
    label(ax, 8, 8.5, L("같은 NaN, 서로 다른 네 가지 발생 원인",
                        "Same NaN, four different generating causes"), fs=17, bold=True)
    for i, (title, mean, act) in enumerate(CARDS):
        cx = 4.2 if i % 2 == 0 else 11.8
        cy = 6.0 if i < 2 else 2.9
        box(ax, cx - 3.3, cy - 1.1, 6.6, 2.2, face=PRIMARY_FILL, edge=PRIMARY, lw=2.2)
        label(ax, cx, cy + 0.6, f"NaN  →  {title}", fs=16, bold=True, color=INK)
        label(ax, cx, cy - 0.05, mean, fs=14, color=MUTED)
        label(ax, cx, cy - 0.65, L("처리: %s", "handling: %s") % act, fs=13, color=ORANGE)
    save(fig, "four-missing-reasons", "reasons")


if __name__ == "__main__":
    render()

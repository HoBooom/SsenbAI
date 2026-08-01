"""4.7 V3 e2e-approval-rail. Ten-stage approval rail from purpose to serve+monitor, each
stage carrying artifact / evidence / owner / fail-action. Single state: a license HOLD or a
schema FAIL cannot be covered by a good RMSE."""
from _lrviz import new_fig, blank, save1280, out_dir_for, box, txt, arrow, title, L, \
    INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT, GREEN, RED

OUT = out_dir_for("e2e-approval-rail")
# stage, status, fail-action
STAGES = [
    (L("목적", "purpose"), "pass", L("범위 반려", "reject scope")),
    (L("계약", "contract"), "pass", L("입력 반려", "reject payload")),
    (L("라이선스", "license"), "pass", L("데이터 보류", "hold data")),
    (L("분할", "split"), "pass", L("재분할", "re-split")),
    (L("전처리", "prep"), "pass", L("누수 차단", "block leak")),
    (L("학습", "fit"), "pass", L("재조정", "retune")),
    (L("보정", "calib"), "pass", L("구간 수정", "revise band")),
    (L("테스트", "test"), "pass", L("과대주장 금지", "no overclaim")),
    ("artifact", "pass", L("번들 반려", "reject bundle")),
    (L("모니터링", "monitor"), "pending", L("드리프트 점검", "probe drift")),
]
SC = {"pass": GREEN, "hold": RED, "pending": ORANGE}
SL = {"pass": L("통과", "PASS"), "hold": L("보류", "HOLD"), "pending": L("대기", "PENDING")}


def render():
    fig, ax = new_fig(); blank(ax)
    title(ax, L("회귀 E2E 승인 레일 : 단계마다 증거를 남깁니다",
                "regression E2E approval rail : evidence at every stage"))
    ax.plot([8, 120], [46, 46], color=FAINT, linewidth=3.0, zorder=1)
    n = len(STAGES); w = 10.4; x0 = 8.5
    for i, (name, status, fail) in enumerate(STAGES):
        x = x0 + i * 11.2
        c = SC[status]
        box(ax, x, 40, w, 12, face="#ffffff", edge=c, lw=2.4, radius=0.5)
        txt(ax, x + w / 2, 49.6, str(i + 1), fs=12, color=c, weight="bold")
        txt(ax, x + w / 2, 45.8, name, fs=9, color=INK)
        txt(ax, x + w / 2, 42, SL[status], fs=8.5, color=c, weight="bold")
        # fail action below
        txt(ax, x + w / 2, 35, L("실패 시:", "fail:"), fs=8, color=MUTED)
        txt(ax, x + w / 2, 32, fail, fs=8, color=INK)
        if i < n - 1:
            ax.plot([x + w, x + 11.2], [46, 46], color=c, linewidth=2.0, zorder=2)
    # callout
    # 한글 문안이 영어보다 넓어 상자를 좌우 6단위씩 넓힌다(내용 변경 아님).
    box(ax, 24, 16, 80, 8, face=ORANGE_FILL, edge=ORANGE, lw=2.2, radius=0.5)
    txt(ax, 64, 20, L("라이선스 보류나 schema 실패는 좋은 RMSE로 덮을 수 없습니다",
                      "a license HOLD or schema FAIL cannot be covered by a good RMSE"), fs=15,
        color=INK, weight="bold")
    txt(ax, 64, 8, L("3단계(라이선스)는 전제 조건입니다 ; 10단계는 라벨이 도착할 때까지 대기 상태입니다",
                     "stage 3 (license) is a precondition ; stage 10 stays pending until labels arrive"),
        fs=13, color=MUTED)
    save1280(fig, OUT, "rail")


render()

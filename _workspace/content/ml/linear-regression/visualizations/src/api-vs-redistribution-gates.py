"""4.7 V1 api-vs-redistribution-gates. Two datasets pass through two independent gates:
API technical review and data-license review. California passes the API gate but is HELD
at the license gate; Concrete passes both and may be bundled. Single state: a software BSD
notice does not substitute for a data CC license."""
from _lrviz import new_fig, blank, save1280, out_dir_for, box, txt, arrow, title, L, \
    INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT, GREEN, RED

OUT = out_dir_for("api-vs-redistribution-gates")
# name, gate1(api) pass, gate2(license) pass, verdict
DS = [
    ("California Housing", True, False, L("동봉 보류", "BUNDLE HOLD"),
     L("명시된 데이터 라이선스 없음 (2026-07-23 확인)", "no explicit data license (checked 2026-07-23)")),
    ("UCI Concrete", True, True, L("동봉 가능", "BUNDLE ALLOWED"),
     L("공식 페이지에 CC BY 4.0 명시", "CC BY 4.0 stated on official page")),
]


def render():
    fig, ax = new_fig(); blank(ax)
    title(ax, L("API 사용과 데이터 재배포는 별개의 두 게이트입니다",
                "API access and data redistribution are two separate gates"))
    # gate column headers
    txt(ax, 46, 60, L("게이트 1 : API 검토", "GATE 1 : API review"), fs=14, color=INK, weight="bold")
    txt(ax, 71, 60, L("게이트 2 : 라이선스 검토", "GATE 2 : license review"), fs=14, color=INK, weight="bold")
    for i, (nm, g1, g2, verdict, why) in enumerate(DS):
        y = 44 - i * 22
        box(ax, 6, y, 24, 12, face="#eef2f7", edge=INK, lw=2.2, radius=0.6)
        txt(ax, 18, y + 8, nm, fs=14, color=INK, weight="bold")
        txt(ax, 18, y + 3.5, L("로더 있음", "loader exists"), fs=11, color=MUTED)
        # gate 1
        arrow(ax, 30, y + 6, 37, y + 6, color=INK, lw=2.0)
        c1 = GREEN if g1 else RED
        box(ax, 37, y + 2, 18, 8, face="#e3f4ea" if g1 else "#fde8e0", edge=c1, lw=2.2, radius=0.5)
        txt(ax, 46, y + 6, L("통과", "PASS") if g1 else L("실패", "FAIL"), fs=15, color=c1, weight="bold")
        # gate 2
        arrow(ax, 55, y + 6, 62, y + 6, color=INK, lw=2.0)
        c2 = GREEN if g2 else RED
        box(ax, 62, y + 2, 18, 8, face="#e3f4ea" if g2 else "#fde8e0", edge=c2, lw=2.2, radius=0.5)
        txt(ax, 71, y + 6, L("통과", "PASS") if g2 else L("보류", "HOLD"), fs=15, color=c2, weight="bold")
        # verdict
        arrow(ax, 80, y + 6, 87, y + 6, color=INK, lw=2.0)
        vc = GREEN if g2 else RED
        box(ax, 87, y + 1.5, 33, 9, face="#e3f4ea" if g2 else "#fde8e0", edge=vc, lw=2.6, radius=0.5)
        txt(ax, 103.5, y + 6, verdict, fs=15, color=vc, weight="bold")
        txt(ax, 63, y - 1.5, why, fs=11.5, color=MUTED, ha="left")
    txt(ax, 64, 5, L("소프트웨어 BSD 고지는 데이터 라이선스가 아닙니다 — 재배포는 별도 승인이 필요합니다",
                     "a software BSD notice is not a data license - redistribution needs its own approval"),
        fs=14, color=INK, weight="bold")
    save1280(fig, OUT, "gates")


render()

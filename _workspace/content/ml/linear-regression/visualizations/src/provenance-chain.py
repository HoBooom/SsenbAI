"""4.7 V2 provenance-chain. UCI page -> DOI -> XLS -> 24 row ids -> code bundle, each stage
carrying a checksum placeholder and a reviewer. Single state: a model artifact alone cannot
reproduce which data made it. DOI 10.24432/C5PK67, CC BY 4.0."""
from _lrviz import new_fig, blank, save1280, out_dir_for, box, txt, arrow, title, L, MONO, \
    INK, PRIMARY, PRIMARY_FILL, MUTED, FAINT, GREEN

OUT = out_dir_for("provenance-chain")
CHAIN = [
    (L("UCI 페이지", "UCI page"), L("공식 데이터셋 페이지", "official dataset page"),
     "sha256: 9f3a..", L("데이터 소유자", "data owner")),
    ("DOI", "10.24432/C5PK67", L("해석 결과 → XLS", "resolves -> XLS"), L("사서", "librarian")),
    (L("XLS 파일", "XLS file"), L("1030행, 입력 8개", "1030 rows, 8 inputs"),
     "sha256: 4b71..", L("데이터 엔지니어", "data eng")),
    (L("행 id 24개", "24 row ids"), "linspace(0,1029,24)", L("인덱스 목록", "index list"), L("저자", "author")),
    (L("코드 번들", "code bundle"), "concrete-reg-v1", "sha256: e0c2..", L("검수자", "reviewer")),
]


def render():
    fig, ax = new_fig(); blank(ax)
    title(ax, L("provenance 사슬 : 출처·라이선스·추출 과정을 추적합니다",
                "provenance chain : trace source, license, extraction"))
    n = len(CHAIN); w = 21; gap = 2.5
    x0 = 6
    for i, (name, detail, chk, owner) in enumerate(CHAIN):
        x = x0 + i * (w + gap)
        box(ax, x, 34, w, 20, face=PRIMARY_FILL, edge=PRIMARY, lw=2.2, radius=0.7)
        txt(ax, x + w / 2, 50, name, fs=15, color=PRIMARY, weight="bold")
        txt(ax, x + w / 2, 45.5, detail, fs=11, color=INK)
        txt(ax, x + w / 2, 41, chk, fs=10.5, color=MUTED, family=MONO)
        txt(ax, x + w / 2, 37, L("담당: %s", "owner: %s") % owner, fs=10.5, color=INK)
        if i < n - 1:
            arrow(ax, x + w, 44, x + w + gap, 44, color=INK, lw=2.4)
    box(ax, 10, 16, 108, 8, face="#eef2f7", edge=INK, lw=2.0, radius=0.5)
    txt(ax, 64, 20, L("라이선스 : CC BY 4.0     DOI : 10.24432/C5PK67     추출 : linspace(0, 1029, 24)",
                      "license : CC BY 4.0     DOI : 10.24432/C5PK67     extraction : linspace(0, 1029, 24)"),
        fs=15, color=INK, weight="bold")
    txt(ax, 64, 9, L("모델 artifact만으로는 어떤 데이터로 만들었는지 재현할 수 없습니다 — 사슬 전체를 남기십시오",
                     "a model artifact alone cannot reproduce which data made it - keep the whole chain"),
        fs=14, color=MUTED)
    save1280(fig, OUT, "chain")


render()

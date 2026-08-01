# -*- coding: utf-8 -*-
"""5절 `same-data-different-outputs` 2차 개선 — 앵커 계약 게이트.

저작 **전에** 만들었다(content-refinement §4). 목록의 출처는 둘뿐이다.
  ① `concept.json` 6·7절 본문의 역참조 전수 — 무엇을 어떤 문면으로 부르는지 확인해 주석에 적었다.
  ② `_workspace/content/ml/problem-design/notes.md` 의 5절 검수 이력(§J·§K·§L)에서 지적별 수정분.

주 흐름 = flow 의 text/visual/formula/code 블록 (collapse **안**은 제외).
COLLAPSIBLE 만 접기 안에 있어도 통과한다.

사용:
  python3 gate05.py <섹션 json>            # 통과하면 exit 0
  python3 gate05.py <섹션 json> --mutate   # 회귀: 블록 삭제 + 문장 삭제 돌연변이
"""
import json
import re
import sys

# ─────────────────────────────────────────────────────────────────────────────
# A. 하류 절이 문면으로 부르는 것 — 지우거나 접으면 6·7절 논증이 무너진다
#    (각 항목에 어느 절이 어떤 문면으로 부르는지 적는다 — 다음 라운드가 유지하려면 필요하다)
# ─────────────────────────────────────────────────────────────────────────────
CITED_BY_DOWNSTREAM = [
    # 6절 블록 1 이 blockquote 로 **전문 인용**한다. 축약하면 그 인용이 허위가 된다.
    "②가 멀쩡하니 채점 **횟수**는 여전히 네 번입니다. 그런데 ①이 없어 **견줄 대상**이 없습니다. "
    "그래서 ③은 0번이 아니라 **아예 성립하지 않습니다** — 셀 판은 차려졌는데 셀 것이 없는 상태입니다.",
    # 6절 블록 3 이 blockquote 로 전문 인용 → 그 절 전체(세 계약의 ②④ 표)의 출발점
    "**①이 비어도 ②와 ④는 ①에 기대지 않으므로 계약마다 따로 확인해야 합니다.** 이상 점수 계약에서는 "
    "둘 다 멀쩡했지만, 그것이 정답 열 없는 모든 계약에 대해 참이라는 뜻은 아닙니다.",
    # 6절 블록 41(진짜 轉의 착지점)이 blockquote 로 전문 인용
    "**멀쩡한 두 칸이 하필 밖에서 보이는 칸이고, 빈 두 칸이 하필 안에서만 보이는 칸입니다.**",
    # 6절 블록 4 가 큰따옴표로 직접 인용
    "밖에서 보면 앞의 셋과 똑같이 생겼습니다",
    # 6절 블록 2 · 7절 블록 48 표가 네 칸을 이름으로 그대로 부른다
    "① 타깃 열",
    "② 학습 행의 열쇠",
    "③ 채점 단위",
    "④ 서빙 응답의 모양",
    # 6절 블록 7 "앞 절의 표현으로는 **무엇과 견줄 값인가**였습니다"
    "무엇과 견줄 값인가",
    # 6절 블록 33 "…응답에서 뺀 것은 받아 가는 쪽에서 다시 만들 수 없습니다" (5절 자산 해설 안)
    "응답에서 뺀 것은 받아 가는 쪽에서 다시 만들 수 없습니다",
    # 6절 블록 33 "앞 절이 임곗값을 얹을 때 짚은 것과 같은 모양입니다"(6절 원문 확인)
    # [3차 R1] 앵커가 `경계` 한 글자였다 — `묶음 경계를 지우면 안 됩니다`(② 의 전혀 다른
    #          경계)가 대신 통과시켜 주고 있었다. → `경계를 얹` 으로 좁혔다.
    # [3차 R2 재정정] `경계를 얹` 도 절 안에 **3회**다(blk14 `거기에 경계를 얹어` · blk28 의
    #          오해 **인용문** · blk28 의 **주장**). 인용문이 주장 대신 서 줄 수 있었다.
    #          6절이 실제로 기대는 것은 "얹으면 되돌릴 수 없다"이므로 그 자리(셀 2)로 고정하고,
    #          blk28 의 주장은 따로 세운다.
    "경계 40을 얹습니다",
    # 6절 블록 4 "앞 절이 `review_rank`를 나란히 실을 수 있었습니다" / 블록 3 표의 두 필드
    "anomaly_score",
    "review_rank",
    # 6절 블록 3 표 "이상 점수 | `고객 × 월요일`"
    "고객 × 월요일",
    # 7절 블록 27 "5절이 그 이유를 이미 정리해 두었습니다. …월요일 100번이면 점수가 100개 쌓입니다"
    "월요일이 100번",
    "점수가 100개 쌓입니다",
    # 6절 블록 12 "앞 절이 `이상 점수`라고 부른 계약" — 6절이 셋 중 하나를 이 이름으로 되짚는다
    "이상 점수",
    # 7절 블록 37 "출력의 모양과 그에 딸린 연쇄를 확정합니다. (4·5절)"
    "연쇄",
]

# ─────────────────────────────────────────────────────────────────────────────
# B. 1차 검수 지적의 수정분 — 분량 때문에 빼면 그 지적이 되살아난다 (notes.md §J·§K·§L)
# ─────────────────────────────────────────────────────────────────────────────
REVIEW_FIXES = [
    # K-1 중대1: 팀 안/밖 이분법을 판본 하나로 정밀화. 세 갈래가 다 남아야 한다
    "②와 ③은 우리 학습 코드 안에서 끝납니다",
    "응답은 받아 가는 쪽이 있어야 성립하는 물건이라",
    "몇 칸짜리 일이고, 그 가운데 몇 칸이 우리 손 밖에 있는지",  # 훅 ↔ 結 약속 일치
    # K-1 + L-2: ① 두 갈래 (순위 계약이 반증이었다)
    "원장에 이미 있는 것을 다시 세는 일이면 우리 코드 안에서 끝나고, 원장에 없는 열을 요구하면 우리 손을 벗어납니다",
    # K-2/L-2 중대2·중대1: 선형 사슬 → 갈래. ①②④ 무순서 + ③만 파생
    "**이 셋 사이에는 순서가 없습니다.**",
    "번호는 점검표의 자리 번호일 뿐입니다",
    "③은 ①과 ② 둘 다에서 나옵니다",
    "**①·②·④는 출력이 각각 따로 정합니다.**",  # L-2: ④의 부모는 정답 열이 아니다
    "정답 열이 아니라 **모델이 내는 값**",
    # L-2: 재설계가 轉을 예측→확인 구조로 바꾼 것
    "①이 통째로 비면 ③은 무너지고, ②와 ④는 멀쩡할 것입니다",
    "起에서 예상한 모양 그대로입니다",
    # K-2: 계약 작성 순서와 혼동 금지 (3절 4축과의 충돌 방지)
    "계약을 작성하는 순서가 아닙니다",
    # K-3 중대3: 이상 점수 상태의 ④는 비어서 `바뀜`이 붙은 것이 아니다
    "②는 상태 계약과 글자 그대로 같습니다",
    "비어서가 아닙니다",
    # K-4 중대4: 起의 세 질문(4절이 답한 적 없는 것) — 結이 하나씩 회수한다
    "그 칸들은 각각 얼마짜리 일입니까?",
    "어느 칸이 우리 손을 벗어납니까?",
    "네 칸이 매번 다 바뀝니까?",
    "출력을 바꾸면 타깃 열만 바뀌는 것이 아닙니다",  # 4절 원문 blockquote (K-4)
    # K-5 경미: 화면에 실재하는 두 문자열로 근거 교체
    "`position` 1번은 `C102`",
    "`review_rank` 1번은 `C104`",
    # K-6: fixture 출처 표기 분리 / 입력 표 열 개수 대조 회피
    "이상 점수 네 개는 이 화면에서 처음 쓰는 값입니다",
    "지난 90일 구매 이력에서 뽑은 특징 몇 개",
    # K-6: 4절 화면에 실재하는 것으로 교체된 손잡이
    "되돌아갈 수 없습니다",
    # L-4: 4절 원문 blockquote 를 문자 단위 그대로 (축약하면 허위 인용)
    "순위 모델의 채점도 이 단위로 합니다 — 요청마다 상위 두 칸이 잘 맞았는지 세고, 요청들에 걸쳐 평균을 냅니다",
    "그 화면의 정원이 둘이었기 때문",
    # L-2 곁가지: ①→② 의존 진술 제거분
    "같은 원인에서 나온 형제",
    # L-4: 블록 32 Q2 를 경첩으로 (블록 17 과의 재답 방지)
    "이 한 줄이 곧바로 일정 차이로 번역됩니다",
    # L-4: 절댓값 온도 제거
    "우리가 일정을 잡을 수 있는 일",
    # J-6: 셀 이관 후 본문 회수분 — argsort 해설과 화면 맞물림
    "두 번째 항목(C102)이 1위, 네 번째 항목(C104)이 2위",
    "앞 절에서 원장을 세어 확정한 정답 열",
    "3명 — C102 · C103 · C104",
    "오늘 연락 상위 2명",
    # J-5/J-6: 75 GBP(4절, 둘 **사이**) ↔ 80·5(이 셀, **경계에서**) 관계 — 두 판본 방지
    "재는 자리가 다를 뿐",
    # K-6/§6-2 8번: 버튼 순서가 절 제목 나열 순서와 다른 이유
    "이 절 제목의 나열 순서와는 다릅니다",
]

# ─────────────────────────────────────────────────────────────────────────────
# C. 하류도 검수도 부르지 않지만 지우면 학습 목표에 못 닿는 골격
#    (4절이 돌연변이로 발견한 사각 유형 — 개념 정의·회수·구조)
# ─────────────────────────────────────────────────────────────────────────────
STRUCTURAL_ANCHORS = [
    "어디에 쓰이나요?",              # ml-track v2 훅 라벨
    "이 문장은 반쯤 맞습니다",        # 起의 긴장 — 結이 "어느 반이 틀렸나"로 닫는다
    # 起의 두 요청 — 結이 "회의에서 나온 두 요청"으로 회수한다. 장면이 없으면 회수가 허공을 짚는다
    "예상 매출도 같이 띄워",
    "오늘 누구부터 전화할지",
    "타깃 열만 바꿔서 다시 학습하면 되겠네",   # `반쯤 맞다`의 주어
    # 네 칸의 **정의** (이름만 남고 정의가 사라지는 것을 막는다 — 6·7절은 이름만 부른다)
    "원장에서 무엇을 세어 정답 열을 만들 것인가",
    "한 행이 무엇인가",
    "이 한 벌에서 점수가 몇 번 나오는가",
    "받아 가는 응답에 어떤 필드가 들어 있는가",
    "한 줄로 이어진 사슬이 아닙니다",   # L-2 재설계의 선언문
    "타깃 열**만",                   # ① 의 논지: 틀린 것은 `만`이다
    "이미 지나간 월요일은 되살릴 수 없습니다",   # ① 의 두 갈래 중 밖으로 나가는 쪽
    "아직 기록하지 않았다",           # 순위(기록 안 함) ↔ 이상 점수(기록 불가) 의 구분
    "기록할 수 없다",
    "월요일 목록 × 고객",             # ② 가 바뀌는 유일한 계약
    "묶음 경계를 지우면 안 됩니다",     # ② 의 실무 귀결
    "점수가 몇 개 나오는 판인가",       # ③ 의 범위 — 지표·합격선은 7절
    "이 장 마지막 절에서 다룹니다",      # 7절로의 위임(부채 명시)
    "분류에는 정답 열이 있고 이상 점수에는 없습니다",  # 轉의 판단 기준(6절이 재사용)
    "이 점수를 무엇과 견줄 것인가",
    "데이터가 같다는 사실은 이 가운데 어느 칸도 지켜 주지 않습니다",  # 結의 착지
    "한 줄 정리",                     # 정리 콜아웃 존재
    # [2026-07-30 3차] 접기 해체로 **주 흐름에 돌아온** 세 문단. COLLAPSIBLE 을 비웠으므로
    # 이제 `main` 에서 요구된다 — 다시 접으면 실패한다.
    "무엇을 벌할지 정하는 것이 곧 무엇을 잘하게 만들지 정하는 일",
    "④는 마지막에 확정하되, ①을 정하는 자리에서 이미 물어 두어야 합니다",
    "정답이 있는데 없는 척하고 시작하면",
    # 같은 세 문단에서 **논거·주장·사례**가 각각 하나뿐인 문장 — 돌연변이가 사각으로 잡아냈다.
    "학습에 들어가는 표는 같지 않습니다",          # 承 착지의 주장 (起 `같은 데이터잖아요` 의 답)
    "받아 가는 쪽 코드가 이미 그 모양에 맞춰져 있습니다",   # ④ 순서 주장의 유일한 논거
    "사기 여부가 확정된 열이 원장에 있다면",         # 轉 판단 기준의 유일한 구체 사례(BRIEF §0)
    # [3차 R2 · 검증 중1] 이번 라운드가 blk17 을 그 자리에 둔 **이유**(起 회수) 자체를 고정한다.
    # 앞 라운드는 문단은 고정했으면서 문단을 옮긴 이유는 고정하지 않았다 — 그 도입문만 지우는
    # 탐침이 통과했다. 인용 **대상**(blk1 의 대사)은 STRUCTURE_MIN 이 2회로 함께 묶는다.
    "起에서 팀장이 한 말",
    # [3차 R2 · 검증 중2] 두 회수가 같은 대사를 겨누던 것을 축으로 갈랐다. 그 갈래 자체를 고정한다.
    "모델 쪽에서",                    # blk17 = 팀장 대사 · **모델** 축
    "어느 반에서 틀렸는지",             # blk31 = 起 오해 문장 · **일의 크기** 축 (`반쯤 맞습니다` 해소)
    # [3차 R2 · 검증 경1] blk28 `이 구분`의 선행사 — 최근접 선행사는 순서/이상 점수라 붙들어야 한다
    "정답 열의 유무로 가르는",
    "문제가 아니라 분류 문제",
    # [3차 R2 · 검증 경2] blk3 `순서가 없습니다`와 반대 방향을 가리키던 `순서`의 축
    "점검표의 자리 번호에는 없던 순서",
    # [3차 R2] blk28 의 **주장** 쪽 — 위 별칭 정정의 짝(오해 인용문이 대신 서지 못하게)
    "둘 다 경계를 얹으면 상태가 됩니다",
]

STRUCTURE_MIN = {
    "한 줄 정리": 2,      # 承 끝 · 結 끝
    "###": 5,            # 소제목 최소 개수
    # ── 아래 셋은 **문장 단위 돌연변이가 뚫은 구멍**을 막는다 (2026-07-30 실측).
    #    앵커가 起와 結 두 곳에 있으면 한쪽이 통째로 지워져도 통과한다.
    #    K-4 는 起의 질문 ↔ 結의 회수가 **쌍으로** 있어야 성립하므로 2회를 요구한다.
    "어느 칸이 우리 손을 벗어납니까?": 2,
    "네 칸이 매번 다 바뀝니까?": 2,
    "그 칸들은 각각 얼마짜리 일입니까?": 2,
    # K-7: 자산 해설이 사실을 미리 보이되 **왜**를 걸어 둔다(轉이 답할 것을 남긴다).
    #      이 문면이 자산 해설에서 사라지고 轉에만 남으면 조기 노출 지적이 되살아난다.
    "起에서 예상한 모양 그대로입니다": 2,
    # [3차 R2 · 검증 중1] 起의 두 문장은 **원본과 회수가 쌍으로** 있어야 한다.
    #   `같은 데이터잖아요`            : blk1(팀장 대사) ↔ blk17(모델 축 회수)
    #   `타깃 열만 바꿔서 다시 학습하면…` : blk1(오해 문장) ↔ blk31(일의 크기 축 회수)
    # 한쪽만 요구하면 다른 쪽이 통째로 지워져도 통과한다(K-4 와 같은 구멍).
    "같은 데이터잖아요": 2,
    "타깃 열만 바꿔서 다시 학습하면 되겠네": 2,
}

VIZ_BOUND = ["output-contract-explorer", "what-the-response-keeps"]
# index.json 에서 되읽는다(스냅샷을 굽지 않는다 — content-refinement §5)
INDEX = ("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/problem-design/"
         "visualizations/index.json")
VIZ_STATE_LABELS = {
    i["id"]: [s["label"] for s in i.get("states", [])]
    for i in json.load(open(INDEX))["items"] if i["id"] in VIZ_BOUND
}
CELLS = ["ml-01-04-score-to-class-rank", "ml-01-04-threshold-loses-distance"]
# markdown 셀은 본문이 id 로 부르지 않는다(노트북 pane 이 붙는다) — 결속만 검사한다.
BINDS = sorted(CELLS + ["ml-01-04-md-stage-switch"])

# [2026-07-30 3차] **비었다.** 세 문면은 접기 해체로 전부 주 흐름으로 돌아왔고, 이제
# `main` 에서 요구된다 — 다시 접으면 게이트가 실패한다(BRIEF §5-6: 주 논지·논거·순서 주장은
# 접기에 넣지 않는다). 접기를 되살리려는 다음 라운드는 여기가 아니라 §5-6 을 먼저 읽을 것.
COLLAPSIBLE = set()

# 접기를 다시 만든다면 지켜야 할 계약(BRIEF §5-6). 지금은 0개라 공회전한다.
COLLAPSE_MIN_RAW = 300


def collect(sec, include_collapse=False):
    """주 흐름 문자열. include_collapse=True 면 접기 안까지 포함."""
    out = []

    def walk(blocks, inside):
        for b in blocks:
            if b.get("type") == "collapse":
                if include_collapse or inside:
                    pass
                out.append(b.get("title", "")) if include_collapse else None
                walk(b.get("blocks", []), True)
                continue
            if inside and not include_collapse:
                continue
            for k in ("body_md", "explanation_md", "caption", "katex"):
                v = b.get(k)
                if isinstance(v, str):
                    out.append(v)
    walk(sec["body"]["flow"], False)
    return "\n".join(out)


def check(sec, verbose=True):
    main = collect(sec, include_collapse=False)
    full = collect(sec, include_collapse=True)
    fails = []
    for label, lst in (("하류 인용", CITED_BY_DOWNSTREAM),
                       ("검수 반영분", REVIEW_FIXES),
                       ("골격", STRUCTURAL_ANCHORS)):
        for s in lst:
            hay = full if s in COLLAPSIBLE else main
            if s not in hay:
                fails.append(f"[{label}] 소실: {s[:70]}")
    for s, n in STRUCTURE_MIN.items():
        c = main.count(s)
        if c < n:
            fails.append(f"[구조] `{s}` {c}회 < 최소 {n}회")
    # viz 배치 · 셀 결속
    vizzes = []

    def wv(blocks):
        for b in blocks:
            if b.get("type") == "visual":
                vizzes.append(b["viz"])
            if b.get("type") == "collapse":
                wv(b.get("blocks", []))
    wv(sec["body"]["flow"])
    for v in VIZ_BOUND:
        if v not in vizzes:
            fails.append(f"[구조] viz 배치 해제됨: {v}")
    for c in CELLS:
        if c not in main:
            fails.append(f"[구조] 실습 셀 호출 소실: {c}")
    # visualization-standard §6 — 상태 2개 이상이면 `**[라벨]**` 이 버튼 label 과 글자 그대로 일치
    for b in sec["body"]["flow"]:
        if b.get("type") != "visual":
            continue
        for lab in VIZ_STATE_LABELS.get(b["viz"], []):
            if f"**[{lab}]**" not in b.get("body_md", ""):
                fails.append(f"[구조] {b['viz']} 상태 문단 누락: **[{lab}]**")
    # ── caption 보존 (6·7절이 각각 전량 삭제로 FAIL 난 자리) ──────────────────
    #    `VisualCaption`(ConceptFlow.tsx:569) 이 그림 아래·해설 위에 그리는,
    #    "눌러 볼 상태가 있다"는 유일한 신호다. 접기 안 visual 도 같다.
    def audit_visual(blocks, where="주 흐름"):
        for b in blocks:
            if b.get("type") == "collapse":
                audit_visual(b.get("blocks", []), f"접기 `{b.get('title','')[:24]}`")
                continue
            if b.get("type") != "visual":
                continue
            if not (b.get("caption") or "").strip():
                fails.append(f"[캡션] {where}: `{b.get('viz')}` caption 결손")
            if not (b.get("body_md") or "").strip():
                fails.append(f"[구조] {where}: `{b.get('viz')}` 해설 결손")
    audit_visual(sec["body"]["flow"])

    # ── 접기 계약 (BRIEF §5-6) — 0개여도 규칙은 남긴다 ────────────────────────
    def audit_collapse(blocks, depth=0):
        for b in blocks:
            if b.get("type") != "collapse":
                continue
            if depth >= 1:
                fails.append(f"[접기] 중첩 깊이 2: {b.get('title','')[:30]}")
            kids = b.get("blocks", [])
            raw = sum(len(x.get("body_md", "") or "") for x in kids)
            rich = any(x.get("type") in ("visual", "code", "formula") for x in kids) or \
                any("|---" in (x.get("body_md", "") or "") for x in kids)
            if raw < COLLAPSE_MIN_RAW and not rich:
                fails.append(
                    f"[접기] 크기 하한 미달 raw {raw}자 < {COLLAPSE_MIN_RAW} "
                    f"且 시각자료·표·코드 없음: {b.get('title','')[:30]}")
            for x in kids:
                if x.get("type") == "visual" and not (x.get("caption") or "").strip():
                    fails.append(f"[캡션] 접기 안 `{x.get('viz')}` caption 결손")
            audit_collapse(kids, depth + 1)
    audit_collapse(sec["body"]["flow"])

    if sec["id"] != "same-data-different-outputs":
        fails.append("[구조] 섹션 id 변경")
    if sec["title"] != "같은 데이터, 다른 출력 — 회귀·분류·순위·이상 점수":
        fails.append("[구조] 섹션 title 변경")
    if sorted(sec.get("binds_cells", [])) != BINDS:
        fails.append(f"[구조] binds_cells 변경: {sec.get('binds_cells')} (기대 {BINDS})")
    if verbose:
        for f in fails:
            print("FAIL", f)
    return fails


def _sentences(text):
    """문장 단위 분할 — `~습니다.` 계열 종결 + 줄바꿈."""
    parts = re.split(r"(?<=[.!?])\s+|\n{2,}", text)
    return [p for p in parts if len(p.strip()) >= 12]


def mutate(path):
    raw = json.load(open(path))
    base = check(raw, verbose=False)
    print(f"원본: {'통과' if not base else str(len(base)) + '건 실패'}")

    # ① 블록 삭제 돌연변이
    blind_b, tot_b = [], 0
    flow = raw["body"]["flow"]
    for i, b in enumerate(flow):
        if b.get("type") == "text" and b.get("body_md", "").strip().startswith("<br>"):
            continue  # 구분선 제외
        tot_b += 1
        m = json.loads(json.dumps(raw))
        del m["body"]["flow"][i]
        if len(check(m, verbose=False)) <= len(base):
            blind_b.append((i, b.get("type"), (b.get("body_md") or "")[:46].replace("\n", " ")))
    print(f"블록 삭제 돌연변이 {tot_b}건 → 사각 {len(blind_b)}건")
    for i, t, s in blind_b:
        print(f"   사각 blk{i} [{t}] {s}")

    # ② 문장 삭제 돌연변이 (실제 편집의 73%가 문장 단위였다)
    blind_s, tot_s = [], 0
    for i, b in enumerate(flow):
        for key in ("body_md",):
            txt = b.get(key)
            if not isinstance(txt, str) or txt.strip().startswith("<br>"):
                continue
            for s in _sentences(txt):
                tot_s += 1
                m = json.loads(json.dumps(raw))
                m["body"]["flow"][i][key] = txt.replace(s, "", 1)
                if len(check(m, verbose=False)) <= len(base):
                    blind_s.append((i, s[:56].replace("\n", " ")))
    print(f"문장 삭제 돌연변이 {tot_s}건 → 사각 {len(blind_s)}건")
    for i, s in blind_s:
        print(f"   사각 blk{i} :: {s}")
    return blind_b, blind_s


if __name__ == "__main__":
    p = sys.argv[1]
    sec = json.load(open(p))
    if "--mutate" in sys.argv:
        mutate(p)
        sys.exit(0)
    f = check(sec)
    # 리더 계량자 measure_all.py 와 같은 자.
    # **caption 은 세지 않는다** — 분량 지표에 넣으면 지울 유인이 생긴다(6·7절 FAIL 의 배경).
    # 캡션은 길이가 아니라 위 `[캡션]` 불변식으로 검사한다.
    MD = re.compile(r"<[^>]+>|[*`|#>\[\]()_~-]|\s")
    body = "".join(
        (b.get("body_md", "") or "")
        for b in sec["body"]["flow"] if b.get("type") != "collapse"
    )
    coll = 0
    ncoll = 0
    for b in sec["body"]["flow"]:
        if b.get("type") == "collapse":
            ncoll += 1
            coll += sum(len(x.get("body_md", "") or "") for x in b.get("blocks", []))
    nv = sum(1 for b in sec["body"]["flow"] if b.get("type") == "visual")
    nb = len(sec.get("binds_cells") or [])
    vis = len(MD.sub("", body))
    print(f"\n주 흐름 raw {len(body)}자 · 보이는 글자 {vis}자 · 접기 {ncoll}개/{coll}자(raw) · "
          f"visual {nv} · binds {nb}")
    print(f"→ {vis/600 + nv*1.0 + nb*2.5:.2f}분 (리더 계량자 measure_all.py 와 같은 식)")
    print("PASS" if not f else f"FAIL {len(f)}건")
    sys.exit(1 if f else 0)

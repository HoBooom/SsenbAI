# -*- coding: utf-8 -*-
"""ML 1장 1절 게이트 — 저장된 JSON 하나를 받아 계약을 전수 검사한다.

빌드 스크립트와 분리한 이유: **돌연변이 검사를 돌리려면 게이트가 "파일을 받는 함수"여야** 한다.
빌드 안에 assert 를 박아 두면 빌드가 만든 것만 검사하게 되어, 문장을 하나 지운 변조본을
게이트에 통과시켜 보는 일 자체가 불가능하다(1절 R3 에서 diffcheck v1 이 실패한 유형과 같다).

usage:  python3 gate01.py [path.json]   → exit 0(통과) / 1(반려)
"""
import ast
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
VIZ = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/problem-design/visualizations"
DEFAULT = os.path.join(HERE, "01-what-is-machine-learning.json")

# 리더 계량과 같은 자 — 태그·마크다운 기호·공백을 뺀 '보이는 글자'
_MD = re.compile(r"<[^>]+>|[*`|#>\[\]()_~-]|\s")
visible = lambda s: len(_MD.sub("", s))

# ---------------------------------------------------------------- 계약 상수
# 하류 절이 문면으로 부르는 앵커 — 지우거나 접으면 하류 논증이 무너진다.
CITED_BY_DOWNSTREAM = [
    "여러 열을 섞어 만든 새로운 방향",   # 6절: "1절에서 축이 표의 열이 아니라 … 라고 했습니다"
    "표의 열이 아니라",
    "일치가 보장되는 것은 아닙니다",     # 6절: "1절도 같은 이유로 … 못 박았습니다"
    "기계학습을 배우는 사람이 가장 먼저 배워야 할 것은",   # 2절이 큰따옴표로 직접 인용
    # 6절이 "1절 연습 세 번째 문항과 같은 문장"으로 부른다. 2026-07-30 개정에서 연습(문제)
    # 자체는 걷어냈으나 **이 문장은 주 흐름 산문으로 살려 두었다** — 6절의 '같은 문장'이
    # 가리킬 대상이 사라지지 않게 하기 위해서다. ('연습 세 번째 문항'이라는 지시어 자체는
    # 여전히 6절 쪽 수정이 필요하며 리더에게 보고했다.)
    "우리 고객을 몇 개 유형으로 나눠 주세요",
    # 2절: "1절의 두 단계 질문(기준이 확정돼 있는가, 정답이 데이터에 남는가)"
    "두 단계 질문",
    # 6절: "첫 번째는 1절이 **아무리 기다려도 생기지 않는 정답**의 예로 든 그 문장 그대로이고"
    #  2026-07-30 카드 전환 라운드에서 6절 본문을 실측해 새로 등록했다. 앞 라운드 목록에 없었고,
    #  개조식 전환에서 이 구가 항 앞머리로 옮겨 갔으므로 문면을 계약으로 못 박는다.
    "아무리 기다려도 생기지 않는 정답",
]
# 검수 지적의 수정분 — 분량 때문에 빼면 그 지적이 되살아난다(notes.md 조회 결과)
REVIEW_FIXES = [
    "모델을 만드는 일과 모델을 쓰는 일은 이렇게 분리되어 있습니다",       # 2R (a)
    "사람은 답을 아는데 그 답의 근거를 조건문으로 적을 수 없는 경우입니다",  # 2R (c)
    # 3R (g) 범례 3항: 원 앵커 문면 `검은 테두리는 데이터·처리·답입니다` 는 2026-07-30 카드 전환에서
    #  3항 목록으로 재기술됐다. 지적의 요구는 문면이 아니라 **화면 3항 == 본문 3항** 이었으므로
    #  문자열 앵커를 `검은 테두리` 로 좁히고, 대신 C7b 가 자산 범례와 항 수·라벨을 직접 대조한다.
    "검은 테두리",
    "3으로 정했다면 그림은 완전히 달라졌을 것입니다",                    # 2R (f)
    "이 장 6절에서 라벨이 없을 때의 판단을 한 번 더 짚고",               # 3R (l)
]
# §6-2 7 — 무출처 빈도·최상급 어근
ROOTS = ["대개", "보통", "가장", "상당수", "흔", "자주", "대부분", "거의", "종종"]
BENIGN = ("마흔", "흔들")           # 형태소 겹침
ROOT_EXEMPT = ["기계학습을 배우는 사람이 가장 먼저 배워야 할 것은"]   # 저자의 순서 주장(2절 인용)
# 개념 본문에 두지 않는 것 — 점검문제·답 공개 구조(사용자 지시 2026-07-30, BRIEF §5-6)
QUIZ_MARKERS = ["펼치세요", "답 맞춰", "다 정한 뒤에", "정답표", "적용해 보세요",
                "직접 풀어", "채점해 보", "맞춰 보기"]
# 접기 크기 하한(BRIEF §5-6) — 본문 300자 미만이면 시각자료·표·코드를 품어야 한다
COLLAPSE_MIN = 300

FAILS = []


def need(cond, msg):
    if not cond:
        FAILS.append(msg)
    return cond


def main_text(flow, fields=("body_md", "explanation_md")):
    return "".join(b.get(f, "") for b in flow if b["type"] != "collapse" for f in fields)


def collapse_text(b):
    return "".join(x.get("body_md", "") for x in b["blocks"])


def run(path):
    doc = json.load(open(path, encoding="utf-8"))
    flow = doc["body"]["flow"]
    MAIN = main_text(flow)
    ALL = json.dumps(doc, ensure_ascii=False)

    # C1 flow 블록 계약 (§3.2)
    for i, b in enumerate(flow):
        need(b["type"] in ("text", "visual", "formula", "code", "collapse"), f"C1 블록{i} 타입 {b['type']}")
        if b["type"] in ("text", "visual"):
            need(b.get("body_md", "").strip(), f"C1 블록{i} body_md 비었음")
        if b["type"] == "visual":
            need(b.get("caption", "").strip(), f"C1 블록{i} caption 비었음/누락")   # 6절 사고 유형
            need(b.get("viz"), f"C1 블록{i} viz 누락")
        if b["type"] == "code":
            need(b.get("code") and b.get("explanation_md"), f"C1 블록{i} code/explanation_md")
            try:
                ast.parse(b["code"])
            except SyntaxError as e:
                need(False, f"C1 블록{i} 파이썬 파싱 실패 {e}")
        if b["type"] == "collapse":
            need(b.get("title", "").strip(), f"C1 블록{i} collapse title 비었음")
            need(len(b.get("blocks", [])) >= 1, f"C1 블록{i} collapse 자식 0")
            need(all(x["type"] != "collapse" for x in b["blocks"]), f"C1 블록{i} 중첩 깊이 1 위반")
            for x in b["blocks"]:
                need(x["type"] in ("text", "visual", "formula", "code"), f"C1 블록{i} 자식 타입 {x['type']}")
                if x["type"] == "visual":
                    need(x.get("body_md", "").strip(), f"C1 블록{i} 접기 안 visual 해설 누락(단언 13)")
                    need(x.get("caption", "").strip(), f"C1 블록{i} 접기 안 visual caption 누락")
    need(not ({"body_md", "media", "summary", "code_illustration"} & set(doc["body"])),
         "C1 flow 와 공존 금지 키")

    # C2 viz id 실재 (§6.2)
    ids = {v["id"] for v in json.load(open(os.path.join(VIZ, "index.json")))["items"]}
    for b in flow:
        vs = [b] if b["type"] == "visual" else ([x for x in b["blocks"] if x["type"] == "visual"]
                                                if b["type"] == "collapse" else [])
        for v in vs:
            need(v["viz"] in ids, f"C2 미등록 viz {v.get('viz')}")

    # C3 섹션 정체성 — 변경 금지
    need(doc["id"] == "what-is-machine-learning", "C3 id 변경됨")
    need(doc["title"] == "기계학습이란 무엇인가", "C3 title 변경됨")

    # C4 viz 배치·caption 문면 (필드 단위 — 6절이 caption 5건을 조용히 잃은 유형)
    need([b["viz"] for b in flow if b["type"] == "visual"] ==
         ["program-rules-vs-learned-rules", "supervised-vs-unsupervised"], "C4 viz 배치 변경")
    caps = {b["viz"]: b.get("caption") for b in flow if b["type"] == "visual"}
    need(caps.get("program-rules-vs-learned-rules") == "판단 기준의 자리, 그리고 답이 나오는 순간",
         f"C4 fig1 caption 변조 {caps.get('program-rules-vs-learned-rules')!r}")
    need(caps.get("supervised-vs-unsupervised") == "같은 점, 정답이 있을 때와 없을 때",
         f"C4 fig2 caption 변조 {caps.get('supervised-vs-unsupervised')!r}")

    # C5 §6-2 7 무출처 빈도·최상급 어근
    hits = {}
    for r in ROOTS:
        for m in re.finditer(re.escape(r), ALL):
            ctx = ALL[max(0, m.start() - 1):m.start() + len(r) + 2]
            if any(x in ctx for x in BENIGN):
                continue
            if any(e in ALL[max(0, m.start() - 45):m.start() + 45] for e in ROOT_EXEMPT):
                continue
            hits.setdefault(r, []).append(ALL[max(0, m.start() - 14):m.start() + 16])
    need(not hits, f"C5 빈도/최상급 어근 잔존 {hits}")
    for e in ROOT_EXEMPT:
        need(e in ALL, f"C5 어근 예외가 가리키는 문장이 사라짐: {e}")

    # C6 하류 인용 앵커 — 주 흐름(접기 밖)에 살아 있어야 한다
    for c in CITED_BY_DOWNSTREAM:
        need(c in MAIN, f"C6 하류 절이 인용하는 문면이 주 흐름에 없음: {c}")
    # C6b 짝 계약 — 2026-07-30 개조식 전환에서 **한 문장이 여러 항으로 갈렸다.**
    #  붙어 있던 문면(10-gram)은 끊겼지만 하류가 부르는 것은 연속 문자열이 아니라 **짝**이다.
    #  그래서 '한 줄 안에 함께 있는가'로 건다 — 항을 쪼개도 짝이 흩어지면 반려된다.
    #   · 6절: "덩어리를 찾는 군집, 축을 찾는 차원 축소, 튀는 값을 찾는 이상 탐지"
    #   · 2절: "색은 1절과 같습니다 — 파랑은 사람이 쓴 판단 기준, 붉은색은 학습이 만들어 낸 것"
    #  ("축을 찾", …) — 단순히 "축" 으로 걸면 `차원 축소` 안의 '축' 이 자기 자신을 만족시켜
    #  검사가 한 번도 실패하지 않는다(돌연변이 M15 가 이 구멍을 뚫었다. 2026-07-30).
    PAIRS = [("덩어리", "군집"), ("축을 찾", "차원 축소"), ("튀는 값", "이상 탐지"),
             ("파란", "사람이 쓴 판단 기준"), ("붉은", "학습이 만들어 낸 것")]
    main_lines = [l for b in flow if b["type"] != "collapse"
                  for l in b.get("body_md", "").split("\n")]
    for a, c in PAIRS:
        need(any(a in l and c in l for l in main_lines),
             f"C6b 하류가 짝으로 부르는 두 말이 한 줄에서 갈라짐: {a} ↔ {c}")

    # C7 검수 수정분
    for c in REVIEW_FIXES:
        need(c in MAIN, f"C7 검수 수정분이 주 흐름에서 사라짐: {c}")

    # C7b fig1 범례 — 자산 화면의 범례 항 수·라벨과 본문 열거가 일치해야 한다.
    #  2R 관찰("본문 열거도 셋이어야 합니다")의 재기술분. 문자열 하나가 아니라 대응을 검사한다.
    _a1 = open(os.path.join(VIZ, "program-rules-vs-learned-rules.html"), encoding="utf-8").read()
    _fig1 = next((b["body_md"] for b in flow if b.get("viz") == "program-rules-vs-learned-rules"), "")
    asset_legend = re.findall(r'<span class="sq"[^>]*></span><span[^>]*>([^<]+)</span>', _a1)
    need(len(asset_legend) == 3, f"C7b 자산 범례 항 수 {len(asset_legend)} — 3항 전제 붕괴")
    body_legend = [l for l in _fig1.split("\n") if re.match(r"^- \*\*(파란|붉은|검은)", l)]
    need(len(body_legend) == len(asset_legend),
         f"C7b fig1 본문 범례 {len(body_legend)}항 ≠ 화면 {len(asset_legend)}항")
    for lab in ["사람이 쓴 판단 기준", "학습이 만들어 낸 것", "데이터·처리·답"]:
        need(lab in _fig1, f"C7b fig1 본문이 범례 라벨을 빠뜨림: {lab}")

    # C8 접기 계약 (BRIEF §5-6)
    for i, b in enumerate(flow):
        if b["type"] != "collapse":
            continue
        body = collapse_text(b)
        rich = any(x["type"] in ("visual", "code") for x in b["blocks"]) or "|---" in body
        need(visible(body) >= COLLAPSE_MIN or rich,
             f"C8 접기 '{b['title'][:24]}' {visible(body)}자 — 하한 {COLLAPSE_MIN}자 미달이고 시각자료·표·코드도 없음")
        need(not re.fullmatch(r"\s*\(?(심화|더 보기|참고)\)?\s*", b["title"]),
             f"C8 접기 제목이 빈 라벨: {b['title']}")

    # C9 점검문제·답 공개 구조 부재 (사용자 지시 2026-07-30)
    for q in QUIZ_MARKERS:
        need(q not in ALL, f"C9 점검문제/답 공개 문면 잔존: {q}")
    need("연습" not in ALL, "C9 '연습' 문면 잔존")
    # 요청을 번호로 늘어놓고 분류시키는 구조가 없어야 한다
    for i, b in enumerate(flow):
        for f in ("body_md", "explanation_md"):
            t = b.get(f, "")
            if len(re.findall(r"^\s*\d\.\s+\S", t, re.M)) >= 3:
                need(False, f"C9 블록{i}.{f} 3항 이상 번호 목록(요청 나열 구조 재발)")
    need(len(re.findall(r"^\|\s*\d\.\s", ALL, re.M)) == 0, "C9 번호 매긴 판정표 잔존")

    # C9b 원문자 ①②③ 는 fig1 해설(전통적 프로그래밍 / 학습 시점 / 사용 시점)의 전용 기호다.
    #  두 단계 질문이 같은 기호를 쓰면 한 절 안에서 같은 기호가 두 가지를 가리킨다(§6-2 2·6 유형).
    for i, b in enumerate(flow):
        for f in ("body_md", "explanation_md"):
            if re.search(r"[①②③]", b.get(f, "")) and b.get("viz") != "program-rules-vs-learned-rules":
                need(False, f"C9b 블록{i}.{f} 원문자 ①②③ 가 fig1 해설 밖에서 사용됨")
        if b["type"] == "collapse":
            for j, x in enumerate(b["blocks"]):
                need(not re.search(r"[①②③]", x.get("body_md", "")),
                     f"C9b 블록{i}.blocks[{j}] 원문자 ①②③ 사용")

    # C10 접기 자립성 — 접힌 것을 안 읽어도 논지가 선다
    need("3개월" not in MAIN, "C10 경계 사례 근거가 접기 밖에 샘")
    for t in ["지도학습", "비지도학습", "군집", "차원 축소", "이상 탐지", "모델", "규칙"]:
        need(t in MAIN, f"C10 핵심 용어가 주 흐름에 없음: {t}")
    need("규칙으로 풀 일입니다" in MAIN and "무료 배송" in MAIN, "C10 규칙 판정 근거가 주 흐름에 없음")

    # C11 배송비 씨앗 회수 3회 이상 (1차 확정 구조)
    need(MAIN.count("배송") >= 3, f"C11 배송 회수 {MAIN.count('배송')}회")

    # C12 1차 확정 구조 보존
    need(flow[0]["body_md"].startswith('> <span data-color="emphasis">**어디에 쓰이나요?**'), "C12 훅 블록")
    need([b["type"] for b in flow[:3]] == ["text"] * 3, "C12 起 3블록")
    need(sum(1 for b in flow if b["type"] == "text" and b["body_md"].startswith("**오해 ")) == 3,
         "C12 轉 오해 1-1-1")
    need("학습 시점" in MAIN and "사용 시점" in MAIN, "C12 두 순간")
    need("예시를 다시 모으는 일로 바뀐 것입니다" in MAIN, "C12 재학습 순환")
    need("정말 규칙으로는 풀리지 않는 문제인가" in MAIN, "C12 結 미해결 질문")
    need(sum(1 for b in flow if b["type"] == "text"
             and b["body_md"].startswith("> **<span")) == 2, "C12 한 줄 정리 2개")

    # C15 카드 리듬 계약 (BRIEF §2 — 2026-07-30 형식 전환 라운드에서 신설)
    #  압축 라운드의 계약(C12)은 "무엇이 남아 있는가"만 봤다. 형식 전환 라운드는 배치가 계약이므로
    #  카드 수·목록 항 수·항이 문단화되지 않았는지·접기 유형 접두를 함께 못 박는다.
    heads = [b["body_md"] for b in flow if b["type"] == "text" and b["body_md"].startswith("### ")]
    need(len(heads) == 5, f"C15 카드(### 소제목) {len(heads)}장 — 계약 5장(BRIEF §2 4~6)")
    seg, segs = [], []
    for b in flow:
        if b["type"] == "text" and b["body_md"].strip() == "<br>\n\n---\n\n<br>":
            segs.append(seg)
            seg = []
        else:
            seg.append(b)
    segs.append(seg)
    need(len(segs) == 7, f"C15 구분선 구간 {len(segs)}개 — 起 + 카드 5 + 結 = 7")
    for k, sg in enumerate(segs):
        if k in (0, len(segs) - 1):   # 起·結 은 산문이 진다(BRIEF §2 하드 4) — 목록을 강제하지 않는다
            continue
        txt = "".join(b.get("body_md", "") for b in sg if b["type"] != "collapse")
        # 개조식은 두 형태를 인정한다: `- **머리** — 한 줄` 목록, 또는 **병렬 표제 블록 3개 이상**.
        #  轉 카드(오해 3종)는 각 항이 근거를 한 문단씩 들고 있어 목록으로 접으면 `- ` 만 붙인
        #  문단이 된다(BRIEF §2 "안 되는 것" 첫 줄). 그 카드는 3블록 병렬이 개조식 역할을 한다.
        parallel = sum(1 for b in sg if b["type"] == "text"
                       and re.match(r"^\*\*[^*\n]+\*\*\n", b.get("body_md", "")))
        need(re.search(r"^- \*\*", txt, re.M) or parallel >= 3,
             f"C15 카드{k}에 개조식(목록 또는 병렬 표제 3블록)이 없음")
        need(re.search(r"^### ", txt, re.M), f"C15 카드{k}에 ### 소제목이 없음")
    for i, b in enumerate(flow):
        for x in (b["blocks"] if b["type"] == "collapse" else [b]):
            for f in ("body_md", "explanation_md"):
                for chunk in re.findall(r"(?:^- .*(?:\n|$))+", x.get(f, ""), re.M):
                    items = [l for l in chunk.strip().split("\n") if l.startswith("- ")]
                    need(len(items) <= 5, f"C15 블록{i}.{f} 한 목록 {len(items)}항 — 5항 상한")
                    for it in items:
                        # 항이 문단이 되는 것을 막는 두 자. 상한 75 는 실측 최대(63)에 여유를 준 값이고,
                        # 굵기 스팬 상한 2 는 `**앞머리** — 본문` 형태를 강제한다(항을 여러 개 이어
                        # 붙이면 스팬이 3개가 되는데, 길이만으로는 그 변조가 상한을 넘지 않을 수 있다).
                        need(visible(it) <= 75,
                             f"C15 블록{i}.{f} 목록 항이 문단화({visible(it)}자): {it[:24]}")
                        nb = len(re.findall(r"\*\*[^*\n]+\*\*", it))
                        need(nb <= 2,
                             f"C15 블록{i}.{f} 목록 항에 굵기 스팬 {nb}개 — 항 여러 개가 한 줄에 뭉쳤다")
    KIND = ("쉽게 풀어보기 — ", "더 깊이 — ", "경계 사례 — ", "선택 — ")
    titles = [b["title"] for b in flow if b["type"] == "collapse"]
    for t in titles:
        need(t.startswith(KIND), f"C15 접기 제목에 유형 접두가 없음: {t}")
    need(sum(1 for t in titles if t.startswith("쉽게 풀어보기 — ")) <= 5,
         "C15 친절 설명형 접기 5개 초과 — 주 흐름 과압축 신호(BRIEF §3)")

    # C16 개조식 전환이 새로 만든 두 위험 (2026-07-30 카드 라운드 후속 점검에서 신설)
    #  (a) **목록 앞에서 개수를 선언하면 그 선언은 목록 항 수에 묶인다**(결함 ②).
    #      카드1은 `이기는 자리는 하나, 무너지는 자리는 둘`로 3항을 예고하고, 목록 뒤에서
    #      `무너지는 두 경우`로 한 번 더 센다. 항 하나가 지워지면 선언 두 곳이 동시에 거짓이
    #      되는데, 앞 라운드 계약(C15)은 "5항 이하"만 봐서 이 방향을 잡지 못했다.
    blk = next((b["body_md"] for b in flow
                if b["type"] == "text" and "무너지는 두 경우" in b.get("body_md", "")), None)
    if need(blk is not None, "C16 카드1 목록 블록(`무너지는 두 경우`)이 사라짐"):
        n_items = len(re.findall(r"^- \*\*", blk, re.M))
        need(n_items == 3, f"C16 카드1 목록 {n_items}항 — 선언(이기는 1 · 무너지는 2)과 어긋남")
        need("이기는 자리는 하나, 무너지는 자리는 둘입니다" in blk,
             "C16 카드1 개수 예고가 사라짐 — 목록이 셋인데 스캔 전 형태 선언이 없어짐")
        for head in ["- **기준이 문서로 확정된 일에는 이 방식이 정답입니다**",
                     "- **그런데 변종이 규칙보다 빨리 늘어나면 무너집니다**",
                     "- **아예 규칙을 쓸 수조차 없는 일도 있습니다**"]:
            need(head in blk, f"C16 카드1 목록 항머리 소실: {head}")
    #  (b) **추상 용어의 유일한 구체 장면**(BRIEF §0·§2 "안 되는 것" 3번).
    #      카드 전환 1차에서 `게임·로봇 제어`가 실제로 소실됐다 — 강화학습은 이 절의 범위 밖이라
    #      정의만 남기면 배경지식 0인 학습자에게 빈 이름이 된다. 주 흐름에 있어야 한다.
    for s in ["게임·로봇 제어", "사진 속 강아지", "손글씨 4와 9"]:
        need(s in MAIN, f"C16 추상 용어의 유일한 구체 장면이 주 흐름에서 사라짐: {s}")

    # C13 자산 실재 문자열 + fig1 좌표 (§6-2 1·3)
    a1 = open(os.path.join(VIZ, "program-rules-vs-learned-rules.html"), encoding="utf-8").read()
    a2 = open(os.path.join(VIZ, "supervised-vs-unsupervised.html"), encoding="utf-8").read()
    fig1 = next(b["body_md"] for b in flow if b.get("viz") == "program-rules-vs-learned-rules")
    fig2 = next(b["body_md"] for b in flow if b.get("viz") == "supervised-vs-unsupervised")
    for s in ["k = 2", "결정 경계", "클래스 A", "클래스 B", "묶음 1", "특징 1", "특징 2"]:
        need(s in a2, f"C13 fig2 화면 문자열 {s}")
    # 본문이 실제로 인용하는 문자열은 화면에 그 자리에 있어야 한다(§6-2 3)
    for s in ["k = 2", "결정 경계", "클래스 A", "클래스 B", "특징 1", "특징 2"]:
        need(s in fig2 and s in a2, f"C13 fig2 본문 인용↔화면 {s}")
    for s in ["규칙", "모델 = 규칙", "답", "데이터", "① 전통적 프로그래밍", "학습이 만들어 낸 것"]:
        need(s in a1, f"C13 fig1 화면 문자열 {s}")
    # C13b fig2 내부 정합 — 마지막 문단이 "그 점 하나만 추적해 보세요"로 **앞에서 소개한 점**을
    #  받는다. 소개 문장이 사라지면 지시 대상이 없는 관찰 지시가 된다(돌연변이 검사가 찾아낸
    #  구멍. 2026-07-30). 두 상태의 관찰이 이 한 점에 걸려 있으므로 계약으로 못 박는다.
    need("삼각형이 하나 외따로" in fig2, "C13b fig2 이상점 소개 문장 소실 — 뒤의 추적 지시가 지시 대상을 잃음")
    need("그 점 하나만 추적" in fig2, "C13b fig2 추적 관찰 지시 소실")
    need("여덟 점" in fig2, "C13b fig2 묶음 크기 관찰(여덟 점) 소실")

    # C14 상태 라벨 ↔ 버튼 label 글자 일치 (§5)
    btns = re.findall(r"<button[^>]*>([^<]+)</button>", a2)
    need(re.findall(r"\*\*\[([^\]]+)\]\*\*", fig2) == btns == ["지도학습", "비지도학습"],
         "C14 상태 라벨 불일치")
    need("<button" not in a1 and not re.findall(r"\*\*\[([^\]]+)\]\*\*", fig1),
         "C14 정적 자산에 상태 라벨")
    # fig1 좌표 — 본문이 주장하는 배치 사실
    tx = {}
    for m in re.finditer(r'<text[^>]*x="([0-9.]+)"[^>]*y="([0-9.]+)"[^>]*>([^<]*)</text>', a1):
        tx.setdefault(m.group(3), []).append((float(m.group(1)), float(m.group(2))))
    try:
        x_rule_1 = [x for x, y in tx["규칙"] if y < 200][0]
        x_model_3 = [x for x, y in tx["모델 = 규칙"] if y > 400][0]
        x_ans = sorted(x for x, y in tx["답"])
        need(x_rule_1 == x_model_3, "C13 ①③ 첫 칸 x 불일치")
        need(len(x_ans) == 2 and x_ans[0] == x_ans[1], "C13 ①③ '답' x 불일치")
        need(tx["답 (예시)"][0][0] < x_ans[0], "C13 ②의 답이 ③보다 왼쪽이 아님")
        need(x_ans[0] == max(x for v in tx.values() for x, _ in v), "C13 ③의 답이 오른쪽 끝 아님")
    except (KeyError, IndexError) as e:
        need(False, f"C13 fig1 좌표 파싱 실패 {e}")

    return doc, flow, MAIN


if __name__ == "__main__":
    p = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
    try:
        run(p)
    except Exception as e:                                    # 파싱 불가도 반려
        FAILS.append(f"C0 게이트 실행 실패: {type(e).__name__} {e}")
    if FAILS:
        print(f"GATE FAIL ({len(FAILS)}) — {p}")
        for f in FAILS:
            print("  ⛔", f)
        sys.exit(1)
    print(f"GATE PASS — {p}")

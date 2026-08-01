# -*- coding: utf-8 -*-
"""ML 1장 2절 3차 개정 게이트.

`build_02_p3.py` 가 낸 스테이징 JSON을 **파일로 다시 읽어** 검사한다(빌더 메모리를 믿지 않는다).
돌연변이 시험(mutate02.py)이 이 파일을 그대로 재사용하므로, 검사는 전부 결정론이어야 한다.

FAIL 축:
  A. flow 블록 계약            F. 접기 계약(§5-6 존재 이유·크기 하한·중첩 깊이)
  B. visual.caption 전수        G. 상태 라벨 ↔ 자산 버튼 문자열
  C. 자산 실재 · index 불변식   H. 본문이 그림에 대해 주장하는 사실(자산 소스 재계산)
  D. 주 흐름 앵커(하류·검수)    I. 무출처 빈도·최상급 어근
  E. 상류(1절) 문면 대조        J. id/title/binds_cells 불변 · 보고 높이 ↔ index.json
  K. 인과 주장의 **방향** (자산 함수에서 부호를 재유도해 금지 문면을 생성)
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = "/Users/hobongs/Desktop/SsenbAI"
VIZDIR = os.path.join(REPO, "_workspace/content/ml/problem-design/visualizations")
INDEX = os.path.join(VIZDIR, "index.json")
SEC01 = os.path.join(HERE, "01-what-is-machine-learning.json")   # 병합 예정 스테이징
CONCEPT = os.path.join(REPO, "_workspace/content/ml/problem-design/concept.json")  # 현재 병합본

FAILS = []


def fail(axis, msg):
    FAILS.append(f"[{axis}] {msg}")


def load(path=None):
    return json.load(open(path or os.path.join(HERE, "02-when-ml-is-needed.json"), encoding="utf-8"))


def texts(blocks, include_collapse=True):
    out = []
    for b in blocks:
        for k in ("body_md", "title", "caption", "explanation_md"):
            v = b.get(k)
            if isinstance(v, str):
                out.append(v)
        if b.get("type") == "collapse" and include_collapse:
            out.append(texts(b["blocks"]))
    return "\n".join(out)


# ── 보호 목록 (빌더와 같은 정본) ───────────────────────────────────────────────
CITED = [
    "행동에는 **용량**이 있습니다", "여섯 칸을 모두 지나", "거부권",
    "‘다음 달’은 언제부터 언제까지입니까?", "‘이탈’은 무엇입니까", "고객 한 명이 한 줄입니까",
    "여섯 질문", "기계학습을 쓰지 않기로 결정하는 법", "가장 먼저 배워야 할 것",
    # 3절이 문면 그대로 인용한다(리더 R1: "당신 게이트에 등재하는 것은 환영").
    "“다음 달에 이탈할 고객을 예측해 주세요”",
]
REVIEW = [
    "첫 갈림길에서 멈출 줄 알았느냐", "규칙이 마흔 개면요", "데이터가 몇 건입니까", "묻지 않았습니다",
    "all()", "통과한 칸: 6 / 7",
    "파랑 계열은 다른 도구로", "주황은 조건이 비었음", "빨강은 거부권이 막음", "초록은 진행",
    "문장으로 받아 적을 수 있습니까", "새 사례의 결과입니까", "그 결과가 반복해서 기록됩니까",
    "예측이 실제 행동을 바꿉니까", "틀렸을 때 찾아내고 되돌릴 수 있습니까", "그 데이터를 쓸 권한이 있습니까",
    "갈림길", "조건", "거부권",
]
UPSTREAM = [
    ("1절의 두 단계 질문(기준이 확정돼 있는가, 정답이 데이터에 남는가)", "**두 단계 질문**으로 정리됩니다"),
    ("1절의 두 단계 질문에는 없던 것이자", "**두 단계 질문**으로 정리됩니다"),
    ("1절의 “5만 원 이상 무료 배송”", "5만 원 이상이면 무료 배송"),
    ("1절의 스팸 필터는 규칙으로 못 풀었잖습니까", "규칙 마흔 개로도 잡히지 않던 스팸 메일"),
    ("1절의 “정답이 데이터에 남는가”", "맞혀야 할 정답이 데이터에 언젠가 남나요?"),
    ("색은 1절과 같습니다 — 파랑은 사람이 쓴 판단 기준, 붉은색은 학습이 만들어 낸 것",
     "파란 상자는 사람이 쓴 판단 기준**, **붉은 상자는 학습이 만들어 낸 것"),
    ("기계학습을 배우는 사람이 가장 먼저 배워야 할 것은, 기계학습을 쓰지 않기로 결정하는 법",
     "기계학습을 배우는 사람이 가장 먼저 배워야 할 것은, 기계학습을 쓰지 않기로 결정하는 법"),
]
BANNED = ("세 번째 질문", "1절 마지막에서 예고", "세 질문으로 닫", "1절의 세 질문")

# 보고서에 쓰는 높이 — index.json 과 어긋나면 FAIL(§5-4 5).
REPORTED_HEIGHTS = {
    "rule-vs-model-policy-change": 692,
    "ml-readiness-gate": 615,
    "problem-routing-evidence-matrix": 586,
    "ml-role-router": 606,
    "question-shapes-evidence": 494,
}

# 접기별 존재 이유 선언 — 셋 중 하나여야 하고, 이 표에 없는 접기는 FAIL.
COLLAPSE_REASONS = {
    "(더 보기) 그러면 원인은 무엇으로 압니까 — 세 질문이 각각 요구하는 데이터와 확인 방법": "곁가지 깊이",
    "(더 보기) 한 시스템 안에서 규칙·기계학습·LLM이 자리를 나눠 맡습니다 — 문의 5건이 지나는 경로": "곁가지 깊이",
}
VALID_REASONS = {"참조 데이터", "곁가지 깊이", "절 잇기"}

# §5-6 제목 계약: "여는 이유가 직전 주 흐름에서 이미 만들어져 있어야" 한다.
# R1 검증이 지적한 대로, 여는 이유를 만드는 문단은 지금까지 **기능으로 보호되지 않았다**
# (흔한 낱말의 개수로만 걸렸고, 문단을 한 줄로 바꿔치기하면 통과했다).
# 접기마다 **주 흐름에 반드시 살아 있어야 할 문면**을 계약으로 못 박는다.
COLLAPSE_OPENERS = {
    "(더 보기) 그러면 원인은 무엇으로 압니까 — 세 질문이 각각 요구하는 데이터와 확인 방법": [
        # 어음을 끊는 자리(承② 도입) — 접기가 이 어음을 갚는다
        "아니라면 예측이 아니라 다른 설계로 갑니다",
        # 세 갈래를 세우는 자리 — 접기 화면의 세 열이 이것이다
        "데이터로 답하는 질문은 세 종류입니다",
        # 직전 문단(오해 부수기) — 접기 제목과 접기 본문이 문면으로 되부른다
        "예측을 잘하면 원인도 아는 것 아닙니까",
        "모델이 붙잡은 것은 **함께 움직이는 값들**이지 원인이 아닙니다",
    ],
    "(더 보기) 한 시스템 안에서 규칙·기계학습·LLM이 자리를 나눠 맡습니다 — 문의 5건이 지나는 경로": [
        "여기까지 여섯 질문은 요청 하나에 결론 하나를 냈습니다",
        "실제로 돌아가는 시스템도 규칙이냐 기계학습이냐 둘 중 하나로 만들어질까요",
    ],
}

# 접기 안에서 지워지면 그 접기의 존재 이유가 무너지는 문면.
COLLAPSE_REQUIRED = {
    "(더 보기) 그러면 원인은 무엇으로 압니까 — 세 질문이 각각 요구하는 데이터와 확인 방법": [
        "방금 부순 오해",                      # 주 흐름을 되부르는 고리
        "다른 열로 **옮겨 가는** 것이고",        # 후행 해설 블록의 논지
    ],
    "(더 보기) 한 시스템 안에서 규칙·기계학습·LLM이 자리를 나눠 맡습니다 — 문의 5건이 지나는 경로": [
        "규칙은 기계학습보다 **앞에** 있고 **위에** 있습니다",
        "경로를 고르는 자리",
    ],
}

FREQ_ROOTS = ["대개", "보통", "가장", "상당수", "흔", "자주", "대부분", "거의", "종종"]
FREQ_ALLOW = [  # 판정 근거를 notes 에 남긴 예외 (§I 4항 규율)
    "가장 유리한 가정", "거의 같아 보이고", "가장 먼저 배워야 할 것",
    "사례가 거의 없는 치명적 사고",
]


# ── 앵커 등장 횟수 하한 (돌연변이 시험이 드러낸 사각 대응) ────────────────────
# 존재 검사만 하면 같은 앵커가 N회 나오는 동안 N-1회까지 지워도 통과한다.
# 실측(mutate02.py 1차): 앵커 피복률 92.2%, 미피복 4건이 전부 다회 등장 문자열이었다.
# 아래 값은 승인된 p3 본문에서 뽑은 것이며 **줄어들면 FAIL**(늘어나는 것은 허용).
MAIN_MIN_COUNTS = {
    "행동에는 **용량**이 있습니다": 1, "여섯 칸을 모두 지나": 2, "거부권": 11,
    "‘다음 달’은 언제부터 언제까지입니까?": 1, "‘이탈’은 무엇입니까": 1,
    "고객 한 명이 한 줄입니까": 1, "여섯 질문": 8,
    "기계학습을 쓰지 않기로 결정하는 법": 1, "가장 먼저 배워야 할 것": 1,
    "첫 갈림길에서 멈출 줄 알았느냐": 1, "규칙이 마흔 개면요": 1, "데이터가 몇 건입니까": 1,
    "묻지 않았습니다": 1, "all()": 2, "통과한 칸: 6 / 7": 1,
    "파랑 계열은 다른 도구로": 1, "주황은 조건이 비었음": 1, "빨강은 거부권이 막음": 1,
    "초록은 진행": 1, "문장으로 받아 적을 수 있습니까": 1, "새 사례의 결과입니까": 1,
    "그 결과가 반복해서 기록됩니까": 1, "예측이 실제 행동을 바꿉니까": 1,
    "틀렸을 때 찾아내고 되돌릴 수 있습니까": 1, "그 데이터를 쓸 권한이 있습니까": 2,
    "갈림길": 15, "조건": 13, "“다음 달에 이탈할 고객을 예측해 주세요”": 1,
    # 오해 격파는 질문과 반박이 한 몸이다 — 반박만 뒤집는 변조를 막는다
    "원인도 아는 것 아닙니까?”** 아닙니다": 1,
    # R1 [경]1 — 접기 여는 이유 문단(주 흐름 신설분)을 문면으로 고정한다
    "실제로 돌아가는 시스템도 규칙이냐 기계학습이냐 둘 중 하나로 만들어질까요": 1,
}
ALL_MIN_COUNTS = {   # 접기 안 포함 — 그림 사실 서술
    "0.12": 2, "0.48": 1, "0.81": 1, "0.27": 1, "경계 0.35": 2, "0.70": 3,
    # R1 [경] 보강 — 결론 문단의 세 문장이 각각 지워져도 걸리게 한다
    "자동 응답을 줄이고 싶을 때 손대는 것은 모델이 아닙니다": 1,
    "점수 없음 — 건너뜀": 1, "자동 응답": 4, "LLM이 초안": 1, "사람 상담": 2, "LLM 초안": 2,
    # question-shapes-evidence 의 두 결정 행 — 이 접기의 존재 이유가 걸린 인용이다
    "‘이미 일어난 일의 기록’": 1, "‘비교 집단이 있는 기록’": 1, "‘결과가 붙은 과거 사례’": 1,
    "‘집계가 원장과 맞는가’": 1, "‘두 집단이 공정하게 갈렸는가’": 1,
    "‘학습에 쓰지 않은 사례에서 맞는가’": 1,
}

# visual.body_md 의 따옴표 인용은 그 자산 화면에 실재해야 한다(§6-2 #3).
# 예외 = 화면이 아니라 **본문**을 인용한 자리, 그리고 검수를 통과한 기존 의역 2건.
QUOTE_EXCEPTIONS = {
    "지난달 매출이 왜 줄었는지",      # 본문(재무 팀 요청 문장) 인용
    "예측을 잘하면 원인도 아는가",    # 본문(承②가 부순 오해) 인용
    "사례가 쌓이는 것", "결과가 기록되는 것",   # 게이트 두 ③ 칸의 의역(p2 검수 통과분)
}


def main(path=None):
    global FAILS
    FAILS = []
    doc = load(path)
    flow = doc["body"]["flow"]
    idx = {i["id"]: i for i in json.load(open(INDEX, encoding="utf-8"))["items"]}
    ALL = texts(flow)
    MAIN = "\n".join(b.get("body_md", "") or "" for b in flow)   # collapse 제외

    # ── J. 절 정체성 ────────────────────────────────────────────────────────
    if doc["id"] != "when-ml-is-needed" or doc["title"] != "이 문제에 기계학습이 필요한가":
        fail("J", "id/title 변경")
    if doc.get("binds_cells") != ["ml-01-01-policy-rule", "ml-01-01-readiness-gate"]:
        fail("J", "binds_cells 변경")
    for k in ("body_md", "media", "summary", "code_illustration"):
        if k in doc.get("body", {}):
            fail("A", f"flow 밖 `{k}` 공존")

    # ── C. index.json 불변식 ────────────────────────────────────────────────
    items = json.load(open(INDEX, encoding="utf-8"))["items"]
    if len(items) != 35:
        fail("C", f"index.json items {len(items)} ≠ 35")
    if {i["type"] for i in items} != {"interactive"}:
        fail("C", "index.json 에 interactive 아닌 항목")

    # ── A/B/F. 블록 순회 ────────────────────────────────────────────────────
    placed = []

    def walk(blocks, depth, where):
        for i, b in enumerate(blocks):
            t = b.get("type")
            if t not in ("text", "visual", "formula", "code", "collapse"):
                fail("A", f"{where}[{i}] 알 수 없는 type={t}")
                continue
            if t in ("text", "visual") and not (b.get("body_md") or "").strip():
                fail("A", f"{where}[{i}] {t}.body_md 비어 있음")
            if t == "visual":
                placed.append(b["viz"])
                if b["viz"] not in idx:
                    fail("C", f"{where}[{i}] viz `{b['viz']}` 가 index.json 에 없음")
                cap = (b.get("caption") or "").strip()
                if not cap:
                    fail("B", f"{where}[{i}] viz `{b['viz']}` caption 이 비었거나 없음")
            if t == "collapse":
                if depth >= 1:
                    fail("F", f"{where}[{i}] 접기 중첩 깊이 2")
                title = b.get("title", "")
                if COLLAPSE_REASONS.get(title) not in VALID_REASONS:
                    fail("F", f"존재 이유가 선언되지 않은 접기: `{title}`")
                raw = len(texts(b["blocks"]))
                kids = b["blocks"]
                has_rich = any(x.get("type") in ("visual", "code") for x in kids)
                if raw < 300 and not has_rich:
                    fail("F", f"접기 `{title}` raw {raw}자 < 300 이고 시각자료·코드도 없음")
                if not kids:
                    fail("F", f"접기 `{title}` 내용 없음")
                # R1 [경]2 — 접기 안 [시각→설명] 단위. 이 장에서 이번에 처음 만든 구조라 계약이 없었다.
                # 단언 13 은 접기 안에서도 유효하다: 그림만 남은 접기가 조용히 생기지 않게 못 박는다.
                if any(x.get("type") == "visual" for x in kids):
                    if kids[-1].get("type") == "visual":
                        fail("F", f"접기 `{title}` 가 시각자료로 끝남 — 해설이 뒤에 와야 합니다")
                    if not any(x.get("type") == "text" for x in kids):
                        fail("F", f"접기 `{title}` 에 산문 블록이 없음(그림만 남은 접기)")
                    for x in kids:
                        if x.get("type") == "visual" and len(x.get("body_md", "")) < 200:
                            fail("F", f"접기 `{title}` 의 `{x.get('viz')}` 해설이 "
                                      f"{len(x.get('body_md',''))}자 — [시각→설명] 단위 미달")
                for need in COLLAPSE_REQUIRED.get(title, []):
                    if need not in texts(kids):
                        fail("F", f"접기 `{title}` 의 필수 문면 소실: {need}")
                walk(kids, depth + 1, f"{where}[{i}].blocks")

    walk(flow, 0, "flow")

    # 배치 자산 = 이 절 소유 6건 중 5건. adoption-value-map 은 의도적 미배치(notes-02 §3).
    want = {"rule-vs-model-policy-change", "ml-readiness-gate", "problem-routing-evidence-matrix",
            "ml-role-router", "question-shapes-evidence"}
    if set(placed) != want:
        fail("C", f"배치 자산 불일치: {sorted(set(placed))}")

    # F(계속). 접기마다 "여는 이유"를 만드는 주 흐름 문면이 살아 있는가.
    titles = [b["title"] for b in flow if b.get("type") == "collapse"]
    for title, needs in COLLAPSE_OPENERS.items():
        if title not in titles:
            fail("F", f"여는 이유 계약이 걸린 접기가 사라짐: `{title}`")
            continue
        for need in needs:
            if need not in MAIN:
                fail("F", f"접기 `{title[:22]}…` 의 여는 이유가 주 흐름에서 사라짐: {need}")

    # ── D. 주 흐름 앵커 ─────────────────────────────────────────────────────
    for a in CITED:
        if a not in MAIN:
            fail("D", f"하류 인용 앵커 소실(주 흐름): {a}")
    for a in REVIEW:
        if a not in MAIN:
            fail("D", f"검수 보호 문면 소실(주 흐름): {a}")
    for a, n in MAIN_MIN_COUNTS.items():
        got = MAIN.count(a)
        if got < n:
            fail("D", f"앵커 등장 횟수 감소(주 흐름): `{a}` {n} → {got}")
    for a, n in ALL_MIN_COUNTS.items():
        got = ALL.count(a)
        if got < n:
            fail("H", f"그림 사실 서술 감소: `{a}` {n} → {got}")

    # ── E. 상류(1절) 대조 ───────────────────────────────────────────────────
    # 1절은 두 판본이 동시에 존재한다(병합 예정 스테이징 / 이미 병합된 concept.json).
    # 어느 쪽이 먼저 나가더라도 2절 인용이 서야 하므로 **둘 다** 확인한다.
    sources = {"스테이징": texts(json.load(open(SEC01, encoding="utf-8"))["body"]["flow"])}
    cj = json.load(open(CONCEPT, encoding="utf-8"))
    for sec in cj["sections"]:
        if sec["id"] == "what-is-machine-learning":
            sources["concept.json"] = texts(sec["body"]["flow"])
    for mine, theirs in UPSTREAM:
        if mine not in ALL:
            fail("E", f"2절에 없음: {mine}")
            continue
        for nm, src in sources.items():
            if theirs not in src:
                fail("E", f"1절({nm}) 문면에 원문 없음: 2절 `{mine}` → 1절 `{theirs}`")
    for b in BANNED:
        if b in ALL:
            fail("E", f"1절에 없는 예고를 부름: `{b}`")

    # ── G. 상태 라벨 ↔ 자산 버튼 ────────────────────────────────────────────
    BUTTONS = {
        "rule-vs-model-policy-change": None,   # 아래에서 HTML 파싱
        "problem-routing-evidence-matrix": None,
        "ml-role-router": None,
    }
    for vid in BUTTONS:
        html = open(os.path.join(VIZDIR, vid + ".html"), encoding="utf-8").read()
        BUTTONS[vid] = html

    def labels_of(block):
        return re.findall(r"\*\*\[([^\]]+)\]\*\*", block["body_md"])

    def find_visual(vid, blocks):
        for b in blocks:
            if b.get("type") == "visual" and b["viz"] == vid:
                return b
            if b.get("type") == "collapse":
                r = find_visual(vid, b["blocks"])
                if r:
                    return r
        return None

    # 버튼 라벨 정본 — 자산 소스에서 **버튼을 만드는 배열**만 뽑는다.
    # (HTML 전체 substring 검사는 약하다: 따옴표를 벗겨도 통과해 버린다 — 회귀 ⑨가 잡았다.)
    BTN_SRC = {
        "rule-vs-model-policy-change": r"label\s*:\s*'([^']+)'",
        "problem-routing-evidence-matrix": r"\{ko\s*:\s*'([^']+)'\s*,\s*en\s*:",
        "ml-role-router": r"\{ko\s*:\s*'([^']+)'\s*,\s*en\s*:",
    }
    for vid, html in BUTTONS.items():
        blk = find_visual(vid, flow)
        if not blk:
            fail("G", f"{vid} 블록을 찾지 못함")
            continue
        btns = set(re.findall(BTN_SRC[vid], html))
        if not btns:
            fail("G", f"{vid}: 자산에서 버튼 라벨을 뽑지 못함(소스 구조 변경?)")
        for lab in labels_of(blk):
            if lab not in btns:
                fail("G", f"{vid}: 본문 상태 라벨 `{lab}` 이 버튼 라벨 집합에 없음 {sorted(btns)}")

    # question-shapes-evidence 는 상태 없음 — 라벨을 쓰면 안 된다
    qs = find_visual("question-shapes-evidence", flow)
    if qs and labels_of(qs):
        fail("G", "question-shapes-evidence 는 상태 버튼이 없는데 **[라벨]** 을 씀")

    # ── H. 본문이 그림에 대해 주장하는 사실 (자산 fixture 재계산) ───────────
    rr = open(os.path.join(VIZDIR, "ml-role-router.html"), encoding="utf-8").read()
    vm = json.loads(re.search(
        r'<script type="application/json" id="viz-math">(.*?)</script>', rr, re.S).group(1))
    fx = vm["fixture"]
    risk, veto, faq, lo, hi = fx["risk"], fx["veto"], fx["faq"], fx["lo"], fx["hi"]
    route = [2 if (veto[i] == 1 or risk[i] >= hi) else (0 if (risk[i] < lo and faq[i] == 1) else 1)
             for i in range(5)]
    assert route == [0, 1, 2, 2, 1], route          # 손검산: FAQ · LLM · 사람 · 사람 · LLM
    blk = find_visual("ml-role-router", flow)
    if blk:
        body = blk["body_md"]
        # 본문이 인용한 숫자는 화면에 실제로 뜨는 값이어야 한다(§6-2 #3·#4).
        # 값 인용은 **상태 문단 단위**로 본다. 절 전체에서 문자열이 하나라도 있으면 통과시키면,
        # 다른 문장이 우연히 같은 숫자를 갖고 있을 때 오인용이 숨는다(R1 회귀 ⑦이 이렇게 새 나갔다).
        tickets = re.findall(r"\{ko\s*:\s*'([^']+)'\s*,\s*en\s*:", rr)
        paras = {}
        for para in body.split("\n\n"):
            m2 = re.match(r"\*\*\[([^\]]+)\]\*\*", para.strip())
            if m2:
                paras[m2.group(1)] = para
        for i, lab in enumerate(tickets):
            if lab not in paras:
                fail("H", f"ml-role-router 상태 `{lab}` 문단이 본문에 없음")
                continue
            para = paras[lab]
            if veto[i] == 1:
                if "점수 없음" not in para:
                    fail("H", f"거부권 문의 `{lab}` 문단이 화면의 ‘점수 없음 — 건너뜀’을 말하지 않음")
                if re.search(r"0\.\d\d", para):
                    fail("H", f"거부권 문의 `{lab}` 문단이 화면에 없는 점수를 인용")
            else:
                want = f"{risk[i]:.2f}"
                if want not in para:
                    fail("H", f"상태 `{lab}` 문단에 위험 {want} 가 없음 — "
                              f"인용된 값: {re.findall(r'0[.]dd'.replace('dd', chr(92)+'d'+chr(92)+'d'), para)}")
                for other in re.findall(r"위험 (0\.\d\d)", para):
                    if other != want:
                        fail("H", f"상태 `{lab}` 문단이 위험 {other} 를 인용 — 화면 값은 {want}")
        if f"{lo}" != "0.35" or f"{hi}" != "0.7":
            fail("H", f"경계 fixture 변경: lo={lo} hi={hi}")
        for s in ("경계 0.35", "0.70"):
            if s not in body:
                fail("H", f"본문에 경계 서술 `{s}` 없음")
        # 4번 문의는 점수가 화면에 뜨지 않는다 — 그 값(0.95)을 인용하면 안 된다.
        if str(risk[3]) in body:
            fail("H", f"화면에 뜨지 않는 fixture 값 {risk[3]} 을 본문이 인용")
        if "‘점수 없음 — 건너뜀’" in body and "점수 없음 — 건너뜀" not in rr:
            fail("H", "‘점수 없음 — 건너뜀’ 이 자산에 없음")
        # 도착지 주장
        for i, dest_word in [(0, "자동 응답"), (1, "LLM이 초안"), (2, "사람 상담"), (4, "LLM 초안")]:
            if route[i] != {0: 0, 1: 1, 2: 2, 4: 1}[i]:
                fail("H", f"경로 재계산 불일치 i={i}")
            if dest_word not in body:
                fail("H", f"본문에 도착지 서술 `{dest_word}` 없음")
    # question-shapes-evidence — 본문이 따옴표로 옮긴 칸 문자열이 화면에 실재하는가
    qh = open(os.path.join(VIZDIR, "question-shapes-evidence.html"), encoding="utf-8").read()
    # 카드 한 칸이 두 줄로 쪼개져 있다(`['두 집단이 공정하게','갈렸는가']`).
    # 학습자가 화면에서 읽는 것은 이어 붙인 한 문장이므로 그 형태로도 대조한다.
    qh_screen = qh.replace("','", " ")
    if qs:
        for s in re.findall(r"‘([^’]+)’", qs["body_md"]):
            if s not in qh and s not in qh_screen:
                fail("H", f"question-shapes-evidence: 본문이 인용한 `{s}` 이 자산에 없음")
        for s in ("질문", "필요한 데이터", "나오는 답", "무엇으로 확인하나"):
            if s not in qh:
                fail("H", f"question-shapes-evidence 행 이름 `{s}` 없음")

    # 모든 visual 의 따옴표 인용 ↔ 자산 화면 대조
    def all_visuals(bs):
        for b in bs:
            if b.get("type") == "visual":
                yield b
            if b.get("type") == "collapse":
                yield from all_visuals(b["blocks"])

    for b in all_visuals(flow):
        h = open(os.path.join(VIZDIR, b["viz"] + ".html"), encoding="utf-8").read()
        hs = h.replace("','", " ")          # 두 줄로 쪼갠 카드 한 칸
        for q in re.findall(r"[‘“]([^’”]{2,})[’”]", b["body_md"]):
            if q in QUOTE_EXCEPTIONS:
                continue
            if q not in h and q not in hs:
                fail("H", f"{b['viz']}: 본문이 따옴표로 인용한 `{q}` 이 화면에 없음")

    # ── K. 인과 주장의 **방향** (R1 치명의 축) ──────────────────────────────
    # H축은 인용된 *값*과 route 동등성만 봤다. "경계를 올리면 자동 응답이 준다" 같은
    # **방향** 주장은 값이 전부 맞아도 참일 수 없는데, 그것을 보는 눈이 없었다.
    # 여기서는 방향을 **자산 함수에서 다시 유도**하고, 그 부호로 금지 문면을 생성한다.
    # 자산의 route() 부호가 바뀌면 금지 문면도 함께 뒤집힌다(하드코딩이 아니다).
    def _routes(lo_, hi_):
        return [2 if (veto[i] == 1 or risk[i] >= hi_) else
                (0 if (risk[i] < lo_ and faq[i] == 1) else 1) for i in range(5)]

    sweep = [round(x * 0.01, 2) for x in range(1, 100)]
    autos = [_routes(l, hi).count(0) for l in sweep]
    non_decreasing = all(a <= b for a, b in zip(autos, autos[1:])) and autos[0] < autos[-1]
    non_increasing = all(a >= b for a, b in zip(autos, autos[1:])) and autos[0] > autos[-1]
    if not (non_decreasing or non_increasing):
        fail("K", f"자동 응답 수가 경계(lo)에 대해 단조가 아님: {sorted(set(autos))}")
    # 손검산: 경계를 올리면 자동 응답이 늘거나 같고, 내리면 줄거나 같다.
    assert _routes(0.12, hi).count(0) == 0 and _routes(0.35, hi).count(0) == 1

    blk = find_visual("ml-role-router", flow)
    if blk:
        body = blk["body_md"]
        # (1) 문면이 주장하는 구체 반사실을 재계산한다
        if "경계를 0.12까지 내리면" in body:
            if _routes(0.12, hi).count(0) != 0:
                fail("K", "본문 주장(경계 0.12 → 자동 응답 0건)이 재계산과 불일치")
        else:
            fail("K", "경계를 내리는 방향의 검산 가능한 주장이 본문에 없음")
        if "조이는 방향은 **경계를 내리는 쪽**입니다" not in body:
            fail("K", "손잡이의 방향 진술이 본문에 없음 — 방향은 명시돼야 합니다")
        if "경계를 아무리 올려도 자동 응답은 한 건 그대로" in body:
            ups = {_routes(l, hi).count(0) for l in sweep if l >= 0.35}
            if ups != {1}:
                fail("K", f"본문 주장(경계 상향 → 자동 응답 1건 유지)이 재계산과 불일치: {ups}")
        # (2) 자동 응답이 아닌 넷의 사유 분해 — 본문이 `둘/하나/하나`로 나눈다
        r0 = _routes(lo, hi)
        by_veto = sum(1 for i in range(5) if r0[i] != 0 and veto[i] == 1)
        by_hi = sum(1 for i in range(5) if r0[i] != 0 and veto[i] == 0 and risk[i] >= hi)
        by_faq = sum(1 for i in range(5) if r0[i] != 0 and veto[i] == 0
                     and risk[i] < hi and faq[i] == 0)
        if (by_faq, by_hi, by_veto) != (2, 1, 1):
            fail("K", f"자동 응답 제외 사유 분해 불일치: FAQ {by_faq} · 경계 {by_hi} · 거부권 {by_veto}")
        if "둘은 FAQ 근거가 없고" not in body or "하나는 규칙 거부권에 걸립니다" not in body:
            fail("K", "제외 사유 분해(둘/하나/하나) 서술이 본문에 없음")
        # (3) 부호에서 **생성한** 금지 문면 — 방향이 뒤집힌 문장을 잡는다
        # 한국어 활용형 주의 — `올립니다`는 올+립이라 "올리"로는 안 잡힌다(R1 라운드 자기 버그).
        UP = r"(?:올(?:리|려|립|린)|높(?:이|여|입|인))"
        DOWN = r"(?:내(?:리|려|립|린)|낮(?:추|춰|춥|춘))"
        LESS = r"(?:줄(?:이|여|입|인|어)|좁(?:히|혀|힙))"
        MORE = r"(?:늘(?:리|려|립|린|어)|넓(?:히|혀|힙|어))"
        KNOB = r"(?:경계|숫자|임계|문턱)"
        if non_decreasing:
            banned = [
                (rf"자동\s*응답[^.]{{0,60}}?{LESS}[^.]{{0,90}}?{KNOB}[^.]{{0,25}}?{UP}",
                 "자동 응답을 줄이려면 경계를 올린다 — 화면과 반대"),
                (rf"자동\s*응답[^.]{{0,60}}?{MORE}[^.]{{0,90}}?{KNOB}[^.]{{0,25}}?{DOWN}",
                 "자동 응답을 늘리려면 경계를 내린다 — 화면과 반대"),
                (rf"{KNOB}[^.]{{0,25}}?{UP}[^.]{{0,60}}?자동\s*응답[^.]{{0,30}}?{LESS}",
                 "경계를 올리면 자동 응답이 준다 — 화면과 반대"),
                (rf"{KNOB}[^.]{{0,25}}?{DOWN}[^.]{{0,60}}?자동\s*응답[^.]{{0,30}}?{MORE}",
                 "경계를 내리면 자동 응답이 는다 — 화면과 반대"),
            ]
        elif non_increasing:
            # 자산 함수의 부호가 뒤집히면 금지 문면도 함께 뒤집힌다(하드코딩이 아님을 보이는 가지).
            banned = [
                (rf"자동\s*응답[^.]{{0,60}}?{LESS}[^.]{{0,90}}?{KNOB}[^.]{{0,25}}?{DOWN}",
                 "자동 응답을 줄이려면 경계를 내린다 — 화면과 반대"),
                (rf"자동\s*응답[^.]{{0,60}}?{MORE}[^.]{{0,90}}?{KNOB}[^.]{{0,25}}?{UP}",
                 "자동 응답을 늘리려면 경계를 올린다 — 화면과 반대"),
            ]
        else:
            banned = []
        for rx, why in banned:
            for scope_name, scope in (("접기 해설", body), ("절 전체", ALL)):
                m = re.search(rx, scope)
                if m:
                    fail("K", f"인과 방향 뒤집힘({scope_name}): {why} — "
                              f"…{m.group(0)[:70]}…")

    # ── I. 무출처 빈도·최상급 어근 ──────────────────────────────────────────
    scan = ALL
    # 어근 오탐 제거: `마흔`(수사)에 `흔`이 들어 있다. 어근 단독 검사의 알려진 잡음만 벗긴다.
    scan = scan.replace("마흔", "40")
    for allow in FREQ_ALLOW:
        scan = scan.replace(allow, "")
    for r in FREQ_ROOTS:
        if r in scan:
            ctx = scan[max(0, scan.find(r) - 22): scan.find(r) + 22].replace("\n", " ")
            fail("I", f"빈도·최상급 어근 `{r}` — …{ctx}…")

    # ── J. 보고 높이 ↔ index.json ───────────────────────────────────────────
    for vid, rep in REPORTED_HEIGHTS.items():
        act = idx.get(vid, {}).get("sandbox", {}).get("max_height_px")
        if act != rep:
            fail("J", f"{vid}: 보고 {rep} ≠ index.json {act}")

    return FAILS


if __name__ == "__main__":
    fs = main(sys.argv[1] if len(sys.argv) > 1 else None)
    if fs:
        print(f"FAIL {len(fs)}건")
        for f in fs:
            print("  " + f)
        raise SystemExit(1)
    print("게이트 PASS — A~K 전 축 통과")

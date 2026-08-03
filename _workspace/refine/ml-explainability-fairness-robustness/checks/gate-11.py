#!/usr/bin/env python3
"""ML 15장 라운드 3 게이트 — 11절 `case-rag-answer-risk` (content-refinement §4 · §6).

실행:
    python3 checks/gate-11.py             # 현재본 검사 (통과 시 exit 0)
    python3 checks/gate-11.py --regress   # 회귀 방향(기각본=fail, 값 변조=fail, 현재본=pass)

앵커는 **편집 전에** 만들었습니다. 이 절은 15장의 마지막 절이라 하류 절이 없으므로,
CITED_BY_UPSTREAM에는 7·8절이 이 절에 넘긴 약속(문서 검색이 맡는 세 점수, 근거 부족 시
보류, 하네스가 RAG에서 막는 실패)을 앵커로 두었습니다. REVIEW_FIXES는 notes.md
"되돌리지 말 것"과 BRIEF 보존 목록에서 뽑았습니다. 앵커는 main flow 안에서 **유일 등장**
해야 합니다 — 짧은 일반 토큰을 앵커로 쓰면 의미를 지는 문장을 지워도 다른 위치의 같은
토큰이 남아 게이트가 뚫립니다.
"""
import copy
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SECTIONS = os.path.join(ROOT, "sections")
STAGING = os.path.join(ROOT, "staging")
LESSON = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/explainability-fairness-robustness"
VIZ = os.path.join(LESSON, "visualizations")

STEM = "11-case-rag-answer-risk"
SID = "case-rag-answer-risk"
VIZ_IDS = ["%s-v%d" % (SID, n) for n in (1, 2, 3, 4)]
# v3은 경로 C(mplsvg) 단일 상태 자산이라 상태 버튼이 없습니다.
STATE_LABELS = {
    SID + "-v1": ["자동 답변", "색인 낡음", "근거 없음", "권한 위반"],
    SID + "-v2": ["전부 뒷받침", "인용만 만점", "통과했지만 위험"],
    SID + "-v3": [],
    SID + "-v4": ["문서·권한 갱신", "임베딩 모델 교체", "reranker 교체", "프롬프트 변경",
                  "보류 정책 변경"],
}

# ---------------------------------------------------------------- 앵커

CITED_BY_UPSTREAM = [
    # 15.7을 되짚는 링크 문구 자체 — 15.8에서 실제로 삭제 사고가 났던 계열입니다.
    "앞 절이 세운 대로",
    # 15.7 표 "| 문서 검색 | 질문 유형·검색 품질·답변 위험 점수 | 검색기·LLM·전문가 |"
    "검색(retrieval, 질문에 맞는 문서를 찾아오는 단계)이 쓸 만했는지 점수를 매기고",
    "근거가 부족하면 해당 업무의 전문가에게 넘어갑니다",
    # 15.7 "사내 문서 검색에서는 근거가 충분한지 보고 자동 답변을 보류할 수 있어야 합니다"
    "이 셋 중 하나라도 답할 수 없으면 답변을 보류합니다",
    # 15.8 "이어지는 세 사례는 이 하네스가 ... RAG에서 각각 어떤 실패를 막는지 보여 줍니다"
    "앞 절의 하네스가 요구한 구성요소 목록서",
]

REVIEW_FIXES = [
    # 종장 논지 — BRIEF "되돌리지 말 것"
    "생성 도구가 아무리 그럴듯한 문장과 확신에 찬 요약을 내놓아도",
    "증거를 대신하지도 사람의 서명을 대신하지도 책임 있는 결정을 대신하지도 않습니다",
    # 실행 경계 — SHAP/Fairlearn 미설치와 같은 성격
    "임베딩 모델·검색기·재정렬기·언어모델을 한 번도 호출하지 않고",
    "교육용 감사 fixture",
    # baseline부터 유지된 금지 경계
    "근거 없이 규정을 단정하거나, 권한을 우회하거나, 계약 승인을 자동으로 처리하는 일",
    # 규정 변경과 snapshot·평가 버전
    "규정이 바뀌면 어제의 정답이 오늘은 틀린 답이 되기",
    # citation 존재 ≠ 사실성
    "인용 표시를 붙이는 것은 생성기가 하는 일",
    # 권한 판단의 반대 방향 — 삭제되면 접근 권한이 "더 세게 막을수록 좋은 것"으로만 남습니다.
    "권한 필터를 세게 잡을수록 좋다는 뜻은 아닙니다",
    # 3건이 과잉 차단 지표로 오독되지 않게, 두 실패를 가르는 문장 자체를 앵커로 둡니다.
    "앞쪽을 제대로 막은 건수이지 과도하게 막은 건수가 아닙니다",
    "한 부서만 유독 막히고 있지는 않은지 봅니다",
    # prompt injection 격리 + tool allowlist
    "프롬프트 주입(prompt injection)",
    "검색 결과는 지시문이 아니라 외부 데이터로 격리하고",
]

# 본문 낱말이 자산·셀 정본과 어긋나면 실패합니다(결함 ②).
TERM_LOCK = [
    ("근거 충실성", "인용 커버리지"),
    ("인용률", "인용 비율"),
    ("답변 보류", "답변 거절"),
    ("접근 권한 목록", "접근제어목록"),
    ("색인", "인덱스"),
    ("재정렬기", "리랭커"),
    ("관문", "게이트"),
    ("불변식", "고정 조건"),
    ("교육용 감사 fixture", "합성 데이터셋"),
    ("자동 답변", "자동응답"),
]

# 본문이 인용하는 문자열은 반드시 해당 자산 화면에 있어야 합니다(결함 ②③).
CITED_VALUES = {
    SID + "-v1": ["권한 필터", "색인 나이", "요청 행동", "근거 순위", "근거 충실성",
                  "판정 안 함", "q_005", "q_000", "q_010", "q_025",
                  "4 / 4 = 1.000", "6 / 6 = 1.000", "1 / 3 = 0.333", "2 / 3 = 0.667"],
    SID + "-v2": ["인용률", "근거 충실성", "q_005", "q_016", "q_030",
                  "4 / 4 = 1.000", "2 / 3 = 0.667", "5 / 6 = 0.833", "1.000"],
    SID + "-v3": ["recall@5", "bm25", "dense", "dense_rerank",
                  "0.517", "0.817", "0.883", "0.946", "0.783", "0.163"],
    SID + "-v4": ["제공자 모델", "프롬프트", "도구 스키마", "문서 snapshot", "권한 snapshot",
                  "임베딩 모델", "벡터 색인", "재정렬기", "라우터·위험 ML", "평가 질문 세트",
                  "보류 정책", "RAG 추가", "15.8 guardrail_policy",
                  "다시 측정", "그대로 유효", "recall@5 bm25 0.517", "자동 답변 24 / 60",
                  "자동 답변 중 위험 4건", "임곗값 보류 15건 · 불변식 21건"],
}

# 자산 화면의 판정과 본문 상태 문단의 판정이 뒤집히면 실패합니다(결함 ①).
# (검증자 지적: 소수·문자열 대조만으로는 "보류"를 "자동 답변"으로 바꿔도 잡히지 않았습니다)
POLARITY = [
    (SID + "-v1", "자동 답변", ["모두 통과합니다"], ["보류"]),
    (SID + "-v1", "색인 낡음", ["막히고"], ["자동 답변으로 나갑니다"]),
    (SID + "-v1", "근거 없음", ["밖입니다"], ["자동 답변으로 나갑니다"]),
    (SID + "-v1", "권한 위반", ["막힙니다"], ["자동 답변으로 나갑니다"]),
    (SID + "-v2", "전부 뒷받침", ["자동 답변이 열립니다"], ["보류"]),
    (SID + "-v2", "인용만 만점", ["보류됩니다"], ["자동 답변이 열립니다"]),
    (SID + "-v2", "통과했지만 위험", ["위험 답변으로 판정했습니다"], ["보류됩니다"]),
    (SID + "-v4", "보류 정책 변경", ["같은 표를 다시 세는 것"], ["새 자료를 모아야"]),
]

# 본문의 개수 수사는 자산 배열 길이에서 다시 세어 맞춥니다(결함 ⑧ 계열).
NUM_WORDS = {1: "한", 2: "두", 3: "세", 4: "네", 5: "다섯", 6: "여섯",
             7: "일곱", 8: "여덟", 9: "아홉", 10: "열", 11: "열한", 12: "열두"}
COUNT_CLAIMS = [
    # 짧은 명사구를 템플릿으로 쓰면 "남은 세 관문을 건너뜁니다"나
    # "15.8이 묶는 아홉 구성요소를 그대로 가져옵니다"처럼 다른 것을 세는 정당한 문장을
    # 오탐합니다. 그래서 템플릿은 **화면 전체를 가리키는 유일한 선언 문장**입니다.
    (SID + "-v4", r"var PARTS=\[(.*?)\];", r"\{ko:",
     "왼쪽은 한 번의 출시가 묶는 %s 구성요소입니다"),
    (SID + "-v4", r"var MEAS=\[(.*?)\];", r'"[^"]*"',
     "오른쪽은 두 실습 셀이 실제로 잰 %s 측정값이고"),
    (SID + "-v1", r"var LIMITS=\[(.*?)\];", r'"[^"]*"',
     "%s 관문을 왼쪽부터 순서대로 지나갑니다"),
]

# 본문이 인용하는 값 중 셀 출력에도 있어야 하는 것(결함 ③ — 화면 밖 인용 금지)
CITED_IN_CELLS = ["0.915", "0.743", "0.167", "0.050", "0.517", "0.817", "0.883",
                  "0.783", "0.946", "0.163", "284", "49", "36", "24", "21", "15", "60"]

# ---------------------------------------------------------------- 계량


def parts(sec):
    """main(저자 산문 + 자산 해설), collapse, text-only 산문, visual 수."""
    main, coll, text_only, nvis = [], [], [], 0
    for block in sec["body"]["flow"]:
        kind = block.get("type")
        if kind == "collapse":
            for inner in block.get("blocks", []):
                coll.append(inner.get("body_md", ""))
        elif kind == "visual":
            nvis += 1
            main.append(block.get("body_md", ""))
        elif kind == "text":
            main.append(block.get("body_md", ""))
            text_only.append(block.get("body_md", ""))
        elif kind == "formula":
            main.append(block.get("note", "") + block.get("plain", ""))
    return "".join(main), "".join(coll), "".join(text_only), nvis


def load(suffix):
    return json.load(open(os.path.join(SECTIONS, STEM + suffix), encoding="utf-8"))


def cells():
    return json.load(open(os.path.join(STAGING, "notebook-%s.json" % SID), encoding="utf-8"))


# ---------------------------------------------------------------- 게이트


def gate(sec, strict_unique=True):
    fail = []
    main, _, text_only, nvis = parts(sec)

    for anchor in CITED_BY_UPSTREAM + REVIEW_FIXES:
        count = main.count(anchor)
        if count == 0:
            fail.append("anchor lost: " + anchor[:44])
        elif strict_unique and count > 1:
            fail.append("anchor not unique (x%d): %s" % (count, anchor[:34]))

    hook = sec["body"]["flow"][0]["body_md"]
    if not hook.startswith('> <span data-color="emphasis">**어디에 쓰이나요?**</span> — '):
        fail.append("hook: 인용 블록 + emphasis 형식 아님")
    if '\n>\n> <span data-color="emphasis">**TL;DR**</span> — ' not in hook:
        fail.append("hook: TL;DR 줄 없음")

    for good, bad in TERM_LOCK:
        if bad in main:
            fail.append("용어 이탈: 본문에 '%s' (정본은 '%s')" % (bad, good))

    # 결함 ⑦ — 출처 없는 빈도 부사는 저자 산문에 두지 않습니다(이전 라운드 재발 계열).
    for word in ("대개", "흔히", "자주", "보통", "종종"):
        if word in text_only:
            fail.append("무출처 빈도 부사 '%s'" % word)

    # v4의 RAG 추가 두 줄은 목록 중간(5·8째)에 있으므로 위치로 세는 서술을 금지합니다.
    if re.search(r"위에서부터\s*(아홉|9)\s*줄", main) or "위 아홉 줄" in main:
        fail.append("v4 줄 배치 오기: 아홉 줄을 위치로 셈")

    # 라운드 3 이전 판본의 잔재 — 단일 축 표와 '심의' 어휘는 남지 않아야 합니다.
    if "| 단계 | 승인 전에 볼 증거 |" in main:
        fail.append("단일 축 표 잔존")
    if "심의" in main:
        fail.append("'심의' 잔존")

    for vid, arr_re, item_re, template in COUNT_CLAIMS:
        html = open(os.path.join(VIZ, vid + ".html"), encoding="utf-8").read()
        block = re.search(arr_re, html, re.S)
        if not block:
            fail.append("개수 대조 실패: %s에서 배열을 찾지 못함" % vid)
            continue
        n = len(re.findall(item_re, block.group(1)))
        want = template % NUM_WORDS[n]
        if want not in main:
            fail.append("개수 수사 불일치: 화면 %d개인데 본문에 '%s' 없음" % (n, want))
        for other, word in NUM_WORDS.items():
            if other == n:
                continue
            # 앞 글자가 한글이면 '열한'의 '한'처럼 더 긴 수사의 일부이므로 제외합니다.
            if re.search(r"(?<![가-힣])" + re.escape(template % word), main):
                fail.append("개수 수사 오기: 본문 '%s' (화면은 %d개)" % (template % word, n))

    if nvis != 4:
        fail.append("visual 수 %d != 4" % nvis)
    if sec["binds_cells"] != [c["id"] for c in cells()]:
        fail.append("binds_cells가 staging 셀 순서와 불일치")
    if len(text_only) > 3800:
        fail.append("저자 산문 %d자 (상한 3800)" % len(text_only))
    return fail


def structure(sec, base):
    fail = []
    if sec["id"] != base["id"]:
        fail.append("id 변경")
    if sec["title"] != base["title"]:
        fail.append("title 변경")
    if sec["body"].get("citations") != base["body"].get("citations"):
        fail.append("citations 변경")
    placed = [b["viz"] for b in sec["body"]["flow"] if b.get("type") == "visual"]
    if placed != VIZ_IDS:
        fail.append("배치된 viz가 %s가 아님: %s" % (VIZ_IDS, placed))
    return fail


def asset_checks(sec):
    """자산 실재 + 본문 인용 문자열·수치의 화면 전수 대조(결함 ②③)."""
    fail = []
    for block in sec["body"]["flow"]:
        if block.get("type") != "visual":
            continue
        vid = block["viz"]
        path = os.path.join(VIZ, vid + ".html")
        if not os.path.exists(path):
            fail.append("자산 파일 없음: " + vid)
            continue
        html = open(path, encoding="utf-8").read()
        body = block.get("body_md", "")
        # 1) 본문 해설의 모든 소수 — 화면에 있어야 합니다.
        for num in sorted(set(re.findall(r"-?\d+\.\d+", body))):
            if num not in html:
                fail.append("화면에 없는 수치 %s (%s)" % (num, vid))
        # 2) 선언한 인용 문자열 전수
        for token in CITED_VALUES[vid]:
            if token not in html:
                fail.append("화면에 없는 인용 문자열 '%s' (%s)" % (token, vid))
        # 3) 상태 라벨은 버튼 문구와 글자 그대로 일치해야 합니다.
        labels = re.findall(r"\*\*\[([^\]]+)\]\*\*", body)
        if labels != STATE_LABELS[vid]:
            fail.append("상태 라벨 불일치 %s: 본문 %s vs 정본 %s"
                        % (vid, labels, STATE_LABELS[vid]))
        for label in STATE_LABELS[vid]:
            if ('>%s<' % label) not in html and ('"%s"' % label) not in html:
                fail.append("버튼에 없는 상태 라벨 '%s' (%s)" % (label, vid))
        # 3b) 상태 문단의 판정이 화면 판정과 같은 방향이어야 합니다.
        paras = re.split(r"\n\n", body)
        for pvid, label, must, must_not in POLARITY:
            if pvid != vid:
                continue
            hit = [x for x in paras if x.startswith("**[%s]**" % label)]
            if not hit:
                fail.append("상태 문단 없음 '%s' (%s)" % (label, vid))
                continue
            para = hit[0]
            for token in must:
                if token not in para:
                    fail.append("판정 극성: [%s] 문단에 '%s' 없음 (%s)" % (label, token, vid))
            for token in must_not:
                if token in para:
                    fail.append("판정 극성 반전: [%s] 문단에 '%s' (%s)" % (label, token, vid))
        # 4) 결정론 + 외부 참조 + 토큰
        for bad in ("Math.random", "Date.now", "new Date("):
            if bad in html:
                fail.append("비결정론 호출 %s (%s)" % (bad, vid))
        # XML 네임스페이스(w3.org)를 뺀 외부 참조는 0건이어야 합니다.
        remote = [u for u in re.findall(r"https?://[^\"'\s)]+", html)
                  if not u.startswith(("http://www.w3.org/", "https://www.w3.org/"))]
        if remote:
            fail.append("외부 참조 %s (%s)" % (sorted(set(remote))[:3], vid))
        root = re.search(r":root\s*\{(.*?)\}", html, re.S)
        allowed = set(re.findall(r"#[0-9a-fA-F]{3,8}\b", root.group(1)))
        stray = [h for h in set(re.findall(r"#[0-9a-fA-F]{6}\b", html)) if h not in allowed]
        if stray:
            fail.append("토큰 밖 inline hex %s (%s)" % (stray[:4], vid))
        # 5) viewBox는 자산 안에서 한 종류여야 합니다.
        if len(set(re.findall(r'viewBox="([^"]*)"', html))) != 1:
            fail.append("viewBox 여러 종류 (%s)" % vid)
    return fail


def cell_checks(sec):
    """블록 계약 + 본문 인용값의 셀 출력 존재 + static_output 실측 일치."""
    fail = []
    data = cells()
    if len(data) != 10:
        fail.append("셀 %d개 != 10" % len(data))
    outputs = ""
    for cell in data:
        if cell["type"] != "code":
            continue
        variant = cell["implementations"][0]["variants"]["easy"]
        full = variant["full_solution"]
        answers = [s["answer"] for s in variant["slots"]]
        if variant["block_split"]["blocks"] != answers:
            fail.append("%s: block_split.blocks != slots[].answer" % cell["id"])
        last = -1
        for answer in answers:
            if full.count(answer) != 1:
                fail.append("%s: 정답 앵커가 유일하지 않음" % cell["id"])
            index = full.find(answer)
            if index <= last:
                fail.append("%s: 정답이 문서 순서가 아님" % cell["id"])
            last = index
        # 블록 + 고정 머리말이 셀 전체를 덮어야 합니다(빠진 줄이 있으면 실패).
        rest = full
        for answer in answers:
            rest = rest.replace(answer, "\x00", 1)
        leftover = [line for line in rest.replace("\x00", "").splitlines()
                    if line.strip() and not line.lstrip().startswith("#")
                    and not line.startswith(("from ", "import "))]
        if leftover:
            fail.append("%s: 슬롯 밖 실행 코드 %s" % (cell["id"], leftover[:2]))
        stream = "".join(o["text"] for o in variant["outputs"] if o["type"] == "stream")
        if stream.rstrip("\n") != variant["static_output"]:
            fail.append("%s: stream != static_output" % cell["id"])
        outputs += variant["static_output"] + "\n"
        # 실제 실행과 문자 단위 일치
        script = os.path.join("/tmp", "gate11-%s.py" % cell["id"])
        open(script, "w", encoding="utf-8").write(full)
        result = subprocess.run(["python3", script], cwd=LESSON, capture_output=True, text=True)
        os.unlink(script)
        if result.returncode != 0:
            fail.append("%s: 실행 실패 %s" % (cell["id"], result.stderr.strip().splitlines()[-1:]))
        elif result.stdout.rstrip("\n") != variant["static_output"]:
            fail.append("%s: 실행 stdout != static_output" % cell["id"])
    main, _, _, _ = parts(sec)
    for token in CITED_IN_CELLS:
        if token in main and token not in outputs:
            fail.append("본문이 쓴 '%s'가 셀 출력에 없음" % token)
    return fail


def serialization():
    fail = []
    for path in (os.path.join(SECTIONS, STEM + ".round3.json"),
                 os.path.join(STAGING, "notebook-%s.json" % SID),
                 os.path.join(STAGING, "vizindex-%s.json" % SID)):
        raw = open(path, "rb").read()
        out = (json.dumps(json.load(open(path, encoding="utf-8")),
                          ensure_ascii=False, indent=2) + "\n").encode()
        if raw != out:
            fail.append("직렬화 불일치(indent=2 + 끝 개행): " + os.path.basename(path))
    return fail


# ---------------------------------------------------------------- 실행


def run_current():
    print("=== 현재본 게이트 (15.11) ===")
    new, base = load(".round3.json"), load(".round3-baseline.json")
    fails = gate(new) + structure(new, base) + asset_checks(new) + cell_checks(new) + serialization()
    print("  %-28s %s" % (new["id"][:28], "PASS" if not fails else "FAIL"))
    for f in fails:
        print("      -", f)
    return len(fails)


def run_volume():
    new, base = load(".round3.json"), load(".round3-baseline.json")
    nm, _, nt, nv = parts(new)
    bm, _, bt, bv = parts(base)
    ncell = sum(1 for c in cells() if c["type"] == "code")
    print("\n=== 분량 ===")
    print("  main flow(자산 해설 포함): %d → %d자" % (len(bm), len(nm)))
    print("  저자 산문(text 블록만)   : %d → %d자" % (len(bt), len(nt)))
    print("  visual %d → %d · code cell 0 → %d" % (bv, nv, ncell))
    print("  분: %.2f → %.2f" % (len(bm) / 600 + bv, len(nm) / 600 + nv + ncell * 2.5))


def run_regress():
    """§6: 기각본=fail, 한 값 변조=fail, 현재본=pass."""
    print("\n=== 회귀 방향 ===")
    new = load(".round3.json")
    rejected = load(".round3-baseline.json")   # 라운드 3가 기각한 판본(visual 0 · cell 0 · 단일 축 표)
    r_rej = gate(rejected) + structure(rejected, rejected) + asset_checks(rejected)
    print("  기각본        : %s (%d건) %s" % ("fail" if r_rej else "PASS(무력)", len(r_rej), r_rej[:3]))

    # (a) 앵커 변조 — 문장 하나씩 지우면 걸려야 합니다.
    anchor_muts = []
    for target in CITED_BY_UPSTREAM + REVIEW_FIXES:
        mut = copy.deepcopy(new)
        for block in mut["body"]["flow"]:
            if block.get("type") in ("text", "visual") and target in block.get("body_md", ""):
                block["body_md"] = block["body_md"].replace(target, "§MUT§")
                break
        anchor_muts.append(len(gate(mut)) > 0)

    # (b) 용어 변조
    term_muts = []
    for good, bad in TERM_LOCK:
        mut = copy.deepcopy(new)
        for block in mut["body"]["flow"]:
            if block.get("type") in ("text", "visual") and good in block.get("body_md", ""):
                block["body_md"] = block["body_md"].replace(good, bad)
        term_muts.append(len(gate(mut)) > 0)

    # (c) 값 한 개 변조 — 자산 해설의 수치를 화면에 없는 값으로 바꾸면 걸려야 합니다.
    value_muts = []
    for old, sub in (("0.883", "0.884"), ("0.783", "0.784"), ("0.667", "0.677"),
                     ("0.833", "0.843"), ("0.517", "0.518"), ("0.333", "0.334")):
        mut = copy.deepcopy(new)
        hit = False
        for block in mut["body"]["flow"]:
            if block.get("type") == "visual" and old in block.get("body_md", ""):
                block["body_md"] = block["body_md"].replace(old, sub, 1)
                hit = True
                break
        value_muts.append(hit and len(asset_checks(mut)) > 0)

    # (d) 셀 출력 한 값 변조 — static_output 한 글자를 고치면 실행 대조에서 걸려야 합니다.
    import shutil
    stage = os.path.join(STAGING, "notebook-%s.json" % SID)
    backup = stage + ".regressbak"
    shutil.copyfile(stage, backup)
    data = json.load(open(stage, encoding="utf-8"))
    for cell in data:
        if cell["type"] == "code":
            v = cell["implementations"][0]["variants"]["easy"]
            v["static_output"] = v["static_output"].replace("0.400", "0.410").replace("0.883", "0.884")
            break
    open(stage, "w", encoding="utf-8").write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    output_mut = len(cell_checks(new)) > 0
    shutil.copyfile(backup, stage)
    os.unlink(backup)

    # (e) 상태 라벨 한 개 변조
    label_mut = copy.deepcopy(new)
    for block in label_mut["body"]["flow"]:
        if block.get("type") == "visual" and "**[인용만 만점]**" in block.get("body_md", ""):
            block["body_md"] = block["body_md"].replace("**[인용만 만점]**", "**[인용만 100점]**")
            break
    label_ok = len(asset_checks(label_mut)) > 0

    # (f) 판정 극성 반전 — v2 [인용만 만점]의 보류를 자동 답변으로 뒤집습니다.
    pol_mut = copy.deepcopy(new)
    for block in pol_mut["body"]["flow"]:
        if block.get("type") == "visual" and "충실성 2 / 3 = 0.667이 기준 0.80에 못 미쳐 보류됩니다" in block.get("body_md", ""):
            block["body_md"] = block["body_md"].replace(
                "충실성 2 / 3 = 0.667이 기준 0.80에 못 미쳐 보류됩니다",
                "충실성 2 / 3 = 0.667이지만 인용률이 만점이라 자동 답변이 열립니다")
            break
    polarity_ok = len(asset_checks(pol_mut)) > 0

    # (g) 항목 수 수사 변조
    count_muts = []
    for old, sub in (("열한 구성요소", "여덟 구성요소"), ("다섯 관문", "네 관문"),
                     ("일곱 측정값", "여섯 측정값")):
        mut = copy.deepcopy(new)
        for block in mut["body"]["flow"]:
            if old in block.get("body_md", ""):
                block["body_md"] = block["body_md"].replace(old, sub)
        count_muts.append(len(gate(mut)) > 0)

    r_cur = gate(new) + asset_checks(new)
    print("  판정 극성 반전: %s" % ("fail" if polarity_ok else "PASS(무력)"))
    print("  개수 수사 변조: %d/%d fail" % (sum(count_muts), len(count_muts)))
    print("  앵커 변조     : %d/%d fail" % (sum(anchor_muts), len(anchor_muts)))
    print("  용어 변조     : %d/%d fail" % (sum(term_muts), len(term_muts)))
    print("  수치 변조     : %d/%d fail" % (sum(value_muts), len(value_muts)))
    print("  셀 출력 변조  : %s" % ("fail" if output_mut else "PASS(무력)"))
    print("  상태 라벨 변조: %s" % ("fail" if label_ok else "PASS(무력)"))
    print("  현재본        : %s" % ("pass" if not r_cur else "FAIL %s" % r_cur[:3]))
    return bool(r_rej) and all(anchor_muts) and all(term_muts) and all(value_muts) \
        and output_mut and label_ok and polarity_ok and all(count_muts) and not r_cur


if __name__ == "__main__":
    bad = run_current()
    run_volume()
    ok = True
    if "--regress" in sys.argv:
        ok = run_regress()
    print("\n결과: 현재본 실패 %d건, 회귀 방향 %s" % (bad, "정상" if ok else "무력"))
    sys.exit(0 if (bad == 0 and ok) else 1)

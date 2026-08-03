#!/usr/bin/env python3
"""ML 15장 라운드 3 게이트 — 15.8 `ops-harness-repo-structure` (content-refinement §4 · §6).

실행:
    python3 checks/gate-08.py            # 현재본 검사 (통과 시 exit 0)
    python3 checks/gate-08.py --regress  # 회귀 방향(기각본=fail, 값 하나 변조=fail, 현재본=pass)
    python3 checks/gate-08.py --table    # 본문 인용 문자열 ↔ 자산·셀 기계 대조표

앵커는 **편집 전에** 만들었습니다. CITED_BY_DOWNSTREAM은 9~11절이 이 절의 무엇을
전제하는지 grep해서, REVIEW_FIXES는 notes.md "되돌리지 말 것"과 BRIEF 보존 목록에서
뽑았습니다. 앵커는 main flow 안에서 **유일 등장**해야 합니다.
"""
import copy
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SECTIONS = os.path.join(ROOT, "sections")
STAGING = os.path.join(ROOT, "staging")
LESSON = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/explainability-fairness-robustness"
VIZ = os.path.join(LESSON, "visualizations")
STEM = "08-ops-harness-repo-structure"
SID = "ops-harness-repo-structure"

# ---------------------------------------------------------------- 앵커

CITED_BY_DOWNSTREAM = [
    # 15.11 "한 출시는 provider model, prompt, embedding model, corpus+ACL snapshot,
    #        vector index hash, router/risk ML, reranker, eval set와 abstention policy를 묶습니다"
    "manifest(구성요소 목록서)로 묶습니다",
    "provider model, prompt, tool schema, corpus snapshot, embedding model, vector index, routing ML, eval cases와 guardrail policy",
    # 15.9 "위험 경로의 사람 승인이 없으면 release를 막습니다" · 15.10 "사람 승인과 rollback runbook이
    #       있을 때만 승격" · 15.11 "사람 승인이 모두 통과해야 release합니다"
    "사람 승인이 비어 있으면 release는 false입니다",
    # 15.10 "rollback runbook이 있을 때만 승격합니다"
    "rollback으로 되돌릴 대상이 정확히 어느 버전인지",
    # 15.9 심의표 slice · 15.11 "언어·권한 slice" — 이 절이 이름 붙인 gate
    "`slice_guardrail`이 실패하면 출시하지 않습니다",
    # 15.9 "평가 결과를 한 system version으로 묶고"
    "evidence packet(증거 묶음)",
    # 15.7이 이 절로 넘기는 것: "이 증거를 매번 같은 방식으로 만들려면 다음 절의 운영 하네스가 필요합니다"
    "앞 절이 요구한 시스템 단위 release report도",
]

REVIEW_FIXES = [
    # 종장 논지(notes 2026-08-02 · BRIEF "되돌리지 말 것"): 생성 도구가 evidence·사람 서명을 대신하지 않음
    "생성 도구의 자신감은 evidence도 사람 서명도 대신하지 않습니다",
    # 라운드 2에서 확정된 판정 규율 — 미측정을 통과로 세지 않음
    "`skipped`는 pass가 아닙니다",
    # AI 도구에 넘기지 않는 세 권한(라운드 2 본문 유지 항목)
    "registry alias(배포 이름표) 변경 권한을 주지 않습니다",
]

# 상류(15.1~15.6)를 이 절 gate에 잇는 문장 — 라운드 3 검증에서 소실이 지적돼 복구했습니다.
# 이 문장이 없으면 앞 여섯 절의 세 보고서와 이 절의 승인 규칙이 본문에서 끊깁니다.
CITES_UPSTREAM = [
    "앞 여섯 절이 만든 설명·fairness·stress 보고서가 영향을 받는 변경이면, 해당 보고서를 다시 만들지 않는 한 후보는 승인되지 않습니다",
]

# 본문의 결정 변수 이름은 자산·셀과 한 낱말이어야 합니다.
TERM_LOCK = [
    ("신뢰 실행기", "믿을 수 있는 실행기"),
    ("증거 묶음", "근거 묶음"),
    ("구성요소 목록서", "구성요소 명세서"),
]

EXPECTED_CELLS = [
    "nb-ops-harness-repo-structure-intro",
    "ops-harness-repo-structure-situation",
    "ops-harness-repo-structure-approach",
    "ops-harness-repo-structure-structure",
    "ops-harness-repo-structure-prompt",
    "ml-15-08-change-scope-gate",
    "ops-harness-repo-structure-bridge",
    "ml-15-08-release-manifest-gate",
    "ops-harness-repo-structure-reading",
    "ops-harness-repo-structure-pitfalls",
]

# ---------------------------------------------------------------- 로딩


def load(suffix):
    return json.load(open(os.path.join(SECTIONS, STEM + suffix), encoding="utf-8"))


def staged_index():
    return json.load(open(os.path.join(STAGING, "vizindex-%s.json" % SID), encoding="utf-8"))


def staged_cells():
    return json.load(open(os.path.join(STAGING, "notebook-%s.json" % SID), encoding="utf-8"))


def parts(sec):
    main, coll, text_only, nvis = [], [], [], 0
    for b in sec["body"]["flow"]:
        t = b.get("type")
        if t == "collapse":
            for cb in b.get("blocks", []):
                coll.append(cb.get("body_md", ""))
        elif t == "visual":
            nvis += 1
            main.append(b.get("body_md", ""))
        elif t == "text":
            main.append(b.get("body_md", ""))
            text_only.append(b.get("body_md", ""))
        elif t == "code":
            main.append(b.get("explanation_md", ""))
    return "".join(main), "".join(coll), "".join(text_only), nvis


def cell_text(cells):
    out = []
    for c in cells:
        if c["type"] == "markdown":
            out.append(c["source"])
        else:
            v = c["implementations"][0]["variants"]["easy"]
            out.append(v["full_solution"] + v["static_output"] + json.dumps(v["outputs"], ensure_ascii=False))
    return "\n".join(out)


def asset_text():
    return "\n".join(
        open(p, encoding="utf-8").read()
        for p in sorted(glob.glob(os.path.join(VIZ, "%s-v*.html" % SID)))
    )


# ---------------------------------------------------------------- 게이트


def gate(sec, strict_unique=True):
    fail = []
    main, _, _, nvis = parts(sec)

    for s in CITED_BY_DOWNSTREAM + REVIEW_FIXES + CITES_UPSTREAM:
        n = main.count(s)
        if n == 0:
            fail.append("anchor lost: " + s[:46])
        elif strict_unique and n > 1:
            fail.append("anchor not unique (x%d): %s" % (n, s[:36]))

    hook = sec["body"]["flow"][0]["body_md"]
    if not hook.startswith('> <span data-color="emphasis">**어디에 쓰이나요?**</span> — '):
        fail.append("hook: 인용 블록 + emphasis 형식 아님")
    if '\n>\n> <span data-color="emphasis">**TL;DR**</span> — ' not in hook:
        fail.append("hook: TL;DR 줄 없음")
    if 'data-color="primary"' in hook:
        fail.append("hook: primary 토큰 잔존")

    for good, bad in TERM_LOCK:
        if bad in main:
            fail.append("용어 이탈: 본문 '%s' (정본은 '%s')" % (bad, good))

    if nvis != 4:
        fail.append("visual 수 %d != 4" % nvis)
    if sec["binds_cells"] != EXPECTED_CELLS:
        fail.append("binds_cells 불일치")

    # 개조식 잔존 — 본문 text 블록에 표·불릿이 남아 있으면 실패
    _, _, text_only, _ = parts(sec)
    for line in text_only.split("\n"):
        st = line.strip()
        if st.startswith("|") or st.startswith("- ") or st.startswith("* "):
            fail.append("본문 text 블록에 표·불릿 잔존: " + st[:30])
            break
    return fail


def invariants(new, base):
    fail = []
    if new["id"] != base["id"]:
        fail.append("id 변경")
    if new["title"] != base["title"]:
        fail.append("title 변경")
    if new["body"].get("citations") != base["body"].get("citations"):
        fail.append("citations 변경")
    return fail


def structure_checks(sec):
    """자산 실재·등록, 셀 계약, 상태 라벨 일치."""
    fail = []
    idx = {i["id"]: i for i in staged_index()}
    labels = {}
    for b in sec["body"]["flow"]:
        if b.get("type") != "visual":
            continue
        vid = b["viz"]
        path = os.path.join(VIZ, vid + ".html")
        if vid not in idx:
            fail.append("staging 미등록: " + vid)
        if not os.path.exists(path):
            fail.append("자산 파일 없음: " + vid)
            continue
        html = open(path, encoding="utf-8").read()
        vb = set(re.findall(r'viewBox="[^"]*"', html))
        if len(vb) != 1:
            fail.append("viewBox 다중(%s): %s" % (len(vb), vid))
        for bad in ("Math.random", "Date.now", "new Date("):
            if bad in html:
                fail.append("비결정론 %s: %s" % (bad, vid))
        # 본문의 **[라벨]**이 자산의 버튼 라벨과 글자 단위로 같아야 합니다.
        m = re.search(r'\]\.forEach\(function\(l,i\)', html)
        btns = re.findall(r'\n\["([^\]]*)"\]\.forEach\(function\(l,i\)', html)
        btn_list = re.findall(r'\["(.*?)"\]\.forEach\(function\(l,i\)', html)
        buttons = []
        if btn_list:
            buttons = [x.strip('"') for x in btn_list[0].split('","')]
        labels[vid] = buttons
        body_labels = re.findall(r"\*\*\[(.+?)\]\*\*", b.get("body_md", ""))
        for lab in body_labels:
            if lab not in buttons:
                fail.append("상태 라벨 불일치 '%s' (%s: %s)" % (lab, vid, buttons))
        if len(body_labels) != len(buttons):
            fail.append("상태 문단 수 %d != 버튼 수 %d (%s)" % (len(body_labels), len(buttons), vid))

    cells = staged_cells()
    if [c["id"] for c in cells] != EXPECTED_CELLS:
        fail.append("staging 셀 id/순서 불일치")
    for c in cells:
        if c["type"] != "code":
            continue
        v = c["implementations"][0]["variants"]["easy"]
        if v["block_split"]["blocks"] != [s["answer"] for s in v["slots"]]:
            fail.append("block_split != slots (%s)" % c["id"])
        for s in v["slots"]:
            if v["full_solution"].count(s["answer"]) != 1:
                fail.append("정답 앵커 비유일 (%s/%s)" % (c["id"], s["id"]))
        idxs = [v["full_solution"].index(s["answer"]) for s in v["slots"]]
        if idxs != sorted(idxs):
            fail.append("슬롯이 문서 순서가 아님 (%s)" % c["id"])
    return fail


# ---------------------------------------------------------------- 색 주장 잠금 (결함 ①⑥)

# 본문이 색 이름을 쓰면 그 자산이 실제로 그 토큰을 :root 정의 밖에서 써야 합니다.
# (라운드 3 반려: v1 해설이 '주황빛'이라 했으나 실제 렌더는 --viz-accent, --viz-orange는 미사용)
# 낱말 경계가 없는 한국어라 다른 단어에 묻히지 않는 형태만 씁니다
# (예: "정보라는"의 '보라'가 색으로 잡히던 오탐을 '보라색'으로 좁혔습니다).
COLOR_WORDS = {"주황": "--viz-orange", "붉은": "--viz-accent", "빨간": "--viz-accent",
               "파랑": "--viz-primary", "노란색": "--viz-yellow", "초록색": "--viz-green",
               "보라색": "--viz-purple", "청록색": "--viz-teal"}


def used_tokens(html):
    body = re.sub(r":root\s*\{.*?\}", "", html, flags=re.S)
    return body


def color_checks(sec):
    fail = []
    for b in sec["body"]["flow"]:
        if b.get("type") != "visual":
            continue
        path = os.path.join(VIZ, b["viz"] + ".html")
        if not os.path.exists(path):
            continue
        body = used_tokens(open(path, encoding="utf-8").read())
        for word, token in COLOR_WORDS.items():
            if word in b.get("body_md", "") and token not in body:
                fail.append("색 주장 불일치: 본문 '%s'인데 %s가 %s를 쓰지 않음" % (word, b["viz"], token))
    return fail


# ---------------------------------------------------------------- 수치 주장 잠금 (결함 ①②)

KO_NUM = {1: "한", 2: "두", 3: "세", 4: "네", 5: "다섯", 9: "아홉"}


def fixture_facts():
    """본문·자산이 말하는 수치를 fixture CSV에서 다시 계산합니다(전사가 아니라 재도출)."""
    import csv
    req = list(csv.DictReader(open(os.path.join(LESSON, "data/harness_change_requests.csv"), encoding="utf-8")))
    man = list(csv.DictReader(open(os.path.join(LESSON, "data/harness_release_manifest.csv"), encoding="utf-8")))
    allowed = {"features": ("features/", "contracts/"), "ai_system": ("ai_system/",),
               "policy": ("serving/", "evaluation/")}
    oos102 = sum(1 for r in req if r["request_id"] == "REQ-102"
                 and not r["changed_path"].startswith(allowed[r["declared_scope"]]))
    changed = [r for r in man if r["champion_version"] != r["candidate_version"]]
    unmet = [r for r in changed if r["eval_status"] != "pass"]
    return {"oos102": oos102, "changed": len(changed), "unmet": len(unmet), "components": len(man)}


def claim_checks(sec):
    """본문이 쓴 수치 표현이 fixture 재계산값과 글자 단위로 같아야 합니다."""
    main, _, _, _ = parts(sec)
    f = fixture_facts()
    want = [
        "범위 밖 파일이 %d개" % f["oos102"],
        "미충족 평가 %d개" % f["unmet"],
        "달라진 %s 구성요소" % KO_NUM[f["changed"]],
        "%s 줄 중 %s 줄만 달라졌습니다" % (KO_NUM[f["components"]], KO_NUM[f["changed"]]),
    ]
    return ["수치 주장 불일치(fixture 재계산): " + w for w in want if w not in main]


# ---------------------------------------------------------------- 인용 대조 (결함 ②③)

QUOTE_RE = re.compile(r"`([^`\n]+)`")
NUM_RE = re.compile(r"(?<![0-9.])(\d+(?:\.\d+)?)(?![0-9.])")
# 본문에 나타나는 모든 아라비아 숫자를 대조합니다(한글 수량사 뒤 숫자 포함).
NUM_SKIP = set()


def quote_rows(sec):
    """본문이 인용한 모든 코드 문자열·수치를 자산 HTML·셀과 전수 대조합니다."""
    html, cells = asset_text(), cell_text(staged_cells())
    rows = []
    for b in sec["body"]["flow"]:
        if b.get("type") not in ("text", "visual"):
            continue
        where = b.get("viz", "text")
        body = b.get("body_md", "")
        for q in QUOTE_RE.findall(body):
            rows.append((where, "string", q, q in html, q in cells))
        for n in NUM_RE.findall(body):
            if n in NUM_SKIP:
                continue
            rows.append((where, "number", n, n in html, n in cells))
    return rows


def quote_check(sec):
    return [
        "인용 미해결 [%s] %s %r (자산=%s 셀=%s)" % (w, k, v, a, c)
        for w, k, v, a, c in quote_rows(sec)
        if not (a or c)
    ]


def serialization():
    path = os.path.join(SECTIONS, STEM + ".round3.json")
    raw = open(path, "rb").read()
    out = (json.dumps(json.load(open(path, encoding="utf-8")), ensure_ascii=False, indent=2) + "\n").encode()
    return [] if raw == out else ["직렬화 불일치(indent=2 + 끝 개행)"]


# ---------------------------------------------------------------- 실행


def run_current():
    new, base = load(".round3.json"), load(".round3-baseline.json")
    f = (gate(new) + invariants(new, base) + structure_checks(new)
         + claim_checks(new) + color_checks(new) + quote_check(new) + serialization())
    print("=== 현재본 게이트 ===")
    print("  %-30s %s" % (SID, "PASS" if not f else "FAIL"))
    for x in f:
        print("     -", x)
    return len(f)


def run_volume():
    new, base = load(".round3.json"), load(".round3-baseline.json")
    nm, nc, nt, nv = parts(new)
    bm, bc, bt, bv = parts(base)
    print("\n=== 분량 ===")
    print("  main(자산 해설 포함) %5d → %5d (%+.1f%%)" % (len(bm), len(nm), (len(nm) - len(bm)) / len(bm) * 100))
    print("  저자 산문(text only) %5d → %5d (%+.1f%%)" % (len(bt), len(nt), (len(nt) - len(bt)) / len(bt) * 100))
    print("  visual %d → %d · 코드 셀 0 → 2 · 접기 %d개" % (bv, nv, len(nc) > 0))
    print("  예상 시간 %.2f분 → %.2f분 (main/600 + visual + 코드셀×2.5)"
          % (len(bm) / 600 + bv, len(nm) / 600 + nv + 5))


def run_table():
    print("\n=== 본문 인용 ↔ 자산·셀 전수 대조 ===")
    print("  %-34s %-7s %-46s %-6s %s" % ("위치", "종류", "인용", "자산", "셀"))
    for w, k, v, a, c in quote_rows(load(".round3.json")):
        print("  %-34s %-7s %-46s %-6s %s" % (w[:34], k, repr(v)[:46], "O" if a else "-", "O" if c else "-"))


def run_regress():
    print("\n=== 회귀 방향 (기각본 fail / 변조 fail / 현재본 pass) ===")
    new = load(".round3.json")
    rejected = load(".round3-baseline.json")  # 라운드 3가 기각한 판본(visual 0 · binds [] · 개조식)
    r_rej = gate(rejected)

    muts = []
    for target in CITED_BY_DOWNSTREAM + REVIEW_FIXES + CITES_UPSTREAM:
        mu = copy.deepcopy(new)
        for b in mu["body"]["flow"]:
            if b.get("type") in ("text", "visual") and target in b.get("body_md", ""):
                b["body_md"] = b["body_md"].replace(target, "§MUT§")
                break
        muts.append((target[:34], len(gate(mu)) > 0))

    term_muts = []
    for good, bad in TERM_LOCK:
        mu = copy.deepcopy(new)
        for b in mu["body"]["flow"]:
            if b.get("type") == "text" and good in b.get("body_md", ""):
                b["body_md"] = b["body_md"].replace(good, bad)
        term_muts.append((good, len(gate(mu)) > 0))

    # 값 하나만 바꾼 변조 — 본문이 인용한 수치·문자열을 자산과 어긋나게 만듭니다.
    value_muts = []
    for old, newv in (("미충족 평가 2개", "미충족 평가 3개"),
                      ("`index_parity`", "`index_parlty`"),
                      ("범위 밖 파일이 1개", "범위 밖 파일이 2개"),
                      ("**[최종 판정]**", "**[최종 판단]**"),
                      ("네 줄만 달라졌습니다", "다섯 줄만 달라졌습니다"),
                      ("달라진 네 구성요소", "달라진 세 구성요소"),
                      ("**[범위 이탈]**", "**[범위 벗어남]**"),
                      ("붉은 경고 색", "주황빛 경고 색")):
        mu = copy.deepcopy(new)
        hit = False
        for b in mu["body"]["flow"]:
            if b.get("type") in ("text", "visual") and old in b.get("body_md", ""):
                b["body_md"] = b["body_md"].replace(old, newv)
                hit = True
        caught = len(gate(mu) + structure_checks(mu) + claim_checks(mu)
                    + color_checks(mu) + quote_check(mu)) > 0
        value_muts.append((old, hit and caught))

    r_cur = gate(new)
    ok = bool(r_rej) and all(v for _, v in muts) and all(v for _, v in term_muts) \
        and all(v for _, v in value_muts) and not r_cur
    print("  기각본 fail 사유 %d건: %s" % (len(r_rej), r_rej[:3]))
    print("  앵커 변조 %d/%d fail" % (sum(v for _, v in muts), len(muts)))
    for t, v in muts:
        if not v:
            print("     무력: " + t)
    print("  용어 변조 %d/%d fail" % (sum(v for _, v in term_muts), len(term_muts)))
    print("  값 1개 변조 %d/%d fail" % (sum(v for _, v in value_muts), len(value_muts)))
    for t, v in value_muts:
        print("     %-22s %s" % (t, "fail(정상)" if v else "무력"))
    print("  현재본: %s" % ("pass" if not r_cur else "FAIL"))
    return ok


if __name__ == "__main__":
    bad = run_current()
    run_volume()
    if "--table" in sys.argv:
        run_table()
    ok = True
    if "--regress" in sys.argv:
        ok = run_regress()
    print("\n결과: 현재본 실패 %d건, 회귀 방향 %s" % (bad, "정상" if ok else "무력"))
    sys.exit(0 if (bad == 0 and ok) else 1)

#!/usr/bin/env python3
"""ML 15장 라운드 3 게이트 — 7절 `ml-as-tool-in-ai-systems` (content-refinement §4 · §6).

실행:
    python3 checks/gate-07.py             # 현재본 검사 (통과 시 exit 0)
    python3 checks/gate-07.py --regress   # 회귀 방향(기각본=fail, 값 변조=fail, 현재본=pass)

앵커는 **편집 전에** 8~11절을 읽고 만들었습니다. CITED_BY_DOWNSTREAM은 하류 절이
이 절을 되짚는 지점에서, REVIEW_FIXES는 notes.md "되돌리지 말 것"과 BRIEF의 보존
목록에서 뽑았습니다. 앵커는 main flow 안에서 **유일 등장**해야 합니다 — 짧은 일반
토큰을 앵커로 쓰면 의미를 지는 문장을 지워도 다른 위치의 같은 토큰이 남아 게이트가
뚫립니다.
"""
import copy
import glob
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

STEM = "07-ml-as-tool-in-ai-systems"
SID = "ml-as-tool-in-ai-systems"
VIZ_IDS = ["%s-v%d" % (SID, n) for n in (1, 2, 3, 4)]

# ---------------------------------------------------------------- 앵커

CITED_BY_DOWNSTREAM = [
    # 15.8 "앞 절에서 점수와 행동을 분리했기 때문에 어느 파일의 변경인지도 구분할 수 있습니다."
    "점수와 행동을 분리해야 설명·공정성·강건성을 다시 물을 수 있습니다",
    # 15.8 `routing_policy.yaml`을 별도 허용 파일로 두는 근거
    "모델 버전과 정책 버전을 따로 기록",
    # 15.8 절 제목 — 이 절이 넘기는 다음 단계
    "다음 절의 운영 하네스",
    # 15.9 "고위험 0.70 이상은 상담원, 0.35~0.70은 LLM 초안+승인"
    "0.35 이상 0.70 미만",
    # 15.9 "ML은 빠른 라우팅과 위험 점수를"
    "라우터(router)는 다음 단계를 어디로 보낼지 고르고",
    # 15.10 "안전 정책은 모델 threshold보다 우선합니다"
    "규칙 차단과 근거 부족은 점수보다",
    # 15.11 answer risk gate / abstention policy
    "관문(gate)은 다음",
]

REVIEW_FIXES = [
    # 사람 승인 책임 — baseline부터 유지
    "권리·안전·큰 비용이 걸린 최종 판단은 사람이 맡습니다",
    # illustrative 대 실측 경계 — 커밋 fixture임을 화면·본문 양쪽에 남깁니다
    "교육용 감사 fixture",
    # fallback 한국어 표기 + 최초 등장 시 뜻풀이
    "대체 경로(fallback",
]

# 본문 낱말이 자산·셀 정본과 어긋나면 실패합니다.
# (라운드 3 다른 절 FAIL 사례: 본문만 '선발률'로 바뀌어 자산 '선택률'과 어긋남)
TERM_LOCK = [
    ("자동 답변", "자동응답"),
    ("초안+검토", "초안 검토"),
    ("사람 이관", "상담원 이관"),
    ("자동 처리율", "자동화율"),
    ("놓친 고위험 문의", "고위험 누락"),
    ("대체 경로", "폴백"),
    ("라우터", "라우팅기"),
    ("점수기", "스코어러"),
    ("순위기", "랭커"),
    ("관문", "게이트웨이"),
    ("위험 대역", "위험 구역"),
]

# 본문이 인용하는 값은 반드시 해당 자산 화면에 있어야 합니다(결함 ②③).
CITED_VALUES = {
    SID + "-v1": ["0.138", "0.581", "0.704", "0.076", "0.35", "0.70",
                  "case_004", "case_001", "case_021", "case_000",
                  "자동 답변", "초안+검토", "사람 이관", "위험 대역"],
    SID + "-v2": ["라우터", "점수기", "순위기", "관문", "경로 이름 하나",
                  "0에서 1 사이 확률", "후보 정렬 순서", "허용·보류 두 값",
                  "경로 분기 정책", "임곗값 정책", "상위 k개 선택기", "다음 단계 실행기",
                  "판단 보류 후 사람 경로", "가장 보수적인 임곗값 적용",
                  "기본 정렬 규칙으로 복귀", "보류를 기본값으로 닫힘"],
    SID + "-v3": ["0.525", "case_006", "0.35", "0.70", "0.55", "0.80",
                  "초안+검토", "자동 답변"],
    SID + "-v4": ["88", "153", "814.2", "545.4", "57", "50", "6", "24", "240",
                  "0.367", "0.637"],
}

# 본문이 인용하는 값 중 셀 출력에도 있어야 하는 것(결함 ③ — 화면 밖 인용 금지)
CITED_IN_CELLS = ["88", "95", "57", "153", "50", "6", "24", "814.2", "545.4",
                  "0.367", "0.637", "case_006", "llm_with_review", "llm_auto",
                  "240", "0.525"]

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
    main, _, _, nvis = parts(sec)

    for anchor in CITED_BY_DOWNSTREAM + REVIEW_FIXES:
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
    if 'data-color="primary"' in hook:
        fail.append("hook: primary 토큰 잔존")

    for good, bad in TERM_LOCK:
        if bad in main:
            fail.append("용어 이탈: 본문에 '%s' (정본은 '%s')" % (bad, good))

    if nvis != 4:
        fail.append("visual 수 %d != 4" % nvis)
    if sec["binds_cells"] != [c["id"] for c in cells()]:
        fail.append("binds_cells가 staging 셀 순서와 불일치")
    if len(main) > 8000:
        fail.append("main flow %d자 (상한 8000)" % len(main))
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
        buttons = json.loads(re.search(r'var states=(\[.*?\]),buttons', html, re.S).group(1))
        button_labels = [s["label"] for s in buttons]
        if labels != button_labels:
            fail.append("상태 라벨 불일치 %s: 본문 %s vs 버튼 %s" % (vid, labels, button_labels))
        # 4) 결정론 + 토큰
        for bad in ("Math.random", "Date.now", "new Date("):
            if bad in html:
                fail.append("비결정론 호출 %s (%s)" % (bad, vid))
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
        stream = "".join(o["text"] for o in variant["outputs"] if o["type"] == "stream")
        if stream.rstrip("\n") != variant["static_output"]:
            fail.append("%s: stream != static_output" % cell["id"])
        outputs += variant["static_output"] + "\n"
        # 실제 실행과 문자 단위 일치
        script = os.path.join("/tmp", "gate07-%s.py" % cell["id"])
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
    path = os.path.join(SECTIONS, STEM + ".round3.json")
    raw = open(path, "rb").read()
    out = (json.dumps(json.load(open(path, encoding="utf-8")), ensure_ascii=False, indent=2) + "\n").encode()
    return [] if raw == out else ["직렬화 불일치(indent=2 + 끝 개행)"]


# ---------------------------------------------------------------- 실행


def run_current():
    print("=== 현재본 게이트 (15.7) ===")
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
    rejected = load(".round3-baseline.json")     # 라운드 3가 기각한 판본(visual 0 · cell 0)
    r_rej = gate(rejected) + structure(rejected, rejected) + asset_checks(rejected)
    print("  기각본        : %s (%d건) %s" % ("fail" if r_rej else "PASS(무력)", len(r_rej), r_rej[:3]))

    # (a) 앵커 변조
    anchor_muts = []
    for target in CITED_BY_DOWNSTREAM + REVIEW_FIXES:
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

    # (c) 값 한 개 변조 — 본문 수치를 화면에 없는 값으로 바꾸면 걸려야 합니다.
    value_muts = []
    for old, sub in (("0.637", "0.687"), ("545.4", "545.9"), ("0.525", "0.535"),
                     ("0.704", "0.714"), ("814.2", "812.4")):
        mut = copy.deepcopy(new)
        hit = False
        for block in mut["body"]["flow"]:
            if block.get("type") == "visual" and old in block.get("body_md", ""):
                block["body_md"] = block["body_md"].replace(old, sub, 1)
                hit = True
                break
        value_muts.append(hit and len(asset_checks(mut)) > 0)

    # (d) 상태 라벨 한 개 변조
    label_mut = copy.deepcopy(new)
    for block in label_mut["body"]["flow"]:
        if block.get("type") == "visual" and "**[초안+검토]**" in block.get("body_md", ""):
            block["body_md"] = block["body_md"].replace("**[초안+검토]**", "**[초안 검토]**")
            break
    label_ok = len(asset_checks(label_mut)) > 0

    r_cur = gate(new) + asset_checks(new)
    print("  앵커 변조     : %d/%d fail" % (sum(anchor_muts), len(anchor_muts)))
    print("  용어 변조     : %d/%d fail" % (sum(term_muts), len(term_muts)))
    print("  수치 변조     : %d/%d fail" % (sum(value_muts), len(value_muts)))
    print("  상태 라벨 변조: %s" % ("fail" if label_ok else "PASS(무력)"))
    print("  현재본        : %s" % ("pass" if not r_cur else "FAIL %s" % r_cur[:3]))
    return bool(r_rej) and all(anchor_muts) and all(term_muts) and all(value_muts) \
        and label_ok and not r_cur


if __name__ == "__main__":
    bad = run_current()
    run_volume()
    ok = True
    if "--regress" in sys.argv:
        ok = run_regress()
    print("\n결과: 현재본 실패 %d건, 회귀 방향 %s" % (bad, "정상" if ok else "무력"))
    sys.exit(0 if (bad == 0 and ok) else 1)

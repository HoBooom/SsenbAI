#!/usr/bin/env python3
"""ML 15장 라운드 3 게이트 — 1~6절 (content-refinement §4 · §6).

실행:
    python3 checks/round3_gate.py            # 현재본 검사 (통과 시 exit 0)
    python3 checks/round3_gate.py --regress  # 회귀 방향 검증(기각본=fail, 변이=fail, 현재본=pass)

앵커는 편집 **전에** 만들었습니다. CITED_BY_DOWNSTREAM은 7~11절을 grep해
1~6절을 되짚는 지점에서, REVIEW_FIXES는 notes.md "되돌리지 말 것"에서 뽑았습니다.
앵커는 반드시 main flow 안에서 **유일 등장**해야 합니다 — 짧은 일반 토큰을
앵커로 쓰면 의미를 지는 문장을 지워도 다른 위치의 같은 토큰이 남아 게이트가
뚫립니다(라운드 3에서 5개 절이 실제로 이렇게 통과했습니다).
"""
import json, sys, glob, os, re, copy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SECTIONS = os.path.join(ROOT, "sections")
LESSON = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/explainability-fairness-robustness"
VIZ = os.path.join(LESSON, "visualizations")

# ---------------------------------------------------------------- 앵커

CITED_BY_DOWNSTREAM = {
    "global-local-explanations": [
        "원인·정당성·안전 승인",      # 15.7 "앞 절의 설명은 점수가 생긴 이유를"
        "(전역, global)",
        "(국소, local)",
    ],
    "permutation-pdp-ale": [
        "그 구간을 뒷받침하는 표본(support)",   # 15.11 "평균을 다시 엽니다"
    ],
    "shap-correlated-features": [
        "SHAP explainer를 실행하지 않습니다",   # 15.8 증거 있는 버전만 배포
    ],
    "sensitive-attributes-slice": [
        "(proxy, 대리 특징)",        # 15.8 slice_guardrail · 15.11 언어·권한 slice
        "분모와 구간(Wilson 구간)",
    ],
    "fairness-metrics-tradeoff": [
        "집단별 threshold(임곗값)",   # 15.8 "threshold를 바꾸더라도"
        "보정(calibration",           # 15.9 심의표 "calibration, slice"
    ],
    "robustness-model-card": [
        "안전장치 시험(guardrail 시험)",        # 15.7 stress test / fallback
        "위험 계약이자 release gate",           # 15.8 release=false
        "평균보다 최악 slice와 증거 공백",
    ],
}

REVIEW_FIXES = {
    "global-local-explanations": [],
    "permutation-pdp-ale": ["8회 섞기", "0.348"],
    "shap-correlated-features": [
        "SHAP explainer를 실행하지 않습니다",
        "SHAP을 실행하지 않은",
        "패키지가 미설치라 실제 실행 근거가 없음",
    ],
    "sensitive-attributes-slice": [
        "Adult의 역사적 소득 label은 이 한계를 배우는 데만 쓰며 개인 권리 결정에는 사용하지 않습니다",
        "어느 깊이까지 공개할지는 계산이 아니라 사람이 정합니다",
    ],
    "fairness-metrics-tradeoff": ["Fairlearn을 실행하지 않은"],
    "robustness-model-card": [
        "Adult 권리 결정과 WDBC 진단·치료·안전 승인은 금지하며",
        "생성 도구가 evidence나 사람 서명을 대신할 수 없습니다",
        "0.135",
        "CC BY 4.0으로 재사용할 수 있다는 사실은 고위험 권리 결정이나 임상 사용에 적합하다는 뜻이 아닙니다.",
    ],
}

# 절의 결정 변수 이름은 자산·셀과 한 낱말이어야 합니다.
# (라운드 3 FAIL: 15.5 본문만 '선발률'로 바뀌어 자산 22회·셀 14회의 '선택률'과 어긋남)
# (정본 낱말, 금지된 이탈 낱말) — 전부 자산·셀 실측으로 확정했습니다.
TERM_LOCK = {
    "global-local-explanations": [("검토자", "감사 담당자")],          # 자산 v1 검토자 7 / 감사 0
    "shap-correlated-features": [("배경", "기준 표본")],               # 자산 배경 14 / 셀 baseline 16
    "sensitive-attributes-slice": [("구간", "신뢰구간")],              # 자산 구간 24·Wilson 구간 / 신뢰구간 0
    "fairness-metrics-tradeoff": [("선택률", "선발률"),                # 자산 선택률 26 / 선발률 0
                                  ("오차 균등", "오차율")],            # 자산 오차 균등 11 / 오차율 0
    "robustness-model-card": [("공백", "빈칸")],                       # 자산 v1 공백 3 / 빈칸 0
}

# 소제목의 기술 낱말은 본문에서도 최소 1회 쓰여야 합니다(제목↔본문 낱말 단절 방지).
SUBHEAD_LINK = {
    "sensitive-attributes-slice": ["privacy"],
    "robustness-model-card": ["release gate"],
}

# ---------------------------------------------------------------- 계량


def parts(sec):
    """main(저자 산문+자산 해설), collapse, visual 수, text-only 산문을 반환."""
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
        elif t == "formula":
            main.append(b.get("note", "") + b.get("plain", ""))
    return "".join(main), "".join(coll), "".join(text_only), nvis


def load(stem, suffix):
    return json.load(open(os.path.join(SECTIONS, stem + suffix), encoding="utf-8"))


def stems():
    return sorted(
        os.path.basename(f)[: -len(".round3.json")]
        for f in glob.glob(os.path.join(SECTIONS, "0[1-6]-*.round3.json"))
    )


# ---------------------------------------------------------------- 게이트


def gate(sec, strict_unique=True):
    """실패 사유 목록을 반환합니다. 빈 리스트 = 통과."""
    fail = []
    main, _, _, nvis = parts(sec)
    sid = sec["id"]

    for s in CITED_BY_DOWNSTREAM[sid] + REVIEW_FIXES[sid]:
        n = main.count(s)
        if n == 0:
            fail.append("anchor lost: " + s[:44])
        elif strict_unique and n > 1:
            fail.append("anchor not unique (x%d): %s" % (n, s[:34]))

    hook = sec["body"]["flow"][0]["body_md"]
    if not hook.startswith('> <span data-color="emphasis">**어디에 쓰이나요?**</span> — '):
        fail.append("hook: 인용 블록 + emphasis 형식 아님")
    if '\n>\n> <span data-color="emphasis">**TL;DR**</span> — ' not in hook:
        fail.append("hook: TL;DR 줄 없음")
    if 'data-color="primary"' in hook:
        fail.append("hook: primary 토큰 잔존")

    for good, bad in TERM_LOCK.get(sid, []):
        if bad in main:
            fail.append("용어 이탈: 본문에 '%s' (자산·셀 정본은 '%s')" % (bad, good))

    # 블록 경계를 개행으로 이어야 소제목이 줄 첫머리에 옵니다(빈 문자열로 이으면 검사가 무력화됩니다).
    prose = "\n".join(b["body_md"] for b in sec["body"]["flow"] if b.get("type") == "text")
    for word in SUBHEAD_LINK.get(sid, []):
        heads = [l for l in prose.split("\n") if l.startswith("###") and word in l]
        if heads and prose.count(word) < 2:
            fail.append("소제목 낱말 고립: '%s' 가 제목에만 있음" % word)

    if nvis != 6:
        fail.append("visual 수 %d != 6" % nvis)
    return fail


def invariants(new, base):
    """비텍스트 블록·구조 계약 무변경."""
    fail = []

    def nontext(d):
        return [
            json.dumps(x, ensure_ascii=False, sort_keys=True)
            for x in d["body"]["flow"]
            if x.get("type") != "text"
        ]

    if new["id"] != base["id"]:
        fail.append("id 변경")
    if new["title"] != base["title"]:
        fail.append("title 변경")
    if new["binds_cells"] != base["binds_cells"]:
        fail.append("binds_cells 변경")
    if new["body"].get("citations") != base["body"].get("citations"):
        fail.append("citations 변경")
    if nontext(new) != nontext(base):
        fail.append("비텍스트 블록(visual/formula/collapse) 변경")
    return fail


def asset_checks(sec):
    """자산 실재 + 자산 해설이 인용한 소수가 화면에 있는지."""
    fail = []
    idx = {i["id"] for i in json.load(open(os.path.join(VIZ, "index.json"), encoding="utf-8"))["items"]}
    for b in sec["body"]["flow"]:
        if b.get("type") != "visual":
            continue
        vid = b["viz"]
        path = os.path.join(VIZ, vid + ".html")
        if vid not in idx:
            fail.append("index.json 미등록: " + vid)
        if not os.path.exists(path):
            fail.append("자산 파일 없음: " + vid)
            continue
        html = open(path, encoding="utf-8").read()
        for num in set(re.findall(r"-?\d+\.\d+", b.get("body_md", ""))):
            if num not in html:
                fail.append("화면에 없는 수치 %s (%s)" % (num, vid))
    return fail


def serialization(stem):
    path = os.path.join(SECTIONS, stem + ".round3.json")
    raw = open(path, "rb").read()
    out = (json.dumps(json.load(open(path, encoding="utf-8")), ensure_ascii=False, indent=2) + "\n").encode()
    return [] if raw == out else ["직렬화 불일치(indent=2 + 끝 개행)"]


# ---------------------------------------------------------------- 실행


def run_current():
    print("=== 현재본 게이트 ===")
    bad = 0
    for stem in stems():
        new, base = load(stem, ".round3.json"), load(stem, ".round3-baseline.json")
        f = gate(new) + invariants(new, base) + asset_checks(new) + serialization(stem)
        bad += len(f)
        print("  %-28s %s" % (new["id"][:28], "PASS" if not f else "FAIL " + str(f)))
    return bad


def run_volume():
    print("\n=== 분량 (두 수치 병기) ===")
    print("  %-28s %-22s %-22s %s" % ("절", "main(자산해설 포함)", "저자 산문(text only)", "분"))
    for stem in stems():
        new, base = load(stem, ".round3.json"), load(stem, ".round3-baseline.json")
        nm, nc, nt, nv = parts(new)
        bm, bc, bt, bv = parts(base)
        print(
            "  %-28s %5d→%5d (%+5.1f%%)  %5d→%5d (%+5.1f%%)  %5.2f→%5.2f"
            % (
                new["id"][:28],
                len(bm), len(nm), (len(nm) - len(bm)) / len(bm) * 100,
                len(bt), len(nt), (len(nt) - len(bt)) / len(bt) * 100,
                len(bm) / 600 + bv + 5, len(nm) / 600 + nv + 5,
            )
        )


def run_regress():
    """§6: 기각본=fail, 한 줄 변이=fail, 현재본=pass."""
    print("\n=== 회귀 방향 (기각본 fail / 변이 fail / 현재본 pass) ===")
    allok = True
    for stem in stems():
        new = load(stem, ".round3.json")
        rejected = load(stem, ".round3-baseline.json")   # 라운드 3가 기각한 판본(구 훅 형식)
        r_rej = gate(rejected)

        muts = []
        for target in CITED_BY_DOWNSTREAM[new["id"]] + REVIEW_FIXES[new["id"]]:
            mu = copy.deepcopy(new)
            for b in mu["body"]["flow"]:
                if b.get("type") in ("text", "visual") and target in b.get("body_md", ""):
                    b["body_md"] = b["body_md"].replace(target, "§MUT§")
                    break
            muts.append(len(gate(mu)) > 0)

        # 용어 변이: 정본 낱말을 이탈 낱말로 바꾸면 반드시 걸려야 함
        term_muts = []
        for good, bad in TERM_LOCK.get(new["id"], []):
            mu = copy.deepcopy(new)
            for b in mu["body"]["flow"]:
                if b.get("type") == "text" and good in b.get("body_md", ""):
                    b["body_md"] = b["body_md"].replace(good, bad)
            term_muts.append(len(gate(mu)) > 0)

        r_cur = gate(new)
        ok = bool(r_rej) and all(muts) and all(term_muts) and not r_cur
        allok &= ok
        print(
            "  %-28s 기각본=fail(%d) 앵커변이=%d/%d 용어변이=%d/%d 현재본=%s -> %s"
            % (new["id"][:28], len(r_rej), sum(muts), len(muts),
               sum(term_muts), len(term_muts), "pass" if not r_cur else "FAIL",
               "OK" if ok else "게이트 무력")
        )
        if r_rej:
            print("      기각본이 걸린 사유: %s" % r_rej[:3])
    return allok


if __name__ == "__main__":
    bad = run_current()
    run_volume()
    ok = True
    if "--regress" in sys.argv:
        ok = run_regress()
    print("\n결과: 현재본 실패 %d건, 회귀 방향 %s" % (bad, "정상" if ok else "무력"))
    sys.exit(0 if (bad == 0 and ok) else 1)

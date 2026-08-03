#!/usr/bin/env python3
"""ML 15장 라운드 3 게이트 — 10절 `case-vision-defect-risk` (content-refinement §4 · §6).

실행:
    python3 checks/gate-10.py             # 현재본 검사 (통과 시 exit 0)
    python3 checks/gate-10.py --regress   # 회귀 방향(기각본=fail, 값 변조=fail, 현재본=pass)

앵커는 **편집 전에** 7·8·9·11절을 읽고 만들었습니다. CITED_BY_DOWNSTREAM은 7·8절이
이 사례에 넘긴 계약(제조 검사 = 결함·센서 결합 위험 점수 → 안전 규칙과 작업자,
세 사례가 설명·공정성·강건성 실패를 막는다)에서, REVIEW_FIXES는 notes.md
"되돌리지 말 것"과 baseline이 이미 지키던 경계에서 뽑았습니다. 앵커는 main flow
안에서 **유일 등장**해야 합니다 — 짧은 일반 토큰을 앵커로 쓰면 의미를 지는 문장을
지워도 다른 위치의 같은 토큰이 남아 게이트가 뚫립니다.
"""
import copy
import json
import shutil
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SECTIONS = os.path.join(ROOT, "sections")
STAGING = os.path.join(ROOT, "staging")
LESSON = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/explainability-fairness-robustness"
VIZ = os.path.join(LESSON, "visualizations")

STEM = "10-case-vision-defect-risk"
SID = "case-vision-defect-risk"
VIZ_IDS = ["%s-v%d" % (SID, n) for n in (1, 2, 3, 4)]

# ---------------------------------------------------------------- 앵커

CITED_BY_DOWNSTREAM = [
    # 15.7 표: "제조 검사 | 결함·센서 결합 위험 점수 | 안전 규칙과 작업자"
    "센서를 합친 위험 점수",
    # 15.7 본문: "제조 검사에서는 이미지 신호와 센서를 합쳐 통과·재검사·정지를 정해야"
    "통과·재검사·정지",
    # 15.7 표의 다음 책임 주체 = 안전 규칙
    "안전 규칙은 모델의 위험 점수보다 먼저 판정합니다",
    # 15.7 표의 다음 책임 주체 = 작업자 (사람 승인 책임)
    "작업자와 품질 책임자가 승인",
    # 15.8 종결: "이어지는 세 사례는 ... 각각 어떤 설명·공정성·강건성 실패를 막는지"
    "설명·공정성·강건성",
    # baseline이 고정한 정책 임곗값 계약
    "0.80 이상이면 정지",
    "0.40 이상이면 재검사",
]

REVIEW_FIXES = [
    # illustrative 대 실측 경계 — 커밋 fixture임을 화면·본문 양쪽에 남깁니다
    "교육용 감사 fixture",
    # baseline: "낮은 위험도 무작위 감사 표본에 남깁니다"
    "무작위 감사 표본",
    # baseline: "교대조 차이를 작업자의 원인으로 단정하지 않고" — 부정문으로 유지
    "교대조 차이를 작업자 탓으로",
    # baseline: "설명은 ... 실제 결함 원인을 확정하지 않습니다"
    "원인을 확정하지 않습니다",
    # baseline: "lot·설비·날짜 단위 group/time split"
    "lot·설비·날짜",
    # fallback 한국어 표기 + 최초 등장 시 뜻풀이
    "대체 경로(fallback",
]

# 본문 낱말이 자산·셀 정본과 어긋나면 실패합니다.
TERM_LOCK = [
    ("통과", "합격"),
    ("재검사", "재촬영"),
    ("정지", "중단"),
    ("결합 위험 점수", "융합 위험 점수"),
    ("검출기", "탐지기"),
    ("신뢰도", "확신도"),
    ("놓친 불량", "미검출 불량"),
    ("센서 고장", "센서 이상"),
    ("온도 한계", "온도 상한"),
    ("교대조", "근무조"),
    ("감사 표본", "감사 샘플"),
]

# 본문이 인용하는 값은 반드시 해당 자산 화면에 있어야 합니다(결함 ②③).
CITED_VALUES = {
    SID + "-v1": ["0.120", "0.619", "0.927", "0.593", "0.40", "0.80",
                  "unit_176", "unit_177", "unit_178",
                  "64.0", "68.9", "72.5", "1.10", "1.85", "2.60",
                  "통과", "재검사", "정지", "결합 위험 점수"],
    SID + "-v2": ["0.064", "0.761", "0.927", "78.0", "79.2", "31", "12", "11",
                  "unit_178", "unit_179", "unit_180",
                  "센서 고장", "온도 한계", "위험 점수", "도달 안 함",
                  "그 밖에는 통과 — 여기서 판정이 끝납니다", "안전 규칙 미적용",
                  "첫 일치 사유 기준"],
    SID + "-v3": ["55", "19", "8", "18", "0.500", "0.750",
                  "L1", "L2", "주간", "야간", "불량", "비율"],
    SID + "-v4": ["31", "10", "37", "23", "113", "148", "30", "11", "15",
                  "181", "미확정", "release_allowed"],
}

# 본문이 인용하는 값 중 셀 출력에도 있어야 하는 것(결함 ③ — 화면 밖 인용 금지)
CITED_IN_CELLS = ["0.120", "0.619", "0.927", "0.064", "0.761",
                  "unit_176", "unit_177", "unit_178", "unit_179", "unit_180",
                  "181", "55", "19", "31", "37", "113", "148", "30",
                  "release_allowed"]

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

    # 라운드 3 (3): 개념 영역이 시각자료 + 실습 그룹을 갖는다.
    if nvis != 4:
        fail.append("visual 수 %d != 4" % nvis)
    if sec["binds_cells"] != [c["id"] for c in cells()]:
        fail.append("binds_cells가 staging 셀 순서와 불일치")
    if len(text_only) < 6:
        fail.append("본문 text 블록 %d개 (소제목 서술 부족)" % len(text_only))
    if len(main) > 6000:
        fail.append("main flow %d자 (상한 6000)" % len(main))
    if "심의" in main:
        fail.append("'심의' 잔존")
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
        if re.search(r'https?://', html):
            fail.append("외부 참조 (%s)" % vid)
        root = re.search(r":root\s*\{(.*?)\}", html, re.S)
        allowed = set(re.findall(r"#[0-9a-fA-F]{3,8}\b", root.group(1)))
        stray = [h for h in set(re.findall(r"#[0-9a-fA-F]{6}\b", html)) if h not in allowed]
        if stray:
            fail.append("토큰 밖 inline hex %s (%s)" % (stray[:4], vid))
        # 5) viewBox는 자산 안에서 한 종류여야 합니다(표 기반 자산은 0개).
        if len(set(re.findall(r'viewBox="([^"]*)"', html))) > 1:
            fail.append("viewBox 여러 종류 (%s)" % vid)
        # 6) 접근성 계약
        if 'aria-pressed' not in html:
            fail.append("aria-pressed 없음 (%s)" % vid)
    return fail


def cell_checks(sec):
    """블록 계약 + 본문 인용값의 셀 출력 존재 + static_output 실측 일치."""
    fail = []
    data = cells()
    if len(data) != 10:
        fail.append("셀 %d개 != 10" % len(data))
    expected_ids = ["nb-%s-intro" % SID, "%s-situation" % SID, "%s-approach" % SID,
                    "%s-structure" % SID, "%s-prompt" % SID, "ml-15-10-defect-risk-gate",
                    "%s-bridge" % SID, "ml-15-10-sensor-fusion-audit",
                    "%s-reading" % SID, "%s-pitfalls" % SID]
    if [c["id"] for c in data] != expected_ids:
        fail.append("10셀 흐름 id·순서가 규약과 다름")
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
        if "data/vision_defect_cases.csv" not in full:
            fail.append("%s: 커밋 CSV를 읽지 않음" % cell["id"])
        outputs += variant["static_output"] + "\n"
        # 실제 실행과 문자 단위 일치
        script = os.path.join("/tmp", "gate10-%s.py" % cell["id"])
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


ACTIONS = {"pass": "통과", "recheck": "재검사", "stop": "정지"}
# 이 문장은 "점수 분기를 먼저 완결한" 정책을 말합니다 — 안전 우선 정책으로 채점하면 안 됩니다.
FLIP_MARKERS = ("점수 분기를 먼저", "점수 분기부터", "완결형", "판정이 끝납니다",
                "판정이 끝나고", "미도달", "미적용", "닿지도")


def _recompute():
    """CSV + 첫 코드 셀에 고정된 상수로 유닛별 결론을 다시 셉니다.

    게이트가 문자열 존재만 보면 결론이 반대로 뒤집혀도 통과합니다(라운드 3 [critical]
    사례). 그래서 화면·본문이 주장하는 결론을 정본 자료에서 독립적으로 재계산합니다.
    """
    import numpy as np
    import pandas as pd

    full = next(c for c in cells() if c["id"] == "ml-15-10-defect-risk-gate")
    code = full["implementations"][0]["variants"]["easy"]["full_solution"]
    intercept = float(re.search(r"FUSED_INTERCEPT = (-?[\d.]+)", code).group(1))
    coef = {k: float(v) for k, v in re.findall(r'"(\w+)": (-?[\d.]+)',
                                               re.search(r"FUSED_COEF = \{(.*?)\}", code, re.S).group(1))}
    temp_limit = float(re.search(r"TEMP_LIMIT = ([\d.]+)", code).group(1))
    stop_risk = float(re.search(r"STOP_RISK = ([\d.]+)", code).group(1))
    recheck_risk = float(re.search(r"RECHECK_RISK = ([\d.]+)", code).group(1))

    frame = pd.read_csv(os.path.join(LESSON, "data", "vision_defect_cases.csv"),
                        float_precision="round_trip")
    z = intercept + sum(w * frame[name] for name, w in coef.items())
    risk = 1.0 / (1.0 + np.exp(-z))

    def score_only(r):
        return "stop" if r >= stop_risk else ("recheck" if r >= recheck_risk else "pass")

    safety_first, terminal = {}, {}
    for index, row in frame.iterrows():
        r = float(risk[index])
        if row["sensor_fault"] or row["temp_c"] >= temp_limit:
            safety_first[row["unit_id"]] = "stop"
        else:
            safety_first[row["unit_id"]] = score_only(r)
        terminal[row["unit_id"]] = score_only(r)
    risks = {row["unit_id"]: round(float(risk[i]), 3) for i, row in frame.iterrows()}

    safety = frame["sensor_fault"] | (frame["temp_c"] >= temp_limit)
    counts = {
        "stops_total": int(sum(1 for v in safety_first.values() if v == "stop")),
        "by_fault": int(frame["sensor_fault"].sum()),
        "by_temp": int((~frame["sensor_fault"] & (frame["temp_c"] >= temp_limit)).sum()),
        "by_risk": int(((~safety) & (risk >= stop_risk)).sum()),
        "safety_stops": int(safety.sum()),
        "order_effect": int((risk[safety] < stop_risk).sum()),
    }
    return risks, safety_first, terminal, counts


def _sentences(text):
    return [s for s in re.split(r"(?<=\.)\s+|\n+", text) if s.strip()]


def logic_checks(sec):
    """M1 — 유닛별 결론과 집계 수치를 CSV에서 재계산해 화면·본문과 대조합니다."""
    fail = []
    risks, safety_first, terminal, counts = _recompute()

    texts = [("본문", b.get("body_md", "")) for b in sec["body"]["flow"]
             if b.get("type") in ("text", "visual")]
    for block in sec["body"]["flow"]:
        if block.get("type") != "visual":
            continue
        html = open(os.path.join(VIZ, block["viz"] + ".html"), encoding="utf-8").read()
        notes = re.search(r"var NOTES=(\[.*?\]);", html, re.S)
        if notes:
            for note in json.loads(notes.group(1)):
                texts.append((block["viz"], note))

    for where, text in texts:
        for sentence in _sentences(text):
            for unit in sorted(set(re.findall(r"unit_\d+", sentence))):
                if unit not in risks:
                    fail.append("%s: 존재하지 않는 유닛 %s" % (where, unit))
                    continue
                flipped = any(m in sentence for m in FLIP_MARKERS)
                expected = ACTIONS[(terminal if flipped else safety_first)[unit]]
                said = [w for w in ("통과", "재검사", "정지") if w in sentence]
                if said:
                    last = max(said, key=sentence.rfind)
                    if last != expected:
                        fail.append("%s: %s 결론 '%s' != 실측 '%s' — %s"
                                    % (where, unit, last, expected, sentence[:46]))
                for num in re.findall(r"위험[^\d]{0,4}(\d\.\d{3})", sentence):
                    if abs(float(num) - risks[unit]) > 5e-4:
                        fail.append("%s: %s 위험 %s != 실측 %.3f" % (where, unit, num, risks[unit]))

    v2 = open(os.path.join(VIZ, SID + "-v2.html"), encoding="utf-8").read()
    for label, value in (("라인 정지", counts["stops_total"]), ("위험 점수", counts["by_risk"]),
                         ("센서 고장", counts["by_fault"]), ("온도 한계", counts["by_temp"])):
        if "%s %d" % (label, value) not in v2 and "%s %d건" % (label, value) not in v2:
            fail.append("v2 집계 '%s %d'가 화면과 불일치" % (label, value))
    if "안전 규칙으로 선 %d건 중 %d건" % (counts["safety_stops"], counts["order_effect"]) not in v2:
        fail.append("v2 순서 효과 집계 불일치 (실측 %d 중 %d)"
                    % (counts["safety_stops"], counts["order_effect"]))
    return fail


def table_checks():
    """M7 — typed outputs[] 의 table 값을 실제 실행 stdout과 토큰 단위로 대조합니다.

    stream 만 실행 대조하면 table 은 검증 대상 밖으로 남아 값 하나를 바꿔도 통과합니다.
    """
    fail = []
    for cell in cells():
        if cell["type"] != "code":
            continue
        variant = cell["implementations"][0]["variants"]["easy"]
        script = os.path.join("/tmp", "gate10-tbl-%s.py" % cell["id"])
        open(script, "w", encoding="utf-8").write(variant["full_solution"])
        result = subprocess.run(["python3", script], cwd=LESSON, capture_output=True, text=True)
        os.unlink(script)
        if result.returncode != 0:
            fail.append("%s: 실행 실패(table 대조 불가)" % cell["id"])
            continue
        lines = result.stdout.splitlines()
        for output in variant["outputs"]:
            if output["type"] != "table":
                continue
            for row in output["rows"]:
                key = str(row[0])
                hits = [ln for ln in lines if key in ln]
                if not hits:
                    fail.append("%s: table 행 키 '%s'가 출력에 없음" % (cell["id"], key))
                    continue
                tokens = set()
                for line in hits:
                    for token in line.replace("(", " ").replace(")", " ").split():
                        tokens.add(token)
                        if "=" in token:
                            tokens.add(token.split("=", 1)[1])
                for value in row[1:]:
                    if isinstance(value, bool):
                        forms = [str(value)]
                    elif isinstance(value, float):
                        forms = ["%.3f" % value, "%.2f" % value, "%.1f" % value, repr(value)]
                    else:
                        forms = [str(value)]
                    if not any(form in tokens for form in forms):
                        fail.append("%s: table 값 %r가 '%s' 출력 줄에 없음"
                                    % (cell["id"], value, key))
    return fail


def serialization():
    fails = []
    for path in (os.path.join(SECTIONS, STEM + ".round3.json"),
                 os.path.join(STAGING, "notebook-%s.json" % SID),
                 os.path.join(STAGING, "vizindex-%s.json" % SID)):
        raw = open(path, "rb").read()
        out = (json.dumps(json.load(open(path, encoding="utf-8")), ensure_ascii=False, indent=2) + "\n").encode()
        if raw != out:
            fails.append("직렬화 불일치: " + os.path.basename(path))
    return fails


def vizindex():
    """staging 등록 조각이 배치된 자산과 1:1인지. index.json은 읽지도 쓰지도 않습니다."""
    fails = []
    items = json.load(open(os.path.join(STAGING, "vizindex-%s.json" % SID), encoding="utf-8"))
    if [i["id"] for i in items] != VIZ_IDS:
        fails.append("vizindex 조각의 id 목록이 %s가 아님" % VIZ_IDS)
    for item in items:
        if item["bound_section"] != SID:
            fails.append("bound_section 불일치: " + item["id"])
        if item["asset"] != item["id"] + ".html":
            fails.append("asset 파일명 불일치: " + item["id"])
        if item["type"] != "interactive":
            fails.append("type이 interactive가 아님: " + item["id"])
    return fails


# ---------------------------------------------------------------- 실행


def run_current():
    print("=== 현재본 게이트 (15.10) ===")
    new, base = load(".round3.json"), load(".round3-baseline.json")
    fails = (gate(new) + structure(new, base) + asset_checks(new)
             + cell_checks(new) + logic_checks(new) + table_checks()
             + vizindex() + serialization())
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

    # (a) 앵커 변조 — 앵커 문자열 하나만 지웁니다.
    anchor_muts = []
    for target in CITED_BY_DOWNSTREAM + REVIEW_FIXES:
        mut = copy.deepcopy(new)
        for block in mut["body"]["flow"]:
            if block.get("type") in ("text", "visual") and target in block.get("body_md", ""):
                block["body_md"] = block["body_md"].replace(target, "§MUT§")
                break
        anchor_muts.append(len(gate(mut)) > 0)

    # (b) 용어 변조 — 정본 낱말 하나를 흔한 오기로 바꿉니다.
    term_muts = []
    for good, bad in TERM_LOCK:
        mut = copy.deepcopy(new)
        for block in mut["body"]["flow"]:
            if block.get("type") in ("text", "visual") and good in block.get("body_md", ""):
                block["body_md"] = block["body_md"].replace(good, bad)
        term_muts.append(len(gate(mut)) > 0)

    # (c) 값 한 개 변조 — 본문 수치를 화면에 없는 값으로 바꾸면 걸려야 합니다.
    value_muts = []
    for old, sub in (("0.619", "0.629"), ("0.927", "0.937"), ("0.064", "0.074"),
                     ("0.761", "0.771"), ("0.593", "0.583"), ("0.750", "0.755"),
                     ("68.9", "69.9")):
        mut = copy.deepcopy(new)
        hit = False
        for block in mut["body"]["flow"]:
            if block.get("type") == "visual" and old in block.get("body_md", ""):
                block["body_md"] = block["body_md"].replace(old, sub, 1)
                hit = True
                break
        value_muts.append((old, hit and len(asset_checks(mut)) > 0))

    # (d) 상태 라벨 한 개 변조
    label_mut = copy.deepcopy(new)
    for block in label_mut["body"]["flow"]:
        if block.get("type") == "visual" and "**[점수 분기를 먼저 두면]**" in block.get("body_md", ""):
            block["body_md"] = block["body_md"].replace("**[점수 분기를 먼저 두면]**", "**[점수 분기 우선]**")
            break
    label_ok = len(asset_checks(label_mut)) > 0

    # (e) 셀 출력 변조 — static_output 한 글자를 바꾸면 실측 대조가 걸려야 합니다.
    nb_path = os.path.join(STAGING, "notebook-%s.json" % SID)
    backup = nb_path + ".gatebak"
    shutil.copyfile(nb_path, backup)
    data = json.load(open(nb_path, encoding="utf-8"))
    for cell in data:
        if cell["type"] == "code":
            variant = cell["implementations"][0]["variants"]["easy"]
            variant["static_output"] = variant["static_output"].replace("113", "114", 1)
            break
    open(nb_path, "w", encoding="utf-8").write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    cell_mut_ok = len(cell_checks(new)) > 0
    shutil.move(backup, nb_path)

    # (f) M1 — 결론 반전. 문자열은 전부 남아 있고 판정만 반대로 뒤집습니다.
    #     라운드 3 [critical](v2 상태 4가 unit_179를 통과로 적었던 사고)과 같은 계열입니다.
    m1 = []
    for target, sub in (
        # 안전 우선 정책에서 unit_176의 결론을 반대로
        ("**[통과]** unit_176은 온도 64.0도·진동 1.10에서 결합 위험 0.120이라 통과합니다.",
         "**[통과]** unit_176은 온도 64.0도·진동 1.10에서 결합 위험 0.120이라 정지합니다."),
        # 라운드 3 [critical] 그대로 — 안전 우선 정책 문장에서 unit_179를 통과라고 적음
        ("**[센서 고장]** unit_179는 결합 위험 0.064로 통과 대역이지만 첫 단에서 정지합니다.",
         "**[센서 고장]** unit_179는 결합 위험 0.064로 통과 대역이라 첫 단을 지나 통과합니다."),
    ):
        mut = copy.deepcopy(new)
        hit = False
        for block in mut["body"]["flow"]:
            if block.get("type") == "visual" and target in block.get("body_md", ""):
                block["body_md"] = block["body_md"].replace(target, sub, 1)
                hit = True
                break
        m1.append(hit and len(logic_checks(mut)) > 0)

    # (g) M7 — typed outputs[] 의 table 값 한 개 변조.
    nb_path2 = os.path.join(STAGING, "notebook-%s.json" % SID)
    backup2 = nb_path2 + ".m7bak"
    shutil.copyfile(nb_path2, backup2)
    data2 = json.load(open(nb_path2, encoding="utf-8"))
    for cell in data2:
        if cell["id"] == "ml-15-10-defect-risk-gate":
            cell["implementations"][0]["variants"]["easy"]["outputs"][1]["rows"][1][5] = 0.620
            break
    open(nb_path2, "w", encoding="utf-8").write(json.dumps(data2, ensure_ascii=False, indent=2) + "\n")
    m7_ok = len(table_checks()) > 0
    shutil.move(backup2, nb_path2)

    r_cur = gate(new) + asset_checks(new) + logic_checks(new) + table_checks()
    print("  M1 결론 반전  : %d/%d fail" % (sum(m1), len(m1)))
    print("  M7 표 값 변조 : %s" % ("fail" if m7_ok else "PASS(무력)"))
    print("  앵커 변조     : %d/%d fail" % (sum(anchor_muts), len(anchor_muts)))
    print("  용어 변조     : %d/%d fail" % (sum(term_muts), len(term_muts)))
    print("  수치 변조     : %d/%d fail  %s" % (sum(1 for _, ok in value_muts if ok),
                                              len(value_muts),
                                              [old for old, ok in value_muts if not ok] or ""))
    print("  상태 라벨 변조: %s" % ("fail" if label_ok else "PASS(무력)"))
    print("  셀 출력 변조  : %s" % ("fail" if cell_mut_ok else "PASS(무력)"))
    print("  현재본        : %s" % ("pass" if not r_cur else "FAIL %s" % r_cur[:3]))
    return (bool(r_rej) and all(anchor_muts) and all(term_muts)
            and all(ok for _, ok in value_muts) and label_ok and cell_mut_ok
            and all(m1) and m7_ok and not r_cur)


if __name__ == "__main__":
    bad = run_current()
    run_volume()
    ok = True
    if "--regress" in sys.argv:
        ok = run_regress()
    print("\n결과: 현재본 실패 %d건, 회귀 방향 %s" % (bad, "정상" if ok else "무력"))
    sys.exit(0 if (bad == 0 and ok) else 1)

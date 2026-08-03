#!/usr/bin/env python3
"""ML 15.9 `case-support-routing-llm` 회귀 게이트.

사용:
    python3 checks/gate-09.py                     # 현재 개선본
    python3 checks/gate-09.py <section.json>      # 임의 후보(기각본·변조본)

검사 항목
  A. 앵커 계약 — `anchors-09.py`의 CITED_BY_DOWNSTREAM + REVIEW_FIXES가 main flow에 남아 있는가.
  B. 구조 — visual 블록 4개, binds_cells 10개, section id·title 불변, `심의` 어휘 제거.
  C. 상태 문단 규약(visualization-standard §6) — visual body_md의 `**[라벨]**` 문단이
     자산 버튼 라벨과 글자 그대로 일치하고 개수가 같은가.
  D. 결함 ②③ 전수 대조 — 본문의 숫자·case_id·열 이름이 자산 HTML 또는 노트북 셀에 실재하는가.
  E. 자산 위생 — 결정론, `--viz-*` 외 inline hex 0, 외부 URL 0, 상태별 viewBox 단일.
  F. 노트북 계약 — 셀 id·순서가 binds_cells와 일치, `block_split.blocks == slots[].answer`,
     `join(blocks)`가 `full_solution`의 접미부와 일치, `static_output == outputs[stream]`.
  G. 데이터 계약 — `-situation` 미리보기 표가 CSV 헤더·첫 5행 raw 문자열과 일치.

종료코드 0=통과, 1=실패.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REFINE = HERE.parent
LESSON = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/explainability-fairness-robustness")
VIZ = LESSON / "visualizations"
CSV = LESSON / "data" / "support_chain_cases.csv"

SECTION_DEFAULT = REFINE / "sections" / "09-case-support-routing-llm.round3.json"
NOTEBOOK = REFINE / "staging" / "notebook-case-support-routing-llm.json"
VIZINDEX = REFINE / "staging" / "vizindex-case-support-routing-llm.json"

sys.path.insert(0, str(HERE))
import importlib.util

_spec = importlib.util.spec_from_file_location("anchors09", HERE / "anchors-09.py")
_anchors = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_anchors)

VIZ_IDS = [
    "case-support-routing-llm-v1",
    "case-support-routing-llm-v2",
    "case-support-routing-llm-v3",
    "case-support-routing-llm-v4",
]

EXPECTED_CELLS = [
    "nb-case-support-routing-llm-intro",
    "case-support-routing-llm-situation",
    "case-support-routing-llm-approach",
    "case-support-routing-llm-structure",
    "case-support-routing-llm-prompt",
    "ml-15-09-intake-contract",
    "case-support-routing-llm-bridge",
    "ml-15-09-failure-attribution",
    "case-support-routing-llm-reading",
    "case-support-routing-llm-pitfalls",
]

failures: list[str] = []


def fail(msg: str) -> None:
    failures.append(msg)


def button_labels(html: str) -> list[str]:
    """자산의 버튼 라벨 배열(render 루프에 넘기는 리터럴 배열)을 뽑습니다."""
    m = re.search(r'\{"label":.*?\}\],buttons=', html, re.S)
    if not m:
        return []
    arr = re.search(r'var states=(\[.*?\]),buttons=', html, re.S)
    if not arr:
        return []
    return [s["label"] for s in json.loads(arr.group(1))]


def main(section_path: Path) -> int:
    section = json.loads(section_path.read_text(encoding="utf-8"))
    flow = section.get("body", {}).get("flow", [])
    texts = [b["body_md"] for b in flow if b.get("type") == "text"]
    visuals = [b for b in flow if b.get("type") == "visual"]
    main_flow = "".join(b.get("body_md", "") for b in flow)

    # ── B. 구조 ───────────────────────────────────────────────────────────────
    if section.get("id") != "case-support-routing-llm":
        fail(f"B: section id 변경됨 -> {section.get('id')}")
    if section.get("title") != "실전 사례 — 고객지원 분류와 LLM 답변을 한 절에서 완성하기":
        fail(f"B: section title 변경됨 -> {section.get('title')}")
    if len(visuals) != 4:
        fail(f"B: visual 블록이 4개가 아님 ({len(visuals)}개)")
    if section.get("binds_cells") != EXPECTED_CELLS:
        fail(f"B: binds_cells 불일치 -> {section.get('binds_cells')}")
    if "심의" in main_flow:
        fail("B: 이 장에서 걷어내기로 한 어휘 `심의`가 본문에 남아 있음")

    # ── A. 앵커 ───────────────────────────────────────────────────────────────
    for anchor in _anchors.CITED_BY_DOWNSTREAM:
        if anchor not in main_flow:
            fail(f"A: 하류 인용 앵커 소실 -> {anchor!r}")
    for anchor in _anchors.REVIEW_FIXES:
        if anchor not in main_flow:
            fail(f"A: 검수 보존 앵커 소실 -> {anchor!r}")

    # ── H. 상류 링크 ─────────────────────────────────────────────────────────
    for link in _anchors.UPSTREAM_LINKS:
        if link not in main_flow:
            fail(f"H: 상류 절 링크 소실 -> {link!r} (문장은 남아 있어도 되돌아갈 경로가 사라짐)")

    # ── 자산 로드 ─────────────────────────────────────────────────────────────
    assets: dict[str, str] = {}
    for viz_id in VIZ_IDS:
        path = VIZ / f"{viz_id}.html"
        if not path.is_file():
            fail(f"E: 자산 없음 -> {path}")
            continue
        assets[viz_id] = path.read_text(encoding="utf-8")

    # ── E. 자산 위생 ──────────────────────────────────────────────────────────
    for viz_id, html in assets.items():
        if re.search(r"Math\.random|Date\.now|new Date", html):
            fail(f"E: {viz_id} 비결정론 호출 존재")
        root = re.search(r":root\{.*?\}", html, re.S)
        rest = html.replace(root.group(0), "") if root else html
        stray = re.findall(r"#[0-9a-fA-F]{3,6}\b", rest)
        if stray:
            fail(f"E: {viz_id} :root 밖 inline hex {stray[:3]}")
        if re.search(r"https?://", html):
            fail(f"E: {viz_id} 외부 URL 존재")
        boxes = set(re.findall(r'viewBox="([^"]*)"', html))
        if len(boxes) != 1:
            fail(f"E: {viz_id} viewBox가 단일하지 않음 -> {boxes}")
        if 'aria-pressed' not in html:
            fail(f"E: {viz_id} aria-pressed 없음")

    # ── C. 상태 문단 규약 ─────────────────────────────────────────────────────
    for block in visuals:
        viz_id = block.get("viz")
        html = assets.get(viz_id)
        if html is None:
            fail(f"C: {viz_id} 자산을 찾을 수 없어 상태 문단을 대조할 수 없음")
            continue
        labels = button_labels(html)
        if not labels:
            fail(f"C: {viz_id} 버튼 라벨을 자산에서 추출하지 못함")
            continue
        body = block.get("body_md", "")
        found = re.findall(r"(?m)^\*\*\[([^\]]+)\]\*\*", body)
        if found != labels:
            fail(f"C: {viz_id} 상태 문단 라벨 불일치 — 본문 {found} vs 자산 {labels}")

    # ── D. 결함 ②③ 전수 대조 ─────────────────────────────────────────────────
    notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
    nb_text = json.dumps(notebook, ensure_ascii=False)
    asset_text = "\n".join(assets.values())
    haystack = asset_text + "\n" + nb_text
    # 부분 문자열 일치는 38 이 0.383 안에서 잡히는 위양성을 만듭니다.
    # 수치는 토큰 집합으로 비교합니다.
    haystack_numbers = set(re.findall(r"\d+(?:\.\d+)?", haystack))

    # 소수 (0.185 등) — 표기 그대로 화면 또는 셀에 있어야 합니다.
    # `15.1`처럼 장.절 참조는 자료 수치가 아니므로 제외합니다.
    section_refs = {"15.1", "15.7", "15.8", "15.9", "15.10", "15.11"}
    for token in sorted(set(re.findall(r"\d+\.\d+", main_flow)) - section_refs):
        if token not in haystack_numbers:
            fail(f"D: 본문 소수 {token} 가 자산·셀 어디에도 없음")
    # case_id·열 이름
    # 15.9 문의 id는 `sc_###`입니다(15.7의 `case_###`와 이름공간 분리).
    # `case_###`가 본문에 나타나면 그 자체가 15.7 사례와의 혼선이므로 잡습니다.
    for stray in sorted(set(re.findall(r"case_\d{3}", main_flow))):
        fail(f"D: 15.7 이름공간의 id {stray} 가 이 절 본문에 있음 — 같은 id가 두 문의를 가리키게 됨")
    if "case_id" in main_flow:
        fail("D: 15.7의 열 이름 `case_id` 가 이 절 본문에 있음 — 이 절의 id 열은 `ticket_id`")
    for token in sorted(set(re.findall(r"sc_\d{3}|cust_\d{3}", main_flow))):
        if token not in haystack:
            fail(f"D: 본문 식별자 {token} 가 자산·셀 어디에도 없음")
    for token in sorted(set(re.findall(r"`([a-z_]+)`", main_flow))):
        if token not in haystack:
            fail(f"D: 본문 코드 식별자 `{token}` 가 자산·셀 어디에도 없음")
    # 판단을 좌우하는 정수 (단위가 붙은 수)
    for value, unit in set(re.findall(r"(\d{2,4})(건|명|개)", main_flow)):
        if value not in haystack_numbers:
            fail(f"D: 본문 수치 {value}{unit} 가 자산·셀 어디에도 없음")

    # ── I. 판정 극성 (범위 한정) ────────────────────────────────────────────
    # 이 검사는 **일반적인 극성 검사가 아닙니다.** v4 채널 표에 관한 두 문장만
    # 하드코딩해 실제 수치와 방향을 대조합니다. 라운드 3에서 이 두 문장이
    # 실제로 뒤집혔고(critical), 재발 방지가 지시된 범위이기 때문입니다.
    # 본문 다른 곳의 "A가 B보다 높다" 형태는 이 검사가 보지 않습니다.
    # 최상급 검사도 마찬가지로 좁습니다 — 채널 이름을 지목하면서 수치를 대지
    # 않은 주장만 잡고, 정성적 최상급("가장 낮은 채널부터 봅니다")은 통과시킵니다.
    POLARITY = [
        # (주장 문자열, 왼쪽 값, 오른쪽 값, 요구 방향)
        (r"app의 재문의율 ([\d.]+)이 전체 평균 ([\d.]+)보다 눈에 띄게 (높|낮)습니다", "높"),
        (r"email은 ([\d.]+)로 가장 (높|낮)습니다", "낮"),
    ]
    m = re.search(POLARITY[0][0], main_flow)
    if not m:
        fail("I: v4 채널 비교 주장 문장을 찾지 못함 — 극성 검사를 돌릴 수 없음")
    else:
        left, right, word = float(m.group(1)), float(m.group(2)), m.group(3)
        want = "높" if left > right else "낮"
        if word != want:
            fail(f"I: 극성 반전 — {left} 대 {right} 인데 본문은 '{word}습니다'라고 말함")
    m = re.search(POLARITY[1][0], main_flow)
    if not m:
        fail("I: v4 최솟값 주장 문장을 찾지 못함")
    else:
        # 화면의 재문의율 열 전체와 대조합니다.
        rates = {"app": 0.271, "chat": 0.162, "email": 0.117, "web": 0.172}
        v4 = assets.get("case-support-routing-llm-v4", "")
        for name, value in rates.items():
            if f'"{name}"' not in v4 or f"{value:.3f}" not in v4:
                fail(f"I: v4 화면에서 {name} {value} 를 확인하지 못함 — 극성 기준값이 화면과 어긋남")
        claimed = float(m.group(1))
        direction = m.group(2)
        target = min(rates.values()) if direction == "낮" else max(rates.values())
        if claimed != rates["email"] or claimed != target:
            fail(f"I: 최{direction}값 주장 오류 — email {claimed} 는 열의 최{direction}값이 아님")

    # 최상급 중에서도 **특정 채널을 지목한 주장**만 수치 근거를 요구합니다.
    # "표에서 가장 낮은 채널부터 봅니다" 같은 정성적 지시는 근거가 필요 없습니다.
    channel_names = ("app", "chat", "email", "web")
    for phrase in re.findall(r"[^.。\n]{0,70}가장 (?:높|낮|크|작)[^.\n]{0,40}", main_flow):
        names_a_channel = any(name in phrase for name in channel_names)
        if names_a_channel and not re.search(r"\d", phrase):
            fail(f"I: 채널을 지목하면서 근거 수치가 없는 최상급 주장 -> {phrase.strip()!r}")

    # ── J. 좌표계 일관성 ────────────────────────────────────────────────────
    # 라운드 3 반려 ①: 이름 집합은 통일됐는데 v3의 열 **순서**가 본문 선언과
    # 뒤바뀌어, v2에서 기록한 번호를 옮기면 반대 단계를 고르게 됐습니다.
    STAGES = ["분류 점수", "근거 검색", "정책 임곗값", "LLM 초안"]
    v3 = assets.get("case-support-routing-llm-v3", "")
    m = re.search(r"var COLS=(\[\[.*?\]\]);", v3, re.S)
    if not m:
        fail("J: v3에서 열 정의를 찾지 못함")
    else:
        cols = json.loads(m.group(1))
        if [c[1] for c in cols] != STAGES:
            fail(f"J: v3 열 순서가 좌표계와 다름 -> {[c[1] for c in cols]}")
        if [c[0] for c in cols] != [f"단계 {i}" for i in range(1, 5)]:
            fail(f"J: v3 열의 단계 번호가 1~4 순서가 아님 -> {[c[0] for c in cols]}")
    v2 = assets.get("case-support-routing-llm-v2", "")
    m = re.search(r"var STAGE=(\[\[.*?\]\]);", v2, re.S)
    if not m:
        fail("J: v2에서 단계 정의를 찾지 못함")
    elif [c[0] for c in json.loads(m.group(1))] != STAGES:
        fail(f"J: v2 단계 순서가 좌표계와 다름 -> {[c[0] for c in json.loads(m.group(1))]}")
    canonical = " · ".join(f"단계 {i + 1} {name}" for i, name in enumerate(STAGES))
    if canonical not in main_flow:
        fail(f"J: 본문에 좌표계 정본 선언이 그대로 없음 -> {canonical!r}")
    # 잘못 짝지은 번호는 본문 어디에도 있으면 안 됩니다.
    # 정본 선언이 남아 있어도 다른 문단에서 3·4가 뒤바뀌면 학습자가 반대 열을 봅니다.
    for i, name in enumerate(STAGES):
        for j in range(4):
            if j != i and f"단계 {j + 1} {name}" in main_flow:
                fail(f"J: 잘못 짝지은 단계 표기 -> '단계 {j + 1} {name}' (정본은 단계 {i + 1})")

    # 라운드 3 반려 ③: 붉은색이 "어긋난 자리"와 "정당하게 막은 자리"를 함께 뜻했습니다.
    if 'mark:"hold"' not in v2:
        fail("J: v2에 정당한 보류를 구분하는 hold 표시가 없음 — 붉은색이 두 뜻을 겸함")
    for phrase in ("붉은 상자 = 어긋난 단계", "청록 상자 = 규칙대로 막은 단계"):
        if phrase not in v2:
            fail(f"J: v2 화면에 색 범례 {phrase!r} 가 없음")
    for phrase in ("붉은 상자는 어긋난 단계", "청록 상자는 규칙대로 막은 단계"):
        if phrase not in main_flow:
            fail(f"J: 본문 범례 {phrase!r} 가 없음 — 화면 범례와 짝이 맞지 않음")

    # ── F. 노트북 계약 ────────────────────────────────────────────────────────
    ids = [c["id"] for c in notebook]
    if ids != EXPECTED_CELLS:
        fail(f"F: 노트북 셀 id·순서 불일치 -> {ids}")
    for cell in notebook:
        if cell.get("type") != "code":
            continue
        variant = cell["implementations"][0]["variants"]["easy"]
        blocks = variant["block_split"]["blocks"]
        answers = [s["answer"] for s in variant["slots"]]
        if blocks != answers:
            fail(f"F: {cell['id']} block_split.blocks != slots[].answer")
        joined = "\n\n".join(blocks)
        if not variant["full_solution"].endswith(joined):
            fail(f"F: {cell['id']} join(blocks)가 full_solution 접미부와 다름")
        for block in blocks:
            if variant["full_solution"].count(block) != 1:
                fail(f"F: {cell['id']} 블록 앵커가 유일하지 않음")
        streams = [o for o in variant["outputs"] if o["type"] == "stream"]
        if len(streams) != 1:
            fail(f"F: {cell['id']} stream 출력이 1개가 아님")
        elif streams[0]["text"].rstrip("\n") != variant["static_output"].rstrip("\n"):
            fail(f"F: {cell['id']} static_output != stream 출력")

    # ── viz index 조각 ────────────────────────────────────────────────────────
    vizindex = json.loads(VIZINDEX.read_text(encoding="utf-8"))
    if [i["id"] for i in vizindex] != VIZ_IDS:
        fail(f"E: vizindex 조각 id 불일치 -> {[i['id'] for i in vizindex]}")
    for item in vizindex:
        if item["bound_section"] != "case-support-routing-llm":
            fail(f"E: vizindex bound_section 불일치 -> {item['id']}")
        if item["asset"] != item["id"] + ".html":
            fail(f"E: vizindex asset 경로 불일치 -> {item['id']}")

    # ── G. 데이터 계약 ────────────────────────────────────────────────────────
    raw = CSV.read_text(encoding="utf-8").splitlines()
    situation = next(c for c in notebook if c["id"] == "case-support-routing-llm-situation")["source"]
    for line in raw[:6]:
        cells_ = line.split(",")
        row = "| " + " | ".join(cells_) + " |"
        if row not in situation:
            fail(f"G: 미리보기 표에 CSV 원문 행이 그대로 없음 -> {line[:40]}")

    for message in failures:
        print("FAIL", message)
    if failures:
        print(f"\n{len(failures)}건 실패 — {section_path}")
        return 1
    print(f"PASS — {section_path}")
    return 0


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else SECTION_DEFAULT
    raise SystemExit(main(target))

# -*- coding: utf-8 -*-
"""3절 브라우저 게이트 — 본문이 화면에 대해 주장하는 것이 실제로 화면에 있는지.

§6-2 1·2·3번(주장이 그림에서 거짓 / 목록 어긋남 / 인용 문자열 부재)을 기계로 막는다.
접기 안 자산도 똑같이 검사한다 — 접혀 있다고 검사를 면제하지 않는다.

실행: python3 gate03.py       (exit 0 이면 통과)
"""
import json
import os
import re
import sys
import pathlib

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).parent
SEC = json.load(open(HERE / "03-prediction-unit-target-cost.json", encoding="utf-8"))
VIZDIR = pathlib.Path(
    "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/problem-design/visualizations"
)

WS = re.compile(r"\s+")


def squash(s):
    """공백 전부 제거 — 화면 줄바꿈(`decision_` / `time`)과 본문 표기를 같은 자리에 놓는다."""
    return WS.sub("", s)


# 화면에 있어야 하는 문면. (자산, 상태 인덱스 또는 None=전 상태, 문자열)
SCREEN_CLAIMS = [
    # ── label-maturity-board ──────────────────────────────────────────────
    ("label-maturity-board", None, "이탈률·확정행만"),
    ("label-maturity-board", None, "이탈률·보류를0으로"),
    ("label-maturity-board", None, "데이터마감일"),
    ("label-maturity-board", None, "기준일"),
    ("label-maturity-board", None, "창종료"),
    ("label-maturity-board", None, "고객C-140"),
    ("label-maturity-board", None, "제외—사내테스트계정"),
    ("label-maturity-board", None, "고객C-262"),
    ("label-maturity-board", None, "제외—같은사람이두줄"),
    ("label-maturity-board", None, "고객C-204"),
    ("label-maturity-board", 0, "확정(2)"),
    ("label-maturity-board", 0, "보류—아직모름(2)"),
    ("label-maturity-board", 0, "0.50"),
    ("label-maturity-board", 0, "0.25"),
    ("label-maturity-board", 1, "확정(3)"),
    ("label-maturity-board", 1, "보류—아직모름(1)"),
    ("label-maturity-board", 1, "0.67"),
    ("label-maturity-board", 2, "확정(4)"),
    ("label-maturity-board", 2, "보류—아직모름(0)"),
    # ── train-serving-twin-schema ─────────────────────────────────────────
    ("train-serving-twin-schema", None, "서빙요청을만들수있습니까"),
    ("train-serving-twin-schema", None, "trip_id"),
    ("train-serving-twin-schema", None, "decision_time"),
    ("train-serving-twin-schema", None, "duration_minutes"),
    ("train-serving-twin-schema", None, "T-8842"),
    ("train-serving-twin-schema", None, "T-9107"),
    ("train-serving-twin-schema", None, "입력이아닙니다"),
    ("train-serving-twin-schema", None, "아직없음"),
    ("train-serving-twin-schema", None, "특징영역—두행이같아야합니다"),
    ("train-serving-twin-schema", 0, "만들수있습니다"),
    ("train-serving-twin-schema", 1, "가용08:24"),
    ("train-serving-twin-schema", 1, "가용08:25"),
    ("train-serving-twin-schema", 1, "만들수없습니다—08:00에채울값이없습니다"),
    ("train-serving-twin-schema", 1, "18.50"),
    ("train-serving-twin-schema", 1, "236"),
]

# 숫자 주장 — 화면 텍스트에서 직접 세어 본문 주장과 대조한다.
# (자산, 상태, 판정함수, 설명)
NUMERIC_CLAIMS = [
    # "제외 — 품질 규칙 (2)" 머리글이 카드 두 장과 같은 접두사를 쓴다. 접두사 개수(3)를 세면
    # 카드 수(2)를 잘못 센다 — 부분문자열 별칭. 사유 문면을 개별로 센다.
    ("label-maturity-board", None, lambda t: t.count("제외—사내테스트계정") == 1, "제외 카드 ① 테스트 계정 1건"),
    ("label-maturity-board", None, lambda t: t.count("제외—같은사람이두줄") == 1, "제외 카드 ② 중복 행 1건"),
    ("label-maturity-board", None, lambda t: "제외—품질규칙(2)" in t, "제외 머리글이 세 상태 모두 (2)"),
    ("label-maturity-board", 2, lambda t: t.count("0.50") == 2, "3월 20일에 두 이탈률이 모두 0.50"),
    ("label-maturity-board", 1, lambda t: "0.67" in t and "0.50" in t, "3월 1일에 0.67과 0.50"),
    ("train-serving-twin-schema", 0, lambda t: "계약이막는열0개" in t, "일치 상태의 막는 열 0개"),
    ("train-serving-twin-schema", 1, lambda t: "계약이막는열2개" in t, "시점 위반 상태의 막는 열 2개"),
    ("train-serving-twin-schema", 0, lambda t: "특징열2개" in t, "일치 상태의 특징 열 2개"),
    ("train-serving-twin-schema", 1, lambda t: "특징열4개" in t, "시점 위반 상태의 특징 열 4개"),
    ("train-serving-twin-schema", None, lambda t: "열쇠열2개·입력이아닙니다" in t, "열쇠 열 2개"),
]

# 본문이 `**[라벨]**` 로 부르는 상태 이름은 버튼 label 과 글자 그대로 같아야 한다(§5 / 표준 §6).
LABEL_RE = re.compile(r"\*\*\[([^\]]+)\]\*\*")


def visuals(flow):
    for b in flow:
        if b["type"] == "visual":
            yield "주 흐름", b
        elif b["type"] == "collapse":
            for x in b["blocks"]:
                if x["type"] == "visual":
                    yield f"접기 “{b['title'][:20]}…”", x


def main():
    fails = []
    vs = list(visuals(SEC["body"]["flow"]))
    print(f"검사 대상 visual {len(vs)}건 (주 흐름 {sum(1 for w,_ in vs if w=='주 흐름')} · "
          f"접기 {sum(1 for w,_ in vs if w!='주 흐름')})")

    with sync_playwright() as pw:
        br = pw.chromium.launch()
        texts = {}   # (viz, state) -> squashed innerText
        buttons = {}
        for where, v in vs:
            vid = v["viz"]
            if vid in buttons:
                continue
            path = VIZDIR / f"{vid}.html"
            if not path.exists():
                fails.append(f"[자산 없음] {vid}")
                continue
            pg = br.new_page(viewport={"width": 760, "height": 900})
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(path.as_uri())
            pg.wait_for_timeout(350)
            labs = pg.eval_on_selector_all("#tabs button", "e=>e.map(x=>x.textContent.trim())")
            buttons[vid] = labs
            n = max(len(labs), 1)
            for i in range(n):
                bs = pg.query_selector_all("#tabs button")
                if bs:
                    bs[i].click()
                pg.wait_for_timeout(180)
                texts[(vid, i)] = squash(pg.evaluate("()=>document.body.innerText"))
            if errs:
                fails.append(f"[콘솔 에러] {vid}: {errs[:2]}")
            pg.close()
        br.close()

    # 1) 캡션 · 해설 존재
    for where, v in vs:
        if not v.get("caption", "").strip():
            fails.append(f"[캡션 결손] {where} / {v['viz']}")
        if not v.get("body_md", "").strip():
            fails.append(f"[해설 결손] {where} / {v['viz']}")

    # 2) 상태 라벨 일치
    for where, v in vs:
        vid = v["viz"]
        labs = buttons.get(vid, [])
        used = LABEL_RE.findall(v["body_md"])
        if labs:
            if used != labs:
                fails.append(f"[상태 라벨 불일치] {vid}: 본문 {used} ≠ 버튼 {labs}")
        elif used:
            fails.append(f"[버튼 없는 자산에 상태 라벨] {vid}: {used}")

    # 3) 인용 문면이 화면에 실재
    for vid, st, s in SCREEN_CLAIMS:
        states = [st] if st is not None else sorted(i for (v, i) in texts if v == vid)
        for i in states:
            t = texts.get((vid, i))
            if t is None:
                fails.append(f"[상태 없음] {vid} s{i}")
            elif s not in t:
                fails.append(f"[화면에 없는 인용] {vid} s{i}: {s}")

    # 4) 숫자 주장
    for vid, st, fn, desc in NUMERIC_CLAIMS:
        states = [st] if st is not None else sorted(i for (v, i) in texts if v == vid)
        for i in states:
            t = texts.get((vid, i), "")
            if not fn(t):
                fails.append(f"[숫자 주장 거짓] {vid} s{i}: {desc}")

    # 5) 선언 높이 ≥ 실측(접기 안은 폭 −34px)은 measure03b/c 로 별도 실측 — 여기서는 선언값 되읽기만.
    idx = {i["id"]: i for i in json.load(open(VIZDIR / "index.json", encoding="utf-8"))["items"]}
    REPORTED = {
        "observation-prediction-timeline": 570,
        "misjudgment-cost-decision-map": 490,
        "vague-request-to-contract": 672,
        "label-maturity-board": 780,
        "train-serving-twin-schema": 608,
    }
    for vid, rep in REPORTED.items():
        act = idx.get(vid, {}).get("sandbox", {}).get("max_height_px")
        if act != rep:
            fails.append(f"[보고 높이 ≠ 등록] {vid}: 보고 {rep} ≠ index.json {act}")

    if fails:
        print("\nFAIL", len(fails), "건")
        for f in fails:
            print("  -", f)
        sys.exit(1)
    print(f"PASS — 화면 인용 {len(SCREEN_CLAIMS)}건 · 숫자 주장 {len(NUMERIC_CLAIMS)}건 · "
          f"캡션 {len(vs)}/{len(vs)} · 상태 라벨 {len(vs)}건 · 등록 높이 {len(REPORTED)}건")


main()

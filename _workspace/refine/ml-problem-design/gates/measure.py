# -*- coding: utf-8 -*-
"""리더 계량자 — ML 1장. concept.json 또는 스테이징 절 JSON 하나를 받는다.

세는 자는 gate01.py `visible()` 과 같다 — 태그·마크다운 기호·공백을 뺀 '보이는 글자'.
`code` 블록의 `code`·`explanation_md` 와 `caption` 은 분량 지표에서 제외한다
(캡션을 분량에 넣으면 지울 유인이 생겨 6절에서 캡션 5건이 소실된 사고가 있었다).

usage:
  python3 measure.py                       # concept.json 전 절
  python3 measure.py <path.json>           # 절 스테이징 하나 또는 concept.json
"""
import json
import os
import re
import sys

CONCEPT = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/problem-design/concept.json"
_MD = re.compile(r"<[^>]+>|[*`|#>\[\]()_~-]|\s")
visible = lambda s: len(_MD.sub("", s))

FIELDS = ("body_md", "note")   # explanation_md 는 code 블록 전용 → 코드 제거 후 0


def walk(flow):
    """(주 흐름 글자, 접기 안 글자, visual 수, code 수, 접기 수, 캡션 수)"""
    main = coll = 0
    nvis = ncode = ncoll = ncap = 0
    for b in flow:
        if b["type"] == "collapse":
            ncoll += 1
            for ib in b["blocks"]:
                for k in FIELDS + ("explanation_md",):
                    if ib.get(k):
                        coll += visible(ib[k])
                if ib["type"] == "visual":
                    nvis += 1
                    if ib.get("caption"):
                        ncap += 1
                if ib["type"] == "code":
                    ncode += 1
        else:
            for k in FIELDS + ("explanation_md",):
                if b.get(k):
                    main += visible(b[k])
            if b["type"] == "visual":
                nvis += 1
                if b.get("caption"):
                    ncap += 1
            if b["type"] == "code":
                ncode += 1
    return main, coll, nvis, ncode, ncoll, ncap


def minutes(main, nvis, ncells):
    return main / 600 + nvis * 1.0 + ncells * 2.5


def report(sections):
    tot = 0.0
    rows = []
    for i, s in enumerate(sections, 1):
        flow = s["body"].get("flow") or []
        main, coll, nvis, ncode, ncoll, ncap = walk(flow)
        cells = len(s.get("binds_cells") or [])
        m = minutes(main, nvis, cells)
        tot += m
        rows.append((i, s["id"], main, coll, nvis, ncode, ncoll, ncap, cells, m, len(flow)))
    w = max(len(r[1]) for r in rows)
    print(f"{'#':>2} {'id':<{w}} {'주흐름':>6} {'접기':>6} {'viz':>3} {'code':>4} "
          f"{'접기#':>5} {'캡션':>4} {'셀':>3} {'블록':>4} {'분':>6}")
    for i, sid, main, coll, nvis, ncode, ncoll, ncap, cells, m, nb in rows:
        print(f"{i:>2} {sid:<{w}} {main:>6} {coll:>6} {nvis:>3} {ncode:>4} "
              f"{ncoll:>5} {ncap:>4} {cells:>3} {nb:>4} {m:>6.1f}")
    print(f"\n장 합계 {tot:.1f}분 · 절 평균 {tot / len(rows):.1f}분")
    print(f"주 흐름 총 {sum(r[2] for r in rows):,}자 · 접기 총 {sum(r[3] for r in rows):,}자 · "
          f"viz {sum(r[4] for r in rows)} · 캡션 {sum(r[7] for r in rows)} · "
          f"code {sum(r[5] for r in rows)} · 셀 {sum(r[8] for r in rows)}")
    return tot


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else CONCEPT
    d = json.load(open(path, encoding="utf-8"))
    secs = d["sections"] if "sections" in d else [d]
    report(secs)

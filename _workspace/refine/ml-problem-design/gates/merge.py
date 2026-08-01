# -*- coding: utf-8 -*-
"""스테이징 7절 → `concept.json` 병합. **리더 전용 — 절 저자는 실행하지 않는다.**

병합은 리더가 단독으로 한다(여러 에이전트가 `concept.json`을 동시에 고치면 충돌한다).
이 스크립트는 다음을 강제한다.

1. **편집 직전 백업을 먼저 만든다** — `git checkout`으로 되돌리는 사고를 막는 유일한 수단이다.
   `_workspace/content/**`는 대부분 미커밋 워킹트리 상태라 `git checkout`은 남의 미커밋 작업까지 지운다.
2. **섹션 `id`·`title`·순서는 원본을 유지한다** — 스테이징에서 바뀌었으면 병합을 중단한다.
3. **형식을 실측한다** — 원본 파일에서 `(indent, 끝 개행)`을 되읽어 그대로 쓴다.
   표를 믿지 않는다(파일마다 다르고, 일반화가 두 번의 사고를 냈다).
4. **쓰기 전후로 불변식을 센다** — 섹션 수·viz 배치 수·캡션 수·주 흐름 code 수.

usage:
  python3 merge.py --dry-run    # 무엇이 바뀌는지만 출력(기본)
  python3 merge.py --apply      # 실제 병합
"""
import json
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = "/Users/hobongs/Desktop/SsenbAI"
SEC = os.path.join(HERE, "..", "sections")
CONCEPT = os.path.join(ROOT, "_workspace/content/ml/problem-design/concept.json")

ORDER = [
    "what-is-machine-learning",
    "when-ml-is-needed",
    "prediction-unit-target-cost",
    "regression-classification-ranking",
    "same-data-different-outputs",
    "learning-without-labels",
    "baselines-and-success-criteria",
]

EXPECT_VIZ = 33
EXPECT_CAPTION = 33


def fmt_of(path):
    """그 파일에서 (indent, 끝 개행)을 실측한다. 표를 믿지 않는다."""
    raw = open(path, encoding="utf-8").read()
    d = json.loads(raw)
    for ind in (1, 2, 4, None):
        for nl in (False, True):
            if json.dumps(d, ensure_ascii=False, indent=ind) + ("\n" if nl else "") == raw:
                return ind, nl, raw
    raise SystemExit(f"형식 실측 실패: {path} — 왕복 동일한 (indent, 개행) 조합이 없다")


def counts(sections):
    nviz = ncap = ncode_main = ncoll = 0

    def walk(bs, depth):
        nonlocal nviz, ncap, ncode_main, ncoll
        for b in bs:
            if b["type"] == "collapse":
                ncoll += 1
                walk(b["blocks"], depth + 1)
            else:
                if b["type"] == "visual":
                    nviz += 1
                    if (b.get("caption") or "").strip():
                        ncap += 1
                if b["type"] == "code" and depth == 0:
                    ncode_main += 1

    for s in sections:
        walk(s["body"].get("flow") or [], 0)
    return nviz, ncap, ncode_main, ncoll


def main():
    apply = "--apply" in sys.argv
    ind, nl, raw_before = fmt_of(CONCEPT)
    cur = json.loads(raw_before)

    if [s["id"] for s in cur["sections"]] != ORDER:
        raise SystemExit("concept.json 섹션 순서가 기대와 다르다 — 중단")

    staged = []
    for i, sid in enumerate(ORDER, 1):
        p = os.path.join(SEC, f"{i:02d}-{sid}.json")
        s = json.load(open(p, encoding="utf-8"))
        orig = cur["sections"][i - 1]
        if s["id"] != orig["id"]:
            raise SystemExit(f"{i}절 id 변경됨: {orig['id']} → {s['id']} — 중단")
        if s["title"] != orig["title"]:
            raise SystemExit(f"{i}절 title 변경됨 — 중단\n  원본: {orig['title']}\n  스테이징: {s['title']}")
        if "binds_cells" in s:
            raise SystemExit(f"{i}절에 binds_cells가 되살아났다 — concept-only 위반, 중단")
        staged.append(s)

    b_viz, b_cap, b_code, b_coll = counts(cur["sections"])
    a_viz, a_cap, a_code, a_coll = counts(staged)

    print(f"섹션 7개 · id·title 전건 일치 · binds_cells 0")
    print(f"viz 배치   {b_viz} → {a_viz}   (기대 {EXPECT_VIZ})")
    print(f"캡션       {b_cap} → {a_cap}   (기대 {EXPECT_CAPTION})")
    print(f"주 흐름 code {b_code} → {a_code}   (기대 0)")
    print(f"접기       {b_coll} → {a_coll}")

    bad = []
    if a_viz != EXPECT_VIZ:
        bad.append(f"viz 배치 {a_viz}건 (기대 {EXPECT_VIZ})")
    if a_cap != EXPECT_CAPTION:
        bad.append(f"캡션 {a_cap}건 (기대 {EXPECT_CAPTION})")
    if a_code != 0:
        bad.append(f"주 흐름 code {a_code}건 — 이 장은 코드 영역 없음")
    if bad:
        raise SystemExit("불변식 위반 — 중단\n  " + "\n  ".join(bad))

    out = dict(cur)
    out["sections"] = staged
    new_raw = json.dumps(out, ensure_ascii=False, indent=ind) + ("\n" if nl else "")

    if not apply:
        print(f"\n[dry-run] 쓰지 않았다. 바이트 {len(raw_before):,} → {len(new_raw):,}")
        print("실제 병합: python3 merge.py --apply")
        return 0

    bak = CONCEPT + f".mybak-{time.strftime('%Y%m%d-%H%M%S')}"
    shutil.copy2(CONCEPT, bak)
    open(CONCEPT, "w", encoding="utf-8").write(new_raw)

    # 되읽어 확인한다 — 스크립트가 중단되면 아무것도 저장되지 않으므로 파일을 다시 읽어야 안다
    back = json.load(open(CONCEPT, encoding="utf-8"))
    v, c, cd, cl = counts(back["sections"])
    assert [s["id"] for s in back["sections"]] == ORDER
    assert (v, c, cd) == (EXPECT_VIZ, EXPECT_CAPTION, 0)
    print(f"\n병합 완료. 백업: {os.path.basename(bak)}")
    print(f"되읽기 확인 — 섹션 7 · viz {v} · 캡션 {c} · 주 흐름 code {cd} · 접기 {cl}")
    print(f"바이트 {len(raw_before):,} → {len(new_raw):,}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

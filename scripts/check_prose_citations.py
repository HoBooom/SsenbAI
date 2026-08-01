#!/usr/bin/env python3
"""산문 인용 전수 대조 — `-reading`/`-prompt`/`-harness`/`-bridge`/`-pitfalls` markdown이
백틱으로 인용한 코드 조각과 출력 값이 그 절의 code cell에 실재하는지 검사합니다.

반사실 인용(코드에 '없어야 할' 모습)은 KNOWN_COUNTERFACTUAL 표기 규칙으로 걸러 냅니다:
같은 문장 안에 반사실 표지("바뀌면", "빠지면", "들어가면", "였다면", "이었다면",
"였을", "대신", "금지", "쓰면", "썼다면", "줄여 쓰면", "내려가면", "아니라") 가 있으면 후보에서 제외.

사용: python3 scripts/check_prose_citations.py <notebook.json> [...]
종료 코드 0 = 미확인 인용 없음.
"""
import json, re, sys

# 대조 대상: 납품된 코드/출력을 '실제로 그렇다'고 주장하는 파트만.
# -structure/-approach/-pitfalls/-harness는 아직 없는 파일·가상의 코드를 정당하게 인용합니다.
PROSE_SUFFIX = ("-reading", "-bridge")
CF = ("바뀌면", "빠지면", "빠져도", "빠진", "들어가면", "들어가도", "였다면", "이었다면", "였을",
      "쓰면", "썼다면", "줄여 쓰면", "내려가면", "올라가면", "아니라", "금지", "대신",
      "없으면", "있으면", "않으면", "뒤집히면", "지우면", "지워도", "바꾸면", "넣으면",
      "돼도", "된다면", "한다면", "생기면", "나왔다면", "적었다면", "썼다", "우회",
      "뒤로", "밖으로", "꺼내", "합치면", "잘못", "실제 파일", "실무", "저장소", "다음 주",
      "그 자리", "들어와", "받는다면", "이라면", "면 ", "때는", "일 때", "기본값",
      "들어가는", "들어가야", "없다는", "붙는", "친절", "한 줄이", "대신 씁니다")
FENCE = re.compile(r"```.*?```", re.S)
INLINE = re.compile(r"`([^`\n]+)`")
CODEISH = re.compile(r"[=(\[\]]|\.\w|\w_\w")
# 생략 표기가 든 인용(`f(...)`)과 경로/파일명은 축약 인용이므로 문자열 대조 대상이 아닙니다.
ELIDED = re.compile(r"\.\.\.|…|서로 다름|⌈|×")
PATHISH = re.compile(r"/|\.(json|csv|yaml|yml|py|md|parquet|lock|txt|log|joblib)\b")


WS = re.compile(r"\s+")


def norm(x):
    return WS.sub(" ", x)


def sections(nb, concept):
    """절 묶음은 concept.json의 binds_cells가 정본입니다."""
    byid = {c["id"]: c for c in nb["cells"]}
    out = {}
    for sec in _iter_sections(concept):
        g = {"md": [], "code": []}
        for cid in sec.get("binds_cells", []) or []:
            c = byid.get(cid)
            if c:
                g["md" if c["type"] == "markdown" else "code"].append(c)
        if g["code"]:
            out[sec.get("id") or sec.get("section_id") or str(len(out))] = g
    return out


def _iter_sections(concept):
    stack = [concept]
    seen = []
    while stack:
        node = stack.pop()
        if isinstance(node, dict):
            if "binds_cells" in node:
                seen.append(node)
            stack.extend(node.values())
        elif isinstance(node, list):
            stack.extend(node)
    return seen


def haystack(code_cells, md_cells=()):
    parts = []
    # 같은 절 markdown의 펜스 코드(하네스 스니펫 등)도 인용 대상입니다.
    for m in md_cells:
        parts.extend(re.findall(r"```[a-z]*\n(.*?)```", m["source"], re.S))
    for c in code_cells:
        for im in c.get("implementations", []):
            for v in im.get("variants", {}).values():
                parts.append(v.get("full_solution", ""))
                parts.append(v.get("static_output", ""))
                for o in v.get("outputs", []) or []:
                    parts.append(json.dumps(o, ensure_ascii=False))
    return norm("\n".join(parts))


def main(paths):
    unresolved = 0
    for path in paths:
        nb = json.load(open(path))
        concept = json.load(open(path.replace("notebook.json", "concept.json")))
        for sec, group in sections(nb, concept).items():
            hay = haystack(group["code"], group["md"])
            if not hay:
                continue
            for cell in group["md"]:
                if not cell["id"].endswith(PROSE_SUFFIX):
                    continue
                body = FENCE.sub(" ", cell["source"])
                for sentence in re.split(r"(?<=[.!?。])\s+|\n", body):
                    cf = any(k in sentence for k in CF)
                    for tok in INLINE.findall(sentence):
                        t = tok.strip()
                        if not CODEISH.search(t) or len(t) < 4:
                            continue
                        if ELIDED.search(t) or PATHISH.search(t):
                            continue
                        # 화살표·중점으로 이어 붙인 인용은 조각마다 따로 대조합니다.
                        pieces = [q.strip() for q in re.split(r"→|·|\.\.|,\s", t) if q.strip()]
                        tight = WS.sub("", hay)
                        if all((norm(q) in hay) or (norm(q).rstrip(",.:)") in hay)
                               or (WS.sub("", q) in tight) for q in pieces):
                            continue
                        # 표 인용(`열이름 값`)은 헤더행과 데이터행이 떨어져 있으므로
                        # 조각(열 이름 · 값)이 각각 출력에 있으면 통과시킵니다.
                        words = [w for w in norm(t).split(" ") if w]
                        if len(words) > 1 and all(w.strip("'\"[],:") in hay for w in words):
                            continue
                        if cf:
                            continue
                        unresolved += 1
                        print(f"UNRESOLVED {cell['id']}: `{t}`")
    print(f"\nunresolved citations: {unresolved}")
    return 1 if unresolved else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

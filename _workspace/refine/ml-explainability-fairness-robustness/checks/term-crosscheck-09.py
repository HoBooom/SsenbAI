#!/usr/bin/env python3
"""ML 15.9 도메인 명사 전수 대조.

본문(text 블록)에서만 쓰이고 화면(자산 HTML)·실습 셀 어디에도 없는 한국어 도메인
명사를 찾습니다. 다른 절에서 이 검사로 이탈 5건이 나왔기 때문에 절마다 돌립니다.

    python3 checks/term-crosscheck-09.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REFINE = HERE.parent
LESSON = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/explainability-fairness-robustness")

SECTION = REFINE / "sections" / "09-case-support-routing-llm.round3.json"
NOTEBOOK = REFINE / "staging" / "notebook-case-support-routing-llm.json"
VIZ_IDS = [f"case-support-routing-llm-v{i}" for i in range(1, 5)]

# 신규 저자 산문(text 블록)에 등장하는 도메인 명사 전수.
TERMS = [
    "문의", "접수 시점", "위험 점수", "자동 답변", "초안", "검토", "상담원", "이관",
    "환불 확정", "법률 판단", "계정 잠금 해제", "개인정보", "처리 코드", "이관 사유",
    "국소 설명", "고객", "근거 검색", "근거 문서", "임곗값", "정책", "재문의",
    "색인", "채널", "자동 처리율", "support", "문의 수",
    "프롬프트", "사람 승인", "비용", "분류", "체인", "manifest", "snapshot", "스키마",
    "누수", "보류", "점수", "특징", "색인 갱신",
]

# 8절이 화면에 세운 운영 어휘를 9절 산문이 이어받는 자리가 있습니다.
# 그 항목은 이 장 안에서 이미 화면에 있으므로 대조 대상 화면을 두 절로 넓힙니다.
CROSS_SECTION_VIZ = [f"ops-harness-repo-structure-v{i}" for i in range(1, 5)] + \
                    [f"ml-as-tool-in-ai-systems-v{i}" for i in range(1, 5)]


# 이 장에서 폐기하기로 한 동의어. 존재해야 할 용어만 보는 검사는 잔존을 못 봅니다.
# (실제 사고: `-prompt` 셀에 `자동 답변율`이 남아 "이탈 0건" 뒤에 숨었습니다.)
DEPRECATED = {
    "자동 답변율": "자동 처리율",   # 15.7과 이 절이 함께 쓰는 이름
    "심의": "(이 장에서 걷어냄)",
    "다섯 단계": "네 단계",         # 좌표계 통일
    "다섯 상자": "네 단계",
}


def check_deprecated() -> list[str]:
    """산문·시각자료 해설·자산·셀 네 표면 모두에서 폐기 동의어 잔존을 봅니다."""
    section = json.loads(SECTION.read_text(encoding="utf-8"))
    surfaces = {
        "절 본문": json.dumps(section, ensure_ascii=False),
        "셀": NOTEBOOK.read_text(encoding="utf-8"),
    }
    for viz in VIZ_IDS:
        surfaces[viz] = (LESSON / "visualizations" / f"{viz}.html").read_text(encoding="utf-8")
    hits = []
    for term, replacement in DEPRECATED.items():
        for name, body in surfaces.items():
            if term in body:
                hits.append(f"{name}: 폐기 용어 {term!r} 잔존 (→ {replacement})")
    return hits


def main() -> int:
    section = json.loads(SECTION.read_text(encoding="utf-8"))
    flow = section["body"]["flow"]
    prose = "".join(b["body_md"] for b in flow if b["type"] == "text")
    visual_bodies = "".join(b["body_md"] for b in flow if b["type"] == "visual")
    assets = "\n".join((LESSON / "visualizations" / f"{v}.html").read_text(encoding="utf-8") for v in VIZ_IDS)
    cross = "\n".join((LESSON / "visualizations" / f"{v}.html").read_text(encoding="utf-8") for v in CROSS_SECTION_VIZ)
    cells = json.dumps(json.loads(NOTEBOOK.read_text(encoding="utf-8")), ensure_ascii=False)

    rows, orphans = [], []
    for term in TERMS:
        if term not in prose:
            rows.append((term, "산문에 없음", "-", "-", "목록 갱신 필요"))
            orphans.append(term)
            continue
        on_screen = term in assets
        on_cross = term in cross
        in_cells = term in cells
        in_viz_body = term in visual_bodies
        verdict = "OK" if (on_screen or in_cells) else ("OK(7·8절 화면)" if on_cross else "이탈")
        if verdict == "이탈":
            orphans.append(term)
        rows.append((term, "있음", "O" if on_screen else ("7·8" if on_cross else "-"),
                     "O" if in_cells else "-",
                     verdict + ("" if on_screen else " (이 절 시각자료 해설: %s)" % ("O" if in_viz_body else "-"))))

    width = max(len(r[0]) for r in rows) + 2
    print(f"{'용어':<{width}} {'산문':<8} {'자산':<5} {'셀':<5} 판정")
    for r in rows:
        print(f"{r[0]:<{width}} {r[1]:<8} {r[2]:<5} {r[3]:<5} {r[4]}")
    print()
    dead = check_deprecated()
    print("폐기 동의어 잔존:", "0건" if not dead else "")
    for line in dead:
        print("  FAIL", line)

    if orphans:
        print("이탈:", ", ".join(orphans))
    if orphans or dead:
        return 1
    print(f"이탈 0건 / 전수 {len(rows)}건 · 폐기 동의어 0건")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ml/decision-trees 8.6 `policy-tree-review` 개선분 회귀 게이트.

  python3 checks/gate-decision-trees.py [section.json]

`content-refinement` §4(하류 인용 계약)·§6(반려 판본이 실패해야 게이트가 산 것)을 따른다.
검사 축 5개:
  A. CITED_BY_DOWNSTREAM — 상류 절이 이 절을 지목하며 쓰는 문면
  B. REVIEW_FIXES        — notes.md 검수 이력 + 이번 라운드 수정분
  C. 금지어              — 폐기된 낱말·빈도 주장
  D. 판정 극성           — 통과/탈락, 이하/이상, 왼쪽/오른쪽 같은 대립쌍이 뒤집히면 실패
  E. 항목 수 수사        — "세 항목"류 수 표현을 **자산 소스에서 센 값**과 대조
  F. 불변식              — id·binds_cells·citations·viz id·직렬화

수집 범위에 **caption을 포함한다**(1·2라운드 게이트가 caption을 빼 두어 화면에 없는 항목을
약속하는 캡션이 통과한 사고가 있었다 — figcaption은 그림 바로 아래 학습자에게 출력된다).
"""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SECTION = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "sections" / "decision-trees.json"
BASE = SECTION.with_name("decision-trees.baseline.json")
VIZ_SRC = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/decision-trees/visualizations/src")

NUM_WORD = {1: "한", 2: "두", 3: "세", 4: "네", 5: "다섯", 6: "여섯", 7: "일곱", 8: "여덟"}


def collect(sec):
    """main / collapse / caption 세 갈래로 문자열을 모은다. caption은 main과 함께 화면에 뜬다."""
    main, coll, caps = [], [], []
    def walk(bs, inside):
        for b in bs:
            if b.get("type") == "collapse":
                coll.append(b.get("title", "")); walk(b.get("blocks", []), True)
            else:
                if b.get("caption"):
                    caps.append(b["caption"])
                (coll if inside else main).append(b.get("body_md", ""))
    walk(sec["body"]["flow"], False)
    return "".join(main), "".join(coll), "".join(caps)


def asset_counts():
    """자산 소스에서 실제 항목 수를 센다 — 본문 수 표현의 대조 기준."""
    g = (VIZ_SRC / "readability-budget-gauges.py").read_text(encoding="utf-8")
    m = (VIZ_SRC / "multi-sign-review-matrix.py").read_text(encoding="utf-8")
    d = (VIZ_SRC / "policy-ops-dashboard.py").read_text(encoding="utf-8")
    return {
        "gauges": g.count('(L("'),                       # 계기 줄 수
        "roles": len(re.findall(r'L\("', m.split("GATES")[0].split("ROLES")[1])),
        "gates": len(re.findall(r'L\("', m.split("GATES")[1].split("OWN")[0])),
        "cards": len(re.findall(r'\(L\("', d.split("CARDS = [")[1].split("]")[0])),
    }


def run():
    sec = json.loads(SECTION.read_text(encoding="utf-8"))
    base = json.loads(BASE.read_text(encoding="utf-8"))
    main, coll, caps = collect(sec)
    screen = main + caps          # 학습자가 접기를 열지 않아도 보는 문면
    everything = main + coll + caps
    n = asset_counts()
    fails = []

    def need(label, s, scope, scope_name):
        if s not in scope:
            fails.append(f"[{label}] 문면 소실 ({scope_name}): {s[:72]}")

    # ── A. CITED_BY_DOWNSTREAM ─────────────────────────────────────────
    for s in ["회사 정책으로 승격시킬 때", "정책 승격은", "허용 열 목록(allowlist)",
              "`duration`", "서빙 로그", "설명이 흔들리지 않는가", "안정성",
              "가독성 예산", "읽을 수 있다는 것"]:
        need("A", s, main, "main")
    need("A", "잎이 $5$개면 준비할 것이 다섯 벌, $50$개면 쉰 벌입니다", coll, "collapse")

    # ── B. REVIEW_FIXES ────────────────────────────────────────────────
    for s in ["`요청 수` $6$", "`사람이 뒤집은 비율` $0.333$", "`스키마 위반율` $0.167$",
              "`입력 age 평균` $42.5$", "`경보 임계값  > 0.20`", "`> 0.10`",
              "뒤집힘 0.333과 위반 0.167은 정확도와 따로 보고합니다",
              "배포 게이트는 `export_text` hash, allowed feature, `duration` 부재, "
              "node·depth 예산, 고정 fixture 예측, 인과 금지 표현과 담당자 서명을 구조화 필드로 검사합니다.",
              "모니터링·배포 게이트를 통과해야 합니다", "`prior_contacts`",
              "`age <= 36.5`", "`age < 40`",
              "임계값을 고쳐 쓰면 다시 검증해야 할 새 산출물이 생깁니다",
              "고정 홀드아웃에서 diff: 경계에 걸친 일부 행의 예측이 뒤집힙니다",
              "정책은 모델의 행동을 자동으로 물려받지 않습니다",
              "다섯 서명, 여섯 관문: 정확도 한 줄로 끝나는 승인은 없습니다",
              "치명적 거부권은 평균의 한 항이 아니라 독립적인 차단입니다",
              "가독성 예산: 느낌이 아니라 산출물에서 계산합니다",
              "점수가 비슷하면 예산 안에 들어오는 트리를 고릅니다",
              "어떤 한 사람도 모든 단계를 혼자 승인하지 않습니다",
              "되돌리기는 이전에 승인된 버전으로 복귀합니다",
              # 2라운드 — 계기판 3항목 한 벌
              "최대 깊이, 잎 수, 잎 하나에 담기는 최소 건수",
              "`실제 / 기준` 열은 `2 / 3`·`3 / 6`·`2 / 2`", "`3 이하여야 통과`·`6 이하여야 통과`",
              "`2 이상이어야 통과`",
              # 2라운드 — 마무리 패키지·경계·서명
              "집단별 오류", "사람 승인과 이의 제기 절차", "그림자 운영·소규모 적용 계획",
              "패키지를 새 버전으로 만들고", "같은 답을 내는 비율(fidelity) 보고서",
              "라벨 전에 볼 지표와 경보 임계", "배포 게이트는 이 묶음을 문장이 아니라 값으로 검사합니다.",
              "나이로 고객을 가르는 규칙이 승인됐다는 뜻이 아니며", "배포 문서에 서명된 채로 들어가고"]:
        need("B", s, main, "main")
    for s in ["$37$세부터 $39$세까지", "깊이 $3$ 이하, 잎 $6$개 이하, 잎 하나에 최소 $2$건",
              "막대가 `기준` 선에 정확히 닿아 있습니다", "학습된 트리는 $2$·$3$·$2$"]:
        need("B", s, coll, "collapse")

    # ── C. 금지어 ──────────────────────────────────────────────────────
    # "관문마다"/"위 여덟 관문" — 마무리에서 관문↔증거 1:1 대응을 주장하면
    # `인과 경계`·`모니터링`에 대응 증거가 없어 빈칸이 생긴다(4라운드 반려 사유).
    for w in ["하네스", "손잡이", "노브", "심의", "대개", "흔한 실패",
              "위 여덟 관문", "관문마다"]:
        if w in everything:
            fails.append(f"[C] 금지어 잔존 '{w}' × {everything.count(w)}")

    # ── D. 판정 극성 — 대립쌍이 뒤집히면 실패 ───────────────────────────
    #     (present, forbidden, scope, scope_name)
    POLARITY = [
        ("세 항목 모두 통과합니다", "세 항목 모두 탈락합니다", coll, "collapse"),
        ("세 줄 모두 `통과`입니다", "세 줄 모두 `탈락`", main, "main"),
        ("막대가 선 왼쪽에서 멈춰야", "막대가 선 오른쪽에서 멈춰야", main, "main"),
        ("`3 이하여야 통과`", "`3 이상이어야 통과`", main, "main"),
        ("`2 이상이어야 통과`", "`2 이하여야 통과`", main, "main"),
        ("선에 닿거나 넘어야", "선에 닿지 않아야", main, "main"),
        ("행이 한 건만 줄어도 그 선 아래로 내려가 탈락", "탈락하지 않습니다", coll, "collapse"),
        ("성능이 아무리 좋아도 제외합니다", "성능이 좋으면 예외로 넣습니다", main, "main"),
        ("하나라도 걸리면 나머지가 아무리 좋아도 통과시키지 않습니다", "평균을 내어 판정합니다", main, "main"),
    ]
    for ok, bad, scope, sname in POLARITY:
        if ok not in scope:
            fails.append(f"[D] 극성 문면 소실 ({sname}): {ok[:60]}")
        if bad in scope:
            fails.append(f"[D] 극성 역전 ({sname}): {bad[:60]}")

    # ── E. 항목 수 수사 ↔ 자산에서 센 값 ────────────────────────────────
    #     (수 표현이 등장하는 문면, 기대 개수, 무엇의 개수인가)
    COUNTS = [
        (f"{NUM_WORD[n['gauges']]} 항목", n["gauges"], "계기 줄", screen),
        (f"{NUM_WORD[n['gauges']]} 줄 모두", n["gauges"], "계기 줄", main),
        (f"{NUM_WORD[n['roles']]} 직무", n["roles"], "매트릭스 행", screen),
        (f"{NUM_WORD[n['gates']]} 관문", n["gates"], "매트릭스 열", screen),
        (f"{NUM_WORD[n['cards']]} 개의 지표", n["cards"], "대시보드 카드", screen),
    ]
    for phrase, cnt, what, scope in COUNTS:
        if phrase not in scope:
            fails.append(f"[E] {what} {cnt}개에 대응하는 표현 '{phrase}' 없음")
    # 틀린 수 표현 역방향 스캔. 1·2("한"/"두")는 "한 직무의 판단 하나로"처럼 수량이 아닌
    # 산문에서 정상적으로 쓰이므로 제외한다(오탐 실측 1건).
    for k, cnt in (("gauges", n["gauges"]), ("roles", n["roles"]),
                   ("gates", n["gates"]), ("cards", n["cards"])):
        for wrong, word in NUM_WORD.items():
            if wrong == cnt or wrong < 3:
                continue
            for unit in {"gauges": ["항목", "줄 모두"], "roles": ["직무"],
                         "gates": ["관문"], "cards": ["개의 지표"]}[k]:
                bad = f"{word} {unit}"
                if bad in screen:
                    fails.append(f"[E] '{bad}' — 자산에서 센 값은 {cnt}")

    # 계기판 캡션은 계기 줄 수만큼만 항목을 나열해야 한다
    for b in sec["body"]["flow"]:
        if b.get("viz") == "readability-budget-gauges":
            cap = b.get("caption", "")
            # `·`로 이어진 항목 나열 조각을 찾는다(대시 앞/뒤 어디에 있어도 잡는다)
            items = max((seg.split("·") for seg in re.split(r"[—:]", cap)),
                        key=len, default=[])
            if len(items) != n["gauges"]:
                fails.append(f"[E] 계기판 캡션이 항목 {len(items)}개를 약속 — 화면은 {n['gauges']}개: {cap}")
            for dead in ["경로", "단어"]:
                if dead in cap:
                    fails.append(f"[E] 캡션에 화면 없는 항목 '{dead}': {cap}")

    # ── F. 불변식 ──────────────────────────────────────────────────────
    if sec["id"] != base["id"]:
        fails.append("[F] section id 변경")
    if sec["binds_cells"] != base["binds_cells"]:
        fails.append("[F] binds_cells 변경")
    if sec["body"]["citations"] != base["body"]["citations"]:
        fails.append("[F] citations 변경")
    vz = lambda s: [x["viz"] for x in s["body"]["flow"] if x["type"] == "visual"]
    if vz(sec) != vz(base):
        fails.append("[F] viz id 변경")
    if sec["title"] != "실전 사례 — 사람이 읽고 승인하는 규칙 트리 만들기":
        fails.append(f"[F] title 불일치: {sec['title']}")
    raw = SECTION.read_text(encoding="utf-8")
    if json.dumps(sec, ensure_ascii=False, indent=2) + "\n" != raw:
        fails.append("[F] 직렬화 불일치 (indent 2 / 끝 개행)")

    print(f"자산에서 센 값: 계기 {n['gauges']} · 직무 {n['roles']} · 관문 {n['gates']} · 카드 {n['cards']}")
    print(f"수집: main {len(main)}자 · collapse {len(coll)}자 · caption {len(caps)}자")
    if fails:
        print(f"\nFAIL {len(fails)}건")
        for f in fails:
            print("  " + f)
        return 1
    print("\nPASS — 위반 0")
    return 0


if __name__ == "__main__":
    sys.exit(run())

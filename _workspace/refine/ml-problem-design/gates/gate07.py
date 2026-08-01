#!/usr/bin/env python3
"""7절 2차 개선 회귀 게이트.

  python3 gate07.py            # 전 항목 검사
  python3 gate07.py --mutate   # 블록 삭제 · 문장 삭제 돌연변이 (앵커 피복률 실측)
  python3 gate07.py --cover    # 앵커 피복 지도 (무앵커 최장 구간)

경로는 전부 이 파일 기준 절대경로 — 원래 CWD 에서 실행해도 안전하다.
7절은 장의 마지막 절이라 **하류가 없다.** 그래서 보호 목록은
  ① REVIEW_FIXES  — 1차 검수(R1·R2)·관찰 반영분. 지우면 그 지적이 되살아난다.
  ② CITES_UPSTREAM — 7절이 1~6절을 부르는 문면. 앞 절 확정본과 대조한다.
  ③ CONTRACT      — 이 장의 계약·극성·수치 규약.
"""
import json
import pathlib
import re
import sys
from collections import Counter

HERE = pathlib.Path(__file__).resolve().parent
ROOT = pathlib.Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/problem-design")
SEC = HERE / "07-baselines-and-success-criteria.json"
VIZDIR = ROOT / "visualizations"
INDEX = VIZDIR / "index.json"
NOTEBOOK = ROOT / "notebook.json"

# ── ① 1차 검수 반영분 (notes.md R1·R2·관찰 처리) ────────────────────────────
REVIEW_FIXES = [
    # [치명 1] 극성 되돌림 — 장 규약 `1 = 30일 무구매`
    "기준일부터 30일 안에 구매가 없으면 `1`, 있으면 `0`",
    "어느 쪽을 `1`로 두었는가",
    "극성을 계약과 같게 두었기 때문",
    # [치명 1] 대체 교훈 — 전원 발송의 재현율 1.000
    "아무도 놓치지 않는 가장 쉬운 방법은 전원에게 보내는 것",
    "재현율이 `1.000`",
    # [중대 2] 게이트 화면 검산 가능성
    "이 판에서 비용은 언제나 짝수",
    "평균으로 합칠 수 없",
    "12행 판, 세 번째는 운영 200건, 네 번째는 하루 목록",
    "놓침·거짓 경고 건수",
    # [중대 3] NDCG 사실 정정 (접기 안에 있어도 문서에 남아야 한다)
    "정답이 `0`과 `1`뿐이어도 그대로 쓸 수 있고",
    "노출 로그가 원장에 없다",
    # [관찰] 최저선·최소 표본의 출처 명시
    "최저선 `0.70`, 최소 표본 `30명`",
    "교육용 가정",
    # [관찰] 쿠폰 발송 주체 — '자동' 전제 금지
    "쿠폰을 보내는 주체는 담당자이지만",
    "목록을 넘기면 끝나는 작업",
    # [중대 4] ±0.05 라는 답은 본문에만 (자산 note 에는 없다)
    "**[폭 ±0.05]** 두 막대의 길이가 정확히 같아집니다",
    # 표본 부족 판단
    "표본 수와 구간을 함께 적지 않으면",
    # ── [2026-07-30 · R2 반영분] 직전 라운드가 주 흐름으로 되돌린 것 (BRIEF §6-4)
    #    R1 FAIL 의 최대 사유였던 항목이므로 다음 압축이 지우면 그 반려가 그대로 되살아난다.
    "그래서 `20 GBP`는 잘한 값입니까",                                   # 起가 던진 숫자의 회수
    "**아직 아닙니다** — 이름을 얻었을 뿐 견줄 것이 없습니다",              # 그 답
    "사다리가 있어야 읽힌다는 규칙은 계약이 바뀌어도 그대로입니다",            # 承4 의 나머지 절반
    "모든 집단의 점수를 같게 만들라는 뜻이 아닙니다",                       # 轉3 오해 격파
    "여기서 30일이 두 번 나오는데 **서로 다른 30일**입니다",               # 용어 혼동 방지
    "40일로 바꿔도 계약은 그대로입니다",
    # ── [2026-07-30 · R3] 起의 `84.0%` 분류 (5→6→7절 척추)
    "그 계약에는 **정답 열이 없어**",
    "**같은 구멍이 정답 열이 있는 계약에도 있습니다.**",
    "**정답 열이 있든 없든**",
]

# ── ② 앞 절 인용 (7절이 부르는 쪽) ──────────────────────────────────────────
#     {7절 문면: (앞 절 파일 접두, 그 절에 실재해야 하는 문자열)}
CITES_UPSTREAM = {
    "행동에는 용량이 있습니다": ("02", "행동에는 **용량**이 있습니다"),
    "실제로는 이 폭을 검토 인원이 하루에 처리할 수 있는 건수로 정한다":
        ("03", "실제로는 이 폭을 검토 인원이 하루에 처리할 수 있는 건수로 정합니다"),
    "`4 : 1` 상태": ("03", "4 : 1"),
    "어느 것을 합격 기준으로 삼을지는 이 장 마지막 절에서 다룬다":
        ("04", "어느 것을 합격 기준으로 삼을지는 이 장 마지막 절에서 다룹니다"),
    "`10 · 12 · 8 · 10 · 60 GBP`": ("04", "10 · 12 · 8 · 10 · 60 GBP"),
    "`상위 3명`을 고르는 상태": ("04", "상위 3명"),
    "월요일이 100번이면 점수가 100개": ("05", "점수가 100개"),
    "`84.0%`": ("06", "84.0%"),
    "**흔들리는가**만 말하고": ("06", "흔들리는가"),
    "**자를 바꿔도 남는가**": ("06", "자를 바꿔도"),
}

# ── ③ 계약·수치 규약 ────────────────────────────────────────────────────────
CONTRACT = [
    "놓침 8, 거짓 경고 2",
    "`비용 = 놓침 건수 × 8 + 거짓 경고 건수 × 2`",
    "always_1: accuracy=0.583, recall=1.000",
    "recency_30: accuracy=0.750, recall=0.857",
    "always_1: FN=0, FP=5, cost=10",
    "recency_30: FN=1, FP=2, cost=12",
    "5 / 12 = `0.417`",
    "7 / 12 = `0.583`",
    "9 / 12 = `0.750`",
    "6을 아끼려고 8을 쓴 것",
    "놓침 한 건당 거짓 경고를 네 건 넘게 아껴야",
    "고객 × 월요일",
]

ALL_ANCHORS = REVIEW_FIXES + CONTRACT + list(CITES_UPSTREAM)

VIZ_ORDER = ["baseline-ladder", "twelve-customer-strip", "confusion-to-cost",
             "threshold-capacity-cost", "time-split-embargo", "overall-vs-subgroup",
             "release-gate-pipeline"]
# 캡션은 그림 옆 가운데 정렬 한 줄(ConceptFlow.tsx:573) — 그림에 상태가 있다는 유일한 신호다.
# R1 에서 7건 전량이 소실됐다(빌더의 V() 가 필드를 만들지 않았다). 이제 문면까지 고정한다.
CAPTIONS = {
    "baseline-ladder": "학습 없이 세운 세 칸과, 아직 비어 있는 꼭대기 칸을 보세요",
    "twelve-customer-strip": "두 기준선을 전환해 열두 줄이 네 칸으로 접히는 것을 보세요",
    "confusion-to-cost": "정확도와 계약 비용을 전환해 1위가 바뀌는 것을 보세요",
    "threshold-capacity-cost": "세 가지 폭을 눌러 폭 안 인원과 하루 용량의 길이를 견주어 보세요",
    "time-split-embargo": "두 상태를 전환해 앞 분할의 예측창과 다음 분할의 관측창이 겹치는지 보세요",
    "overall-vs-subgroup": "전체와 하위 집단을 전환해 한 숫자가 가리고 있던 두 가지를 보세요",
    "release-gate-pipeline": "세 후보를 눌러 어느 줄에서 막히는지 보세요",
}
# 접기 계약(BRIEF §5-6) — 존재 이유는 셋뿐이고, 크기 하한은 300자이거나 표·시각자료·코드 포함
COLLAPSE_REASON = {
    "(표 전문) 열두 명의 경과일과 정답 열": "참조 데이터",
    "(이어 보기) 이 `4`는 3절이 유도한 행동 경계 `0.20`과 같은 계산입니다": "절 잇기",
    "(이어 보기) 4절의 `상위 3명`이 바로 그 `k`였고, precision@3은 이렇게 계산됩니다": "절 잇기",
}
COLLAPSE_MIN = 300

STATE_LABELS = {
    "twelve-customer-strip": ["전원 발송", "30일 규칙"],
    "confusion-to-cost": ["정확도로 읽기", "계약 비용으로 읽기"],
    "threshold-capacity-cost": ["폭 ±0.02", "폭 ±0.05", "폭 ±0.10"],
    "time-split-embargo": ["겹침 있음", "한 달 비움"],
    "overall-vs-subgroup": ["전체", "하위 집단"],
    "release-gate-pipeline": ["후보 A", "후보 B", "후보 C"],
}
# 무출처 빈도·최상급 어근 (어근 단독 검사 — 브리프 §6-2 7번)
HEDGE = ["대개", "보통", "가장", "상당수", "흔", "자주", "대부분", "거의", "종종"]


def main_text(sec):
    return "".join(b.get("body_md", "") for b in sec["body"]["flow"]
                   if b.get("type") != "collapse")


def coll_text(sec):
    return "".join(x.get("body_md", "") for b in sec["body"]["flow"]
                   if b.get("type") == "collapse" for x in b["blocks"])


def check(sec, verbose=True):
    fails = []
    main = main_text(sec)
    coll = coll_text(sec)
    doc = main + coll
    flow = sec["body"]["flow"]

    def bad(msg):
        fails.append(msg)

    # 1) 불변 키
    if sec["id"] != "baselines-and-success-criteria":
        bad("id 변경")
    if sec["title"] != "기준선과 성공 기준 — 모델보다 먼저 정할 것":
        bad("title 변경")
    if sec["binds_cells"] != ["ml-01-06-baseline-metrics", "ml-01-06-error-cost"]:
        bad("binds_cells 변경")
    if sec["body"].get("katex") is not True:
        bad("body.katex 변경")

    # 2) flow 계약
    for i, b in enumerate(flow):
        if b["type"] not in ("text", "visual", "collapse"):
            bad(f"blk{i} 허용되지 않은 type {b['type']}")
        if b["type"] == "collapse":
            if not b.get("title"):
                bad(f"blk{i} collapse title 없음")
            if b.get("default_open") is not False:
                bad(f"blk{i} default_open 이 false 가 아님")
            if not b.get("blocks"):
                bad(f"blk{i} collapse 내용 없음")
            for x in b["blocks"]:
                if x["type"] == "collapse":
                    bad(f"blk{i} 중첩 collapse (깊이 1 위반)")
                if not x.get("body_md", "").strip():
                    bad(f"blk{i} collapse 안 빈 블록")
        else:
            if not b.get("body_md", "").strip():
                bad(f"blk{i} 빈 body_md")
    for k in ("body_md", "media", "summary", "code_illustration"):
        if k in sec["body"]:
            bad(f"flow 와 {k} 공존")

    # 3) viz — 목록·순서·index.json 실재
    vids = [b["viz"] for b in flow if b["type"] == "visual"]
    if vids != VIZ_ORDER:
        bad(f"viz 목록/순서 변경: {vids}")
    idx = json.load(open(INDEX, encoding="utf-8"))
    ids = {i["id"] for i in idx["items"]}
    for v in vids:
        if v not in ids:
            bad(f"viz {v} 가 index.json 에 없음")
    types = Counter(i["type"] for i in idx["items"])
    if len(idx["items"]) != 35 or types != Counter({"interactive": 35}):
        bad(f"index.json 불변식 깨짐: {dict(types)} / {len(idx['items'])}건")

    # 3-b) 캡션 — 존재·비어있지 않음·문면 일치 (R1 전량 소실 재발 방지)
    for b in flow:
        if b["type"] != "visual":
            continue
        cap = b.get("caption")
        if not cap or not str(cap).strip():
            bad(f"{b['viz']} caption 없음/빈 문자열")
        elif cap != CAPTIONS[b["viz"]]:
            bad(f"{b['viz']} caption 문면 변경: {cap!r}")
        else:
            # 상태가 있는 그림의 캡션은 조작 지시여야 한다(그림에 상태가 있다는 유일한 신호).
            nst = len(STATE_LABELS.get(b["viz"], []))
            act = ("눌러" in cap) or ("전환" in cap) or ("오가" in cap)
            if nst >= 2 and not act:
                bad(f"{b['viz']} 상태 {nst}개인데 캡션에 조작 지시가 없음: {cap!r}")
            if nst == 0 and act:
                bad(f"{b['viz']} 상태가 없는데 캡션이 조작을 지시함: {cap!r}")
            # (상태 '수 표현' 검사는 두지 않는다 — 부분 문자열로는 `보세요`의 `세`,
            #  `열두`의 `두`에 걸려 항상 참이 된다. 캡션 문면이 문자 단위로 고정돼 있어
            #  수 표현이 바뀌면 위의 문면 일치 검사가 먼저 잡는다.)
    n_cap = sum(1 for b in flow if b["type"] == "visual" and b.get("caption"))
    if n_cap != len(vids):
        bad(f"viz {len(vids)}건 중 caption {n_cap}건 (100% 여야 함)")

    # 3-c) 접기 계약 (BRIEF §5-6)
    for i, b in enumerate(flow):
        if b["type"] != "collapse":
            continue
        title = b.get("title", "")
        if title not in COLLAPSE_REASON:
            bad(f"blk{i} 접기의 존재 이유가 등록되지 않음: {title!r}")
        raw = sum(len(x.get("body_md", "")) for x in b["blocks"])
        rich = any(x["type"] != "text" for x in b["blocks"]) or \
            any("|---" in x.get("body_md", "") or "```" in x.get("body_md", "")
                for x in b["blocks"])
        if raw < COLLAPSE_MIN and not rich:
            bad(f"blk{i} 접기 {raw}자 — 하한(300자이거나 표·시각자료·코드) 미달: {title!r}")

    # 4) **[라벨]** ↔ 버튼 label 글자 그대로
    for b in flow:
        if b["type"] != "visual":
            continue
        want = STATE_LABELS.get(b["viz"], [])
        got = re.findall(r"\*\*\[([^\]]+)\]\*\*", b["body_md"])
        if got != want:
            bad(f"{b['viz']} 상태 문단 라벨 {got} ≠ 버튼 {want}")

    # 5) 앵커 — 주 흐름에 있어야 하는 것 / 문서 어디든 있으면 되는 것
    for s in REVIEW_FIXES:
        where = main   # R2 에서 NDCG 정정분도 주 흐름으로 올라와 예외가 없다
        if s not in where:
            bad(f"검수 반영분 소실: {s}")
    for s in CONTRACT:
        if s not in doc:
            bad(f"계약·수치 규약 소실: {s}")
    for s in CITES_UPSTREAM:
        if s not in doc:
            bad(f"앞 절 인용 소실: {s}")

    # 6) 앞 절 확정본과 대조 — 내가 부르는 문면이 그 절에 실재하는가
    for mine, (secno, theirs) in CITES_UPSTREAM.items():
        f = next(HERE.glob(f"{secno}-*.json"), None)
        if f is None:
            bad(f"앞 절 파일 없음: {secno}")
            continue
        up = json.load(open(f, encoding="utf-8"))
        txt = "".join(
            [b.get("body_md", "") for b in up["body"]["flow"]] +
            [x.get("body_md", "") for b in up["body"]["flow"]
             if b["type"] == "collapse" for x in b["blocks"]])
        if theirs not in txt:
            bad(f"{secno}절에 인용 대상 없음: {theirs!r} (7절이 {mine!r} 로 부름)")

    # 7) 셀 static_output 문자 단위 일치
    nb = json.load(open(NOTEBOOK, encoding="utf-8"))
    outs = {}
    for c in nb["cells"]:
        if c["id"] in sec["binds_cells"]:
            for im in c["implementations"]:
                vs = im["variants"]
                v = vs[list(vs)[0]] if isinstance(vs, dict) else vs[0]
                outs[c["id"]] = v["static_output"]
    for cid, out in outs.items():
        for line in out.strip().split("\n"):
            if line not in doc:
                bad(f"{cid} 출력 줄이 본문에 없음: {line}")

    # 8) 무출처 빈도·최상급 어근
    for h in HEDGE:
        n = doc.count(h)
        if n:
            ctxs = [doc[max(0, m.start() - 22):m.start() + 12].replace("\n", " ")
                    for m in re.finditer(h, doc)]
            if verbose:
                print(f"   [확인] 어근 {h!r} {n}건 — " + " | ".join(ctxs))

    # 8-b) `84.0%` 분류 — 起가 그것을 '정답 열이 있는 계약'의 예로 세우면 안 된다.
    #      6절 [40]·[50]과 이 절 承4 가 `정답 열 없이 계산되는 값`으로 못 박고 있다.
    i84 = main.find("84.0%")
    iyes = main.find("정답 열이 있는 계약")
    ino = main.find("정답 열이 없어")
    if i84 < 0:
        bad("起의 `84.0%` 가 사라짐")
    else:
        if 0 <= iyes < i84:
            bad("起가 `84.0%` 를 '정답 열이 있는 계약'의 예로 세움 (6절·承4 와 충돌)")
        # 분류 표지는 숫자 바로 뒤(같은 문단 안)에 와야 하고, '정답 열이 있는 계약' 보다 앞서야 한다.
        if not (i84 < ino <= i84 + 120):
            bad(f"起의 `84.0%` 곁에 '정답 열이 없어' 구분이 없음 (84.0%@{i84} · 구분@{ino})")
        if 0 <= iyes <= ino:
            bad("起에서 '정답 열이 있는 계약' 이 `84.0%` 의 구분보다 앞섬")
    i33 = main.find("**정답 열이 없는 계약.**")
    if i33 < 0 or i33 < i84:
        bad("承4 의 `정답 열이 없는 계약.` 회수가 없거나 起보다 앞섬")

    # 9) 극성 역전 방지 — 금지 문면
    for s in ["1 = 구매", "구매하면 1", "구매가 있으면 `1`", "구매했으면 1"]:
        if s in doc:
            bad(f"극성 역전 문면 발견: {s}")

    if verbose:
        for f_ in fails:
            print("   [실패]", f_)
        print(f"게이트: {'PASS' if not fails else 'FAIL'} ({len(fails)}건)")
    return fails


# ── 돌연변이 ────────────────────────────────────────────────────────────────
def mutate(path):
    base = json.load(open(path, encoding="utf-8"))
    n_base = len(check(base, verbose=False))

    # (A) 블록 삭제
    flow = base["body"]["flow"]
    blind_b = []
    for i in range(len(flow)):
        m = json.loads(json.dumps(base))
        del m["body"]["flow"][i]
        if len(check(m, verbose=False)) <= n_base:
            head = (flow[i].get("body_md", "") or flow[i].get("title", ""))[:44]
            blind_b.append((i, head.replace("\n", " ")))
    print(f"블록 삭제 돌연변이 {len(flow)}건 → 사각 {len(blind_b)}건")
    for i, h in blind_b:
        print(f"   사각 blk{i} :: {h}")

    # (B) 문장 삭제
    tot = 0
    blind_s = []
    for i, b in enumerate(flow):
        targets = []
        if b["type"] in ("text", "visual"):
            targets.append((["body_md"], b["body_md"]))
        else:
            for j, x in enumerate(b["blocks"]):
                targets.append((["blocks", j, "body_md"], x["body_md"]))
        for keypath, txt in targets:
            for s in re.split(r"(?<=니다\.)\s+|(?<=니다\.)(?=\*)|\n\n", txt):
                s = s.strip()
                if len(s) < 12:
                    continue
                tot += 1
                m = json.loads(json.dumps(base))
                node = m["body"]["flow"][i]
                for k in keypath[:-1]:
                    node = node[k]
                node[keypath[-1]] = node[keypath[-1]].replace(s, "", 1)
                if len(check(m, verbose=False)) <= n_base:
                    blind_s.append((i, s[:58].replace("\n", " ")))
    print(f"문장 삭제 돌연변이 {tot}건 → 사각 {len(blind_s)}건 "
          f"(앵커 피복률 {100*(1-len(blind_s)/tot):.1f}%)")
    for i, s in blind_s:
        print(f"   사각 blk{i} :: {s}")
    return blind_b, blind_s, tot


def cover(path):
    """주 흐름 위에 앵커가 덮는 구간을 칠하고, 무앵커 최장 연속 구간을 잰다."""
    sec = json.load(open(path, encoding="utf-8"))
    main = main_text(sec)
    mask = [0] * len(main)
    hit = 0
    for a in ALL_ANCHORS:
        for m in re.finditer(re.escape(a), main):
            hit += 1
            for k in range(m.start(), m.end()):
                mask[k] = 1
    covered = sum(mask)
    runs = []
    i = 0
    while i < len(mask):
        if mask[i] == 0:
            j = i
            while j < len(mask) and mask[j] == 0:
                j += 1
            runs.append((j - i, i))
            i = j
        else:
            i += 1
    runs.sort(reverse=True)
    print(f"주 흐름 {len(main)}자 · 앵커 {len(ALL_ANCHORS)}개(주 흐름 내 매칭 {hit}회) "
          f"· 피복 {covered}자 ({100*covered/len(main):.1f}%)")
    print("무앵커 최장 구간 5개:")
    for ln, st in runs[:5]:
        print(f"   {ln:4}자 @{st} :: {main[st:st+58].replace(chr(10),' ')}…")
    return covered / len(main), runs


if __name__ == "__main__":
    sec = json.load(open(SEC, encoding="utf-8"))
    if "--mutate" in sys.argv:
        mutate(SEC)
    elif "--cover" in sys.argv:
        cover(SEC)
    else:
        f = check(sec)
        main, coll = main_text(sec), coll_text(sec)
        nv = sum(1 for b in sec["body"]["flow"] if b["type"] == "visual")
        nc = len(sec["binds_cells"])
        cap = sum(len(b.get("caption", "")) for b in sec["body"]["flow"]
                  if b["type"] == "visual")
        ncol = sum(1 for b in sec["body"]["flow"] if b["type"] == "collapse")
        print(f"주 흐름 {len(main)}자 · 접기 {len(coll)}자({ncol}개) · 캡션 {cap}자({nv}/{nv}) · "
              f"visual {nv} · 셀 {nc} → {len(main)/600 + nv + nc*2.5:.1f}분")
        sys.exit(1 if f else 0)

#!/usr/bin/env python3
"""regression-e2e-review(ml/linear-regression) 개선본 게이트.

사용:  python3 _workspace/refine/ml-review-sections/checks/gate-linear-regression.py

네 층으로 검사합니다.
  A. CITED_BY_DOWNSTREAM — 상·하류가 이 절에 걸고 있는 앵커(collapse 제외 main flow)
  B. REVIEW_FIXES        — notes.md 검수 이력의 '되돌리지 말 것'(접기 포함 절 전체)
  C. ROUND_CORE          — 개선 라운드에서 확보한 판정 근거(반려 사유를 되돌리면 FAIL)
  D. SCREEN_LITERALS     — visual body_md 의 백틱 인용이 실제 렌더 소스에 존재하는지 대조
                           (화면에 없는 라벨을 지어내거나 화면 라벨을 바꿔 적으면 FAIL)

현재본 + baseline + 변조 8건을 함께 돌려, 게이트가 반려본에서 실제로 떨어지는지 확인합니다.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SEC = os.path.join(HERE, "..", "sections", "linear-regression.json")
BASE = os.path.join(HERE, "..", "sections", "linear-regression.baseline.json")
VIZ_SRC = os.path.join(HERE, "..", "..", "..", "content", "ml", "linear-regression",
                       "visualizations", "src")

# ── A. 상·하류 앵커 (main flow 에 있어야 함) ────────────────────────────────
CITED_BY_DOWNSTREAM = [
    "하나의 파이프라인으로 잇고",   # 6.6 마무리 예고: 부품을 잇는 자리
    "라이선스",                    # 6.6 마무리 예고: 데이터 권리
    "calibration",                 # 6.6 마무리 예고: 평가 격리
    "test",
    "구간",                        # 6.6 마무리 예고: 불확실성
    "artifact",                    # 6.6 마무리 예고: 배포 계약
    "같은 가중합에 sigmoid를 씌워 확률을 내는 로지스틱 회귀를 다룹니다",  # 7장 도입 전제
    "24.210", "0.833", "8.364",    # 오른쪽 실습 nb-06-07-bridge / -reading 와 공유하는 실측값
]

# ── B. notes.md 검수 이력 보존 항목 (접기 포함 어디든) ──────────────────────
REVIEW_FIXES = [
    "2026-07-23",
    "데이터 자체의 라이선스 문구가 없습니다",
    "BSD 표시는 scikit-learn 문서·소프트웨어 저작권이지 데이터 재배포 허가로 간주하지 않습니다",
    "CC BY 4.0",
    "10.24432/C5PK67",
    "linspace(0,1029,24)",
    "전체 분포나 산업 안전을 대표하지 않습니다",
    "13/5/6",
    "6행 중 5행이 구간에 들어와 커버리지 0.833",   # coverage 분모 병기
    "장기 80% 보장이 아닙니다",
    "코드 경로 확인용 값",                          # 화면 문구와 동일
    "52.437에서 146.751",                          # 열 순서 교란 사고
    "sha256: 4b71..",
    "폭을 test에서 정하면",
]

# ── C. 개선 라운드 확보분 — 되돌리면 1·2라운드 반려 사유가 부활 ─────────────
ROUND_CORE = [
    # ① 도입 전제: 학습자가 6.1~6.6 에서 실제로 만든 것에서 출발
    "콘크리트 압축강도(MPa)를 예측하는 회귀 모델을 만들어 왔습니다",
    # ② California 의 자리: 학습자의 모델이 아니라 교재가 보류한 후보
    "보류한 후보",
    "성능을 재기 전에 권리를 먼저 확인했기 때문에",
    # ③ 세 질문을 세 사람에게 배분한 도입 문단
    "데이터를 관리하는 사람은",
    "예측을 받아 쓸 현업은",
    "운영을 맡을 사람은",
    "세 질문 모두 RMSE로는 답할 수 없습니다",
    # ④ 승인 판정의 정의(검사 통과가 아니라 값 대조)
    "고정한 예시 요청이 승인본과 같은 값을 냈는지",
    # ⑤ 접기를 닫고 읽어도 drift 정의가 본문에 있을 것
    "drift는 시간이 지나면서 들어오는 데이터의 성질이 학습 때와 달라지는 것",
    # ⑥ 영어 용어 첫 등장 병기
    "약속(schema)", "요청 본문(payload)", "estimator(학습이 끝난 모델 객체)",
    "provenance(출처 사슬)", "학습 분포 밖(out-of-distribution)",
    # ⑦ coverage 가 낮을 때의 조치(레일 `구간 수정` 풀이)
    "커버리지가 목표보다 낮을 때",
    # ⑧ 8개 입력의 한국어 이름과 단위 — 이 절 주제(열 이름·순서·단위)의 지시대상
    "시멘트·슬래그·플라이애시·물·고성능감수제·굵은골재·잔골재",
    "재령(day)",
    # ⑨ 데이터 카드 4항목 산문 · ⑩ 세 갈래 분할 인과
    "카드에 적을 것은 넷입니다",
    "아무것도 정하지 않은 채 마지막에 한 번 확인만 합니다",
    # ⑪ 화면 라벨 정합
    "범위 위반율",
]

# 되살아나면 안 되는 문자열
BANNED = [
    "심의", "TL;DR", "어디에 쓰이나요",     # 이번 라운드 브리프가 해제한 훅 틀
    "집값",                                 # 도입 전제 오류(학습자는 콘크리트 모델을 만들었음)
    "범위 초과율", "입력·예측 분포",         # 화면 라벨과 어긋난 표기
    "성능만 보면 고르지 않을 이유가 없었습니다",  # 근거 없는 저작 이력 단정
]


def screen_literal_errors(sec):
    """visual body_md 의 백틱 인용을 렌더 소스와 대조."""
    errs = []
    for b in sec["body"]["flow"]:
        if b["type"] != "visual":
            continue
        path = os.path.join(VIZ_SRC, b["viz"] + ".py")
        if not os.path.exists(path):
            errs.append(f"렌더 소스 없음: {b['viz']}")
            continue
        src = re.sub(r"\s+", " ", open(path, encoding="utf-8").read())
        for lit in re.findall(r"`([^`]+)`", b.get("body_md", "")):
            cands = {lit, re.sub(r"\d+", "%d", lit), lit.replace("…", "%s")}
            cands = {re.sub(r"\s+", " ", c) for c in cands}
            if not any(c in src for c in cands):
                errs.append(f"화면에 없는 인용 [{b['viz']}]: {lit}")
    return errs


def gate(sec):
    main = "".join(b.get("body_md", "") for b in sec["body"]["flow"] if b["type"] != "collapse")
    whole = json.dumps(sec, ensure_ascii=False)
    bad = [f"A main 앵커 없음: {a}" for a in CITED_BY_DOWNSTREAM if a not in main]
    bad += [f"B 검수 보존 항목 없음: {f}" for f in REVIEW_FIXES if f not in whole]
    bad += [f"C 라운드 확보분 소실: {c}" for c in ROUND_CORE if c not in main]
    bad += [f"C 금지 문자열 잔존: {x}" for x in BANNED if x in whole]
    bad += ["D " + e for e in screen_literal_errors(sec)]
    return bad


def _clone(sec):
    return json.loads(json.dumps(sec, ensure_ascii=False))


def mutations(cur):
    """검증자가 먹인 변조 8건 재현."""
    out = []

    m = _clone(cur)
    for b in m["body"]["flow"]:
        if "52.437에서 146.751" in b.get("body_md", ""):
            b["body_md"] = b["body_md"].replace("146.751", "146.752")
    out.append(("① 값 한 개만 변조(146.751→146.752)", m))

    m = _clone(cur)
    m["body"]["flow"][-1]["body_md"] = m["body"]["flow"][-1]["body_md"].replace(
        "같은 가중합에 sigmoid를 씌워 확률을 내는 로지스틱 회귀를 다룹니다", "로지스틱 회귀를 다룹니다")
    out.append(("② 하류 앵커 한 문장 축약", m))

    m = _clone(cur)
    m["body"]["flow"][0]["body_md"] = m["body"]["flow"][0]["body_md"].replace(
        "여러분은 이 장에서 배합과 재령을 넣으면 콘크리트 압축강도(MPa)를 예측하는 회귀 모델을 만들어 왔습니다.",
        "공개 예제 데이터인 California Housing으로 집값 회귀 모델을 만들었습니다.")
    out.append(("③ 도입부를 California 집값 전제로 되돌림", m))

    m = _clone(cur)
    m["body"]["flow"] = [b for b in m["body"]["flow"] if "보류한 후보" not in b.get("body_md", "")]
    out.append(("④ California 보류 결론 문단 통째 삭제", m))

    m = _clone(cur)
    m["body"]["flow"] = [b for b in m["body"]["flow"]
                         if "데이터를 관리하는 사람은" not in b.get("body_md", "")]
    out.append(("⑤ 세 질문 문단 삭제", m))

    m = _clone(cur)
    for b in m["body"]["flow"]:
        if b["type"] == "visual" and b["viz"] == "e2e-approval-rail":
            b["body_md"] = b["body_md"].replace("`모니터링`", "`운영감시`")
    out.append(("⑥ 화면 라벨 `모니터링`→`운영감시`", m))

    m = _clone(cur)
    for b in m["body"]["flow"]:
        if b["type"] == "visual" and b["viz"] == "e2e-approval-rail":
            b["body_md"] = b["body_md"].replace("`구간 수정`", "`구간 재설정`")
    out.append(("⑦ 화면에 없는 `구간 재설정` 삽입", m))

    m = _clone(cur)
    for b in m["body"]["flow"]:
        if "약속(schema)" in b.get("body_md", ""):
            b["body_md"] = b["body_md"].replace(
                "두 번째의 입력 계약은 요청이 지켜야 할 열 이름·순서·타입·범위의 약속(schema)이고, ", "")
    out.append(("⑧ schema 병기 삭제", m))
    return out


def volumes(sec):
    fl = sec["body"]["flow"]
    tv = sum(len(b.get("body_md", "")) for b in fl if b["type"] in ("text", "visual"))
    note = sum(len(b.get("note", "")) for b in fl if b["type"] == "formula")
    katex = sum(len(b.get("katex", "")) for b in fl if b["type"] == "formula")
    cap = sum(len(b.get("caption", "")) for b in fl if b["type"] == "visual")
    coll = sum(len(x["body_md"]) for b in fl if b["type"] == "collapse" for x in b["blocks"])
    nv = sum(1 for b in fl if b["type"] == "visual")
    return tv + note, tv + note + cap, tv + note + katex, coll, nv


def main():
    cur = json.load(open(SEC, encoding="utf-8"))
    base = json.load(open(BASE, encoding="utf-8"))

    ok = True
    cases = [("현재 개선본", cur, True), ("이전(반려) baseline", base, False)]
    cases += [(n, s, False) for n, s in mutations(cur)]
    for name, sec, want_pass in cases:
        bad = gate(sec)
        passed = not bad
        good = passed == want_pass
        ok = ok and good
        print(f"[{'OK ' if good else 'BAD'}] {name}: {'PASS' if passed else 'FAIL'} "
              f"(기대 {'PASS' if want_pass else 'FAIL'})" + ("" if passed else f"\n        └ {bad[0]}"))

    m1, m2, m3, coll, nv = volumes(cur)
    b1, _, _, bcoll, _ = volumes(base)
    print("\n분량 — 계산 정의별 (파일 재독)")
    print(f"  [정의1] 스킬 §2 main = text+visual body_md + formula note   : {m1}  (baseline {b1})")
    print(f"  [정의2] 정의1 + caption                                     : {m2}")
    print(f"  [정의3] 정의1 + katex 문자열(이 스크립트 구버전 산출)        : {m3}")
    print(f"  collapse {coll} (baseline {bcoll}) · visuals {nv} · code cells 2")
    print(f"  minutes(정의1) = {m1}/600 + {nv} + 2*2.5 = {round(m1/600+nv+5,2)}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()

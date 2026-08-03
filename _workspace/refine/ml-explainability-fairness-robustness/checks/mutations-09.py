#!/usr/bin/env python3
"""ML 15.9 게이트 역방향 시험 — 한 값만 바꾼 변조본이 실제로 fail 하는지 확인합니다.

`content-refinement` §6: 게이트가 "작동한다"는 근거는 현재본의 통과가 아니라
**기각본과 변조본의 실패**입니다. 단락 통째 삭제는 증거가 되지 않으므로 모든
케이스는 문자열 한 곳만 바꿉니다.

변조본은 임시 파일로만 돌리지 않고 `checks/mutants-09/` 아래에 **실제 파일로 남깁니다.**
검증자가 같은 파일을 게이트에 직접 먹여 fail을 재현할 수 있어야 하기 때문입니다
(라운드 3에서 "파일에 있다"고 보고했으나 실제로는 인라인뿐이었던 사고).

    python3 checks/mutations-09.py            # 변조본 재생성 + 전 케이스 실행
    python3 checks/gate-09.py checks/mutants-09/N1-v4-polarity.json   # 개별 재현
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REFINE = HERE.parent
SECTION = REFINE / "sections" / "09-case-support-routing-llm.round3.json"
GATE = HERE / "gate-09.py"

# (이름, 원본 문자열, 바꿀 문자열, 잡아야 할 검사 항목)
MUTATIONS = [
    ("M1-reopen-digit 재문의율 한 자리 변조", "전체 평균 0.185보다", "전체 평균 0.186보다", "D"),
    ("M2-shared-customers 겹친 고객 수 변조", "고객이 37명", "고객이 38명", "D"),
    ("M3-ticket-id 사례 id 변조", "sc_056은 위험 0.283", "sc_057은 위험 0.283", "D"),
    ("M4-state-label 상태 라벨 문구 변조", "**[단계 4 부담]**", "**[단계 4 실패]**", "C"),
    ("M5-forbidden-action 금지 행동 앵커 삭제", "환불 확정, 법률 판단, 계정 잠금 해제는", "환불 확정, 법률 판단은", "A"),
    ("M6-auto-count 자동 답변 건수 변조", "자동 답변 110건", "자동 답변 120건", "D"),
    ("M7-threshold 임곗값 변조", "위험 `0.70` 이상이면", "위험 `0.75` 이상이면", "A"),
    ("M8-human-approval 사람 승인 앵커 삭제", "사람 승인이 없으면 다음 버전을", "사람 확인이 없으면 다음 버전을", "A"),
    ("M9-binding-order 바인딩 순서 변조", None, None, "B"),
    # ── 검증자 지목분 (라운드 3 반려) ────────────────────────────────────────
    ("N1-v4-polarity 판정 극성 반전", "전체 평균 0.185보다 눈에 띄게 높습니다",
     "전체 평균 0.185보다 눈에 띄게 낮습니다", "I"),
    ("N1b-v4-min 최솟값 지목 반전", "email은 0.117로 가장 낮습니다",
     "email은 0.117로 가장 높습니다", "I"),
    ("N8-drop-8jeol 8절 링크 삭제", "8절의 하네스는 이 사례에", "하네스는 이 사례에", "H"),
    ("N9-drop-15.1 15.1 링크 삭제", "15.1에서 세운 “설명이", "“설명이", "H"),
    ("N9b-drop-15.7 15.7 링크 삭제", "15.7에서 이미 세운 그대로입니다", "이미 세운 그대로입니다", "H"),
    # ── 라운드 3 반려 ①·③ 재발 방지 (자산 쪽 변조는 별도 함수에서) ─────────
    ("P1-stage-decl 본문 단계 선언 순서 변조",
     "**단계 1 분류 점수 · 단계 2 근거 검색 · 단계 3 정책 임곗값 · 단계 4 LLM 초안**",
     "**단계 1 분류 점수 · 단계 2 근거 검색 · 단계 3 LLM 초안 · 단계 4 정책 임곗값**", "J"),
    ("P2-legend 본문 색 범례 삭제", "붉은 상자는 어긋난 단계, 청록 상자는 규칙대로 막은 단계입니다",
     "강조 상자가 그 단계입니다", "J"),
    ("P3-case-id-col 15.7 열 이름 침입", "이 절에서 “단계”라고 부르는 것은",
     "`case_id` 열 기준으로 이 절에서 “단계”라고 부르는 것은", "D"),
]


MUTANTS = HERE / "mutants-09"


def run_gate(path: Path) -> tuple[int, str]:
    proc = subprocess.run([sys.executable, str(GATE), str(path)], capture_output=True, text=True)
    return proc.returncode, proc.stdout + proc.stderr


def main() -> int:
    raw = SECTION.read_text(encoding="utf-8")
    ok = True

    base_code, _ = run_gate(SECTION)
    print(f"[BASE] 현재 개선본 -> {'PASS' if base_code == 0 else 'FAIL'}")
    if base_code != 0:
        print("  현재본이 통과하지 않습니다. 위양성 확인 필요.")
        ok = False

    baseline = REFINE / "sections" / "09-case-support-routing-llm.round3-baseline.json"
    code, out = run_gate(baseline)
    hit = "FAIL B:" in out
    print(f"[REJECTED] round3-baseline -> {'FAIL(기대대로)' if code != 0 else 'PASS(문제)'}")
    ok = ok and code != 0 and hit

    MUTANTS.mkdir(exist_ok=True)
    for stale in MUTANTS.glob("*.json"):
        stale.unlink()
    if True:
        for name, before, after, expect in MUTATIONS:
            path = MUTANTS / (name.split()[0] + ".json")
            if before is None:  # 구조 변조
                doc = json.loads(raw)
                doc["binds_cells"][5], doc["binds_cells"][7] = doc["binds_cells"][7], doc["binds_cells"][5]
                path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            else:
                if raw.count(before) != 1:
                    print(f"[{name}] 변조 대상 문자열이 유일하지 않습니다 ({raw.count(before)}회) — 시험 무효")
                    ok = False
                    continue
                path.write_text(raw.replace(before, after), encoding="utf-8")
            code, out = run_gate(path)
            caught = code != 0 and f"FAIL {expect}:" in out
            print(f"[{name}] -> {'FAIL(기대대로, ' + expect + ' 검사가 잡음)' if caught else 'PASS 또는 다른 항목이 잡음(문제)'}")
            if not caught:
                print("   ", out.strip().splitlines()[:3])
            ok = ok and caught

    print("\n결과:", "모든 회귀 케이스 기대대로" if ok else "기대와 다른 케이스 있음")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

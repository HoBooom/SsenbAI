#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gate-decision-trees.py 회귀 시험 — 게이트가 실제로 우는지 확인한다.

`content-refinement` §6: 게이트가 산 것은 "현행이 통과한다"가 아니라
"반려 판본과 한 줄 변형이 실패한다"로만 증명된다.
CASES 1~5는 2라운드 검증자가 만들어 넣었을 때 **미검출**됐던 변조다.

  python3 checks/regress-decision-trees.py
"""
import json, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEC = HERE.parent / "sections" / "decision-trees.json"
BASE = HERE.parent / "sections" / "decision-trees.baseline.json"
GATE = HERE / "gate-decision-trees.py"

# (이름, 원문, 변조문) — None이면 baseline 판본을 통째로 입력
CASES = [
    ("1 캡션 통째 변조",
     '"caption": "깊이·잎 수·잎당 최소 건수 — 세 항목에 한도를 겁니다"',
     '"caption": "가독성 예산 계기판 — 존재하지 않는 항목 열두 개"'),
    ("2 접기 판정 극성 뒤집기", "세 항목 모두 통과합니다", "세 항목 모두 탈락합니다"),
    ("3 백틱 없는 실측값 변조", "학습된 트리는 $2$·$3$·$2$", "학습된 트리는 $2$·$4$·$2$"),
    ("4 방향 문구 뒤집기", "막대가 선 왼쪽에서 멈춰야", "막대가 선 오른쪽에서 멈춰야"),
    ("5 항목 수 수사 변조", "세 항목이고", "네 항목이고"),
    ("6 화면 실측값 한 자리 변조", "`2 / 3`·`3 / 6`·`2 / 2`", "`2 / 3`·`3 / 6`·`2 / 3`"),
    ("7 반려 판본(baseline) 입력", None, None),
]


def run_gate(path):
    r = subprocess.run([sys.executable, str(GATE), str(path)],
                       capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr)


def main():
    ok = True
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        shutil.copy(BASE, td / BASE.name)
        target = td / SEC.name

        for name, old, new in CASES:
            if old is None:
                shutil.copy(BASE, target)
            else:
                raw = SEC.read_text(encoding="utf-8")
                assert old in raw, f"{name}: 변조 대상 문면 없음 — {old[:50]}"
                target.write_text(raw.replace(old, new, 1), encoding="utf-8")
            rc, out = run_gate(target)
            hit = [l.strip() for l in out.splitlines() if l.strip().startswith("[")]
            mark = "FAIL(정상)" if rc != 0 else "PASS(미검출 — 게이트 구멍)"
            ok &= rc != 0
            print(f"  {name:26} → {mark}" + (f"  ⟵ {hit[0][:78]}" if hit else ""))

        # 대조군 — 현행 원본은 통과해야 한다(오탐 0)
        shutil.copy(SEC, target)
        rc, _ = run_gate(target)
        print(f"  {'0 현행 원본(대조군)':26} → " + ("PASS(정상)" if rc == 0 else "FAIL(오탐)"))
        ok &= rc == 0

    print("\n" + ("회귀 시험 통과 — 변조 7/7 검출 · 오탐 0" if ok else "회귀 시험 실패"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

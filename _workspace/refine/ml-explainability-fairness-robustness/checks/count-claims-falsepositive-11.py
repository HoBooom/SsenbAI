#!/usr/bin/env python3
"""15.11 게이트 COUNT_CLAIMS 오탐 시험 — 정당한 문장 6개를 본문에 넣어도 PASS여야 합니다.

검증자가 1차 보강본에서 3건 오탐(`남은 세 관문을 건너뜁니다`,
`앞의 네 관문을 지난 뒤에야…`, `15.8이 묶는 아홉 구성요소를 그대로 가져옵니다`)을 관찰해
템플릿을 짧은 명사구에서 화면 전체를 가리키는 선언 문장으로 바꿨습니다. 이 스크립트가
그 수정이 실제로 오탐을 없앴는지, 그리고 진짜 변조는 여전히 잡히는지 함께 확인합니다.

실행: python3 checks/count-claims-falsepositive-11.py
"""
import copy
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("g11", os.path.join(HERE, "gate-11.py"))
g = importlib.util.module_from_spec(spec)
sys.path.insert(0, HERE)
spec.loader.exec_module(g)

LEGIT = [
    "남은 세 관문을 건너뜁니다.",
    "앞의 네 관문을 지난 뒤에야 근거 충실성을 봅니다.",
    "15.8이 묶는 아홉 구성요소를 그대로 가져옵니다.",
    "두 관문을 통과한 질문만 다음 단계로 갑니다.",
    "여섯 측정값만 보던 지난 판과 달리 하나를 더 셉니다.",
    "열한 구성요소 가운데 두 줄이 이 절에서 붙었습니다.",
]
MUTATIONS = [
    ("왼쪽은 한 번의 출시가 묶는 열한 구성요소입니다",
     "왼쪽은 한 번의 출시가 묶는 여덟 구성요소입니다"),
    ("오른쪽은 두 실습 셀이 실제로 잰 일곱 측정값이고",
     "오른쪽은 두 실습 셀이 실제로 잰 여섯 측정값이고"),
    ("다섯 관문을 왼쪽부터 순서대로 지나갑니다",
     "네 관문을 왼쪽부터 순서대로 지나갑니다"),
]


def count_fails(sec):
    return [f for f in g.gate(sec) if "개수 수사" in f]


def main():
    base = g.load(".round3.json")
    assert not count_fails(base), "현재본에서 이미 개수 수사 실패"
    bad = 0

    print("=== 오탐 시험: 정당한 문장 6개 (기대 = 0건) ===")
    for sentence in LEGIT:
        mut = copy.deepcopy(base)
        for block in mut["body"]["flow"]:
            if block.get("type") == "text":
                block["body_md"] += "\n\n" + sentence
                break
        fails = count_fails(mut)
        ok = not fails
        bad += 0 if ok else 1
        print("  %-42s %s %s" % (sentence[:40], "PASS" if ok else "오탐", fails[:1]))

    print("\n=== 검출 시험: 선언 문장 변조 3건 (기대 = 전부 fail) ===")
    for old, sub in MUTATIONS:
        mut = copy.deepcopy(base)
        hit = False
        for block in mut["body"]["flow"]:
            if old in block.get("body_md", ""):
                block["body_md"] = block["body_md"].replace(old, sub)
                hit = True
        fails = count_fails(mut)
        ok = hit and fails
        bad += 0 if ok else 1
        print("  %-42s %s" % (sub[:40], "fail(정상)" if ok else "놓침"))

    print("\n결과: 문제 %d건" % bad)
    return bad


if __name__ == "__main__":
    sys.exit(0 if main() == 0 else 1)

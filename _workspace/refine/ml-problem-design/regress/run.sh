#!/bin/sh
# diffcheck.py 회귀 — "도구가 작동한다"의 유일한 증거.
# 반려본/돌연변이본에서 exit 1 이 안 나오면 그 게이트는 아무것도 막지 않는 것이다.
cd "$(dirname "$0")/.." || exit 2
fail=0
check() {
  DIFFCHECK_NEW="$2" python3 diffcheck.py >/dev/null 2>&1; got=$?
  if [ "$got" = "$3" ]; then echo "  PASS  $1  (exit $got)"; else
    echo "  FAIL  $1  (exit $got, 기대 $3)"; fail=1; fi
}
echo "diffcheck 회귀"
check "1R 반려본 → 하류 인용 손실 3건을 잡아야 한다"           regress/01-what-is-machine-learning.1R.json 1
check "돌연변이본(結 인용 문면만 깨뜨림) → 잡아야 한다"        regress/01-mutant-closing-line-broken.json  1
check "현재 원고 → 오탐 0"                                     01-what-is-machine-learning.json           0
exit $fail

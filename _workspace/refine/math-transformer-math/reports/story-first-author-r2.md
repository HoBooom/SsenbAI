# 수학 8장 `math.transformer-math` story-first 저자 보고서 R2

## 제출 상태

- 독립 검수 95/100 PASS 뒤 남은 가시 `fixture` 3건만 제거했습니다.
- 수정 범위는 지정된 source 3개와 그 source가 생성한 HTML 3개뿐입니다.
- 본문 staging, 수치, 상태 구성, 그림 함수, HTML 구조, index, 내부 수학 계약은 변경하지 않았습니다.

## 문구 수정

| 자산 | 수정 결과 |
|---|---|
| `qkv-projection-states` | “별도 2×2 손계산 fixture”를 “행렬곱을 손으로 확인하기 위해 2×2 숫자만 확대합니다”로 바꿔 공용 문장과 작은 손계산 사이의 전환을 자연어로 설명했습니다. |
| `attention-scaling-states` | “이 fixture에서는”을 “이 예에서는”으로 바꿨습니다. 포화 완화가 균등화를 뜻하지 않는다는 관찰은 그대로 유지했습니다. |
| `residual-stability-states` | 가시 `fixture`와 “실제 학습” 면책 형식을 제거했습니다. 동일한 초기값·가중치·함수에서 곡선 차이가 `+h`에만 귀속되지만, 그 비교만으로 gradient 안정성 전체를 결론낼 수 없다는 수학적 범위 문장으로 정리했습니다. |

## 보호한 계약

- 세 source의 `application/json` 수학 선언에 있는 내부 `"fixture"` 키를 그대로 유지했습니다.
- Q/K/V 결과, scaling 전후 최대 weight, residual 실험의 seed·차원·층·경로 수를 변경하지 않았습니다.
- 상태 수는 각각 `3 / 2 / 2`로 유지했습니다.
- `viz-math-js`, claim, readout, 그림 좌표와 반응형 CSS를 변경하지 않았습니다.

## 검증 결과

| 검사 | 결과 |
|---|---:|
| source 실행 | 3/3 exit 0 |
| `tools/viz/mathcheck.py` | 3/3 PASS |
| source 재실행 전후 HTML SHA-256 | 3/3 동일 |
| 가시 DOM `fixture` | 0회 |
| 가시 DOM `실제 측정값` | 0회 |
| 가시 DOM `증명` | 0회 |
| HTML 내부 `"fixture"` 계약 키 | 각 자산 1회 |

생성물 SHA-256:

- `qkv-projection-states.html`: `7ca3dbfeba6d6f93e7ce5aba01ce59459664f1619a4e503b49b4a170c00c58ad`
- `attention-scaling-states.html`: `183cbf38f8be1aa36ed5bbdcaa8cbcde6c05a6893a6d26e3201f606540e347bb`
- `residual-stability-states.html`: `32798b5c102dd678a8a6cb2578ed1ae49c597a862b14b093241da7df04f920e6`

## 자가신고

- 추가 결함 신고는 없습니다.
- 관련 없는 dirty 변경은 되돌리거나 재생성하지 않았습니다.

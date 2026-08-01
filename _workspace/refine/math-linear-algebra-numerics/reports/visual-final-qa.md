# 챕터 2 시각자료 최종 QA — 2026-07-31

## 최종 판정

**PASS.** 노출 9개 시각자료는 모두 본문이 맡긴 관찰과 판단을 화면에서 직접 성립시킨다. 2D/3D 선택은 장식성이 아니라 학습자가 판별해야 하는 변수에 따라 결정했다.

| 절 | 기준선 | 최종 판정 | 표현 선택과 학습자가 확인할 판단 |
|---|---:|---|---|
| 2.1 행렬곱·전치 | 84/100 · FAIL | PASS | 2D 숫자 격자. A의 행과 B의 열이 C의 한 칸에서 교차하는 계산 구조, 행↔열 전환을 직접 읽는다. |
| 2.2 rank·역행렬 | 70/100 · FAIL | PASS | 실제 3D 좌표계. 같은 `(x,y)`와 다른 `z`인 A·B가 수직 투영 뒤 같은 그림자 S로 겹쳐 차원 소실과 비가역성을 확인한다. |
| 2.3 broadcasting | 61/100 · FAIL | PASS | 2D 숫자 격자. 작은 벡터가 가상 행으로 확장되고 각 원소와 더해지는 방향을 추적한다. |
| 2.4 부동소수점 | 32/100 · FAIL | PASS | 2D 수직선. 작은 수의 촘촘한 ULP와 큰 수의 간격 2, `10¹⁶+1`의 중간 위치와 ties-to-even 복귀를 비교한다. |
| 2.5 condition number | 78/100 · FAIL | PASS | 2D 직선·등축척 원/타원·등고선. 민감도, `σmax/σmin`, 경사하강 지그재그를 가림 없이 비교한다. 높이축은 판단 변수가 아니어서 3D를 쓰지 않았다. |
| 2.6 CPU·GPU | 46/100 · FAIL | PASS | 2D 픽셀 그림·물감총 비유. 같은 그림과 같은 시간 조각에서 소수 총구와 많은 총구의 병렬 폭 차이를 비교하며, CPU도 병렬이고 GPU도 한 번에 끝나지 않는다는 한계를 함께 확인한다. |

## 독립 검증 결과

- Route A(2.1·2.3·2.4·2.6) Round 3: PASS — `visual-critic-route-a-r3.md`
- 2.5 condition number Round 2: PASS — `visual-critic-05-r2.md`
- 2.2 rank: 실제 Plotly 3D 렌더와 재생성 SHA-256 동일 확인
- `mathcheck.py`: 노출 HTML 9/9 PASS
- `validate_concept`: 6 sections, violations 0
- 본문↔index: visual refs 9, index items 13, `bound_section` 위반 0
- 생성 결정성: Route A 4개, condition 3개, rank 1개 재실행 전후 동일
- 실제 학습 화면: 360px·768px·desktop에서 9개 자료 전 상태 `scrollWidth == clientWidth`, 높이 잘림 0
- 프론트 공용 iframe hydration 불일치 수정 후 2장 6개 경로 신규 console warning/error 0
- `npm run build`: PASS, 정적 페이지 15/15
- backend seed: `roundtrip deep-diff=0`

## 보존할 결정

- rank만 3D로 유지한다. 여기서는 깊이축 하나가 사라지는 관계 자체가 학습 목표다.
- 행렬·broadcasting·부동소수점·condition number·CPU/GPU는 2D가 판단 변수를 더 직접적으로 보여 준다. 입체화는 정보를 더하지 않고 비교를 가린다.
- CPU/GPU 그림은 성능비나 문자 그대로의 한 번 완성을 주장하지 않는 개념 모형이다.

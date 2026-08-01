# 챕터 2 Route-A 시각자료 개선 — 저자 보고 Round 3

## 범위

Round 2 독립 검증의 단일 FAIL인 `precision-loss-states` 큰 수 상태의 LSB 라벨 중첩만 수정했습니다. absorption/파국적 상쇄 분리, gradient 보호 설명, 14px HTML 한정, LSB `1·0·1` 계산과 다른 네 자산은 보호했습니다.

## 수정 내용

- 후보별 LSB 라벨은 각 눈금 바로 아래 `y=267`, `font-size=14`에 그대로 두었습니다.
  - `10¹⁶−2`: `LSB 1`
  - `10¹⁶`: `LSB 0 선택`
  - `10¹⁶+2`: `LSB 1`
- 후보 라벨과 겹치던 긴 17px 문장을 제거했습니다.
- 규칙을 아래 두 행으로 분리했습니다.
  - `y=302`, 17px: `중간 후보 → LSB 0인 10¹⁶`
  - `y=331`, 15px: `간격(ULP)=2 · 십진수 끝자리의 짝홀이 아닙니다.`
- 인접 기준선 간격은 35px와 29px입니다. 각 글자 크기의 반높이 합보다 커서 구조적으로 겹치지 않습니다.
- 좁은 화면의 핵심 한정은 Round 2에서 추가한 축소되지 않는 14px HTML note에도 유지됩니다.

## 회귀 확인

- `mathcheck.py`: route-A 5/5 PASS.
- 생성 후 SHA-256:
  - matmul `c2fc092c13f8bf46f54b63d8f63d6058225b23a402357e2b434534c82ae6d952`
  - rank `5b77f19e20fedc24149ebdc7eac75b7467c22f12d6978702be4474b0f8c052a7`
  - broadcasting `71a7945d93802a9c6d727bd632b2b1aaa8f4cdd7c091b3562c1142c0a0a66968`
  - precision `2d32b0d28845973d31fd515dda2305edf38da8de269a03546364913aca6e3caa`
  - CPU/GPU `698939678f0a1c6bd9032a60d765de00891329cc07d71ae0907e9ea950570fec`
- precision을 제외한 네 자산의 hash는 Round 2와 완전히 동일합니다.
- section JSON은 Round 3에서 수정하지 않았습니다.

## 검증 요청

304px와 212px 렌더에서 다음을 확인해 주세요.

1. 세 후보 LSB 라벨이 각 눈금과 수직 대응하는가.
2. `y=302` 결론 행과 `y=331` 한정 행이 서로 또는 후보 라벨과 겹치지 않는가.
3. 212px에서 SVG 내부 작은 글자를 건너뛰더라도 아래 HTML note의 14px 문면만으로 `ULP=2`, 저장 가수 LSB, `10¹⁶` 선택 이유를 복원할 수 있는가.

장 전체 미러 동기화·재시드·실제 학습 URL 검증은 리더 통합 단계 소관입니다.

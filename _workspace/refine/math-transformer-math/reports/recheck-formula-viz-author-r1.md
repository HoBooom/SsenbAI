# 8장 수식 설명 개선 R1 — 저자 자기점검

## 범위와 결과

- 기준선에서 유일하게 FAIL한 §8.5 `residual-and-layer-norm`의 $I+J_F$ 설명만 수정했습니다.
- residual 순전파 fixture `[2,1]+[0.3,-0.2]=[2.3,0.8]`, layer norm fixture와 code/static output, 시각자료·index는 변경하지 않았습니다.
- 핵심 정의와 보장 범위는 접기 밖에 남겼고 새 collapse는 추가하지 않았습니다. 저자 자기점검 기준으로 독립 검증에 제출할 상태입니다.

## 실제 변경

- 하위층 함수를 $F$로 먼저 이름 붙였습니다.
- Jacobian을 “입력의 각 성분을 조금 바꿀 때 출력의 각 성분이 얼마나 변하는지를 모은 미분표”로 정의했습니다.
- $I$를 입력을 그대로 통과시키는 identity 행렬, $J_F$를 하위층 $F$의 Jacobian으로 분리한 formula 블록을 추가했습니다.
- $F(x)=0.2x$인 1차원 예에서 residual 없음의 미분 0.2와 residual 있음의 $1+0.2=1.2$를 비교해 `1`이 직접 경로라는 사실을 수치로 읽게 했습니다.
- 벡터에서는 같은 구조가 $I+J_F$로 확장되지만 두 항의 상쇄·증폭과 다른 층의 영향이 남으므로 gradient 보존을 보장하지 않는다는 기존 경계를 유지했습니다.

## 검증

- staging JSON 파싱: PASS.
- staging §8.5를 canonical 문서에 메모리상 대입한 `validate_concept`: violations 0.
- 기존 layer norm code stdout == `static_output`: exact.
- 새 대표식의 `I`, `J_F`, `F`는 모두 formula `vars`와 주 흐름에서 정의됩니다.
- 공식을 접은 상태로도 직접 경로의 원인, 작은 수치 예, 보장하지 않는 범위를 모두 읽을 수 있습니다.
- 새 formula는 짧은 단일 식이고 긴 무공백 수식·문면을 만들지 않아 360px 구조상 추가 overflow 요인이 없습니다.
- canonical `concept.json`, PASS 절, 시각자료·index, frontend mirror는 수정하지 않았습니다.


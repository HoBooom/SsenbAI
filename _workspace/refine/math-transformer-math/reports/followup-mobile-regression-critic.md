# 수학 8장 `transformer-math` 최종 모바일 수정 독립 회귀 검증

## 판정: PASS

- 검증 범위는 §8.1 positional encoding 대표 수식의 2줄 `aligned` 표시와 direct-layout visual 공통 모바일 `.formula` 글자 크기 13px 적용 두 건뿐입니다.
- 두 수정 뒤 학습을 실제로 방해하는 결함은 발견하지 못했습니다.
- §8.1은 360px에서 페이지 바깥 overflow 없이 두 식을 모두 읽을 수 있고, §8.5 LayerNorm은 iframe 안에서 마지막 `β`까지 잘림 없이 표시됩니다.
- canonical·staging·frontend의 대표 수식은 문자 단위로 같고, sin/cos 짝·짝수/홀수 차원·공통 분모가 보존되어 수학 의미가 바뀌지 않았습니다.
- 20개 HTML의 수학 검산, index 계약, frontend mirror, 58개 상태, 생성 결정론은 모두 유지됩니다.

## §8.1 positional encoding 수식

### 판본·의미

- canonical `_workspace/content/math/transformer-math/concept.json`, staging `sections/01-embedding-and-positional-encoding.json`, frontend `frontend/src/content/math/transformer-math/concept.json`에서 대상 formula는 각각 정확히 1개이며 세 문자열이 같습니다.
- 표시식은 같은 `aligned` 안의 두 줄입니다.
  - 첫 줄: 짝수 차원 `2i`에 sine을 사용합니다.
  - 둘째 줄: 홀수 차원 `2i+1`에 cosine을 사용합니다.
  - 두 줄 모두 분모 `10000^{2i/d}`를 사용합니다.
- 한 줄짜리 두 식을 두 줄로 배치한 표현 변경일 뿐, 피연산자·지수·함수·차원 대응은 변하지 않았습니다.

### 실제 렌더

| viewport | 문서 `clientWidth / scrollWidth` | 수식 영역 | 판독성 |
|---|---:|---:|---|
| 360px CSS | `348 / 348px` | `271.2 × 102.1px`, 21.42px | 두 줄 전체가 페이지 안에 있으며 좌우 잘림 없음 |
| 1280px CSS | `1268 / 1268px` | `271.2 × 102.1px`, 21.42px | 데스크톱 크기·행간·정렬 유지 |

- 모바일에서 수식 자체가 가까운 문단의 내용 폭보다 약 5px 넓지만 오른쪽 끝은 문서 경계보다 약 36px 안쪽이며, 바깥 문서 overflow와 시각적 잘림은 없습니다.
- 실제 렌더 텍스트에서 두 식과 `2i`, `2i+1`, sine, cosine, 공통 분모를 모두 확인했습니다.

## §8.5 LayerNorm visual 수식

### 실제 렌더

| viewport | iframe 문서 `clientWidth / scrollWidth` | `.formula` / MathML 폭 | 글자 크기 | 판독성 |
|---|---:|---:|---:|---|
| 360px CSS | `298 / 298px` | `257 / 256.8px` | 13px | `γx̂ + β`의 마지막 `β`까지 약 20px 여백 안에 표시 |
| 1280px CSS | `770 / 770px` | `713 / 712.8px` | 16px | 데스크톱 기본 크기 유지, 잘림 없음 |

- 모바일 media query에서만 `.formula`가 13px이며 데스크톱은 기존 16px입니다.
- 수식은 `x̂=(x−μ)/√(σ²+ε), LayerNorm(x)=γx̂+β`로 그대로 렌더됩니다. 숫자 fixture, affine 전후의 의미, 세 상태의 내용은 변하지 않았습니다.
- 공통 CSS를 사용하는 direct-layout HTML 17개 모두 모바일 13px 규칙을 포함하고, matplotlib 기반 전용 HTML 3개에는 무관한 규칙이 추가되지 않았습니다.

## 시각자료·fixture·상태 회귀

- index는 **21개 = interactive 20 + hidden frames 1**을 유지합니다.
- 노출 HTML은 **20개**, 상태 버튼은 기존과 같은 **58개**입니다.
- direct-layout config와 세 전용 matplotlib 자료의 기존 fixture·state id·default state는 변경되지 않았습니다.
- canonical HTML 20개와 frontend `assets.ts`의 20개 문자열은 byte 단위로 모두 같습니다.
- canonical/frontend visual index도 객체 단위로 같습니다.
- 공통 generator와 전용 source 3개를 다시 실행한 뒤 **20 HTML + index SHA-256 차이 0**이었습니다.
- `Math.random`, 시간 의존 값, 네트워크 값이 새로 들어오지 않았으며 상태 전환의 결정론도 유지됩니다.

## 자동 검증

- `mathcheck.py --legacy-ok`: **20/20 PASS**
- canonical/staging/frontend 대상 formula: **1/1/1, exact match**
- 예상 `aligned` 두 식과 exact match: **PASS**
- frontend index mirror: **PASS**
- frontend HTML mirror: **20/20 PASS**
- source 재실행 결정론: **21/21 byte diff 0**
- 실제 페이지 outer overflow: §8.1 360/1280 모두 **0px**, §8.5 iframe 360/1280 모두 **0px**
- 앱 자체 console error: **0**. 관찰된 warning은 Chrome 확장 프로그램의 content script에서 발생한 것으로 학습 페이지나 시각자료 실행 오류가 아닙니다.

## 학습 방해 결함

- 없음.

## 최종 판단

두 모바일 회귀 수정은 원래의 수학적 의미·fixture·상태·데스크톱 판독성을 보존하면서 §8.1 바깥 overflow와 §8.5 `β` 잘림을 해소했습니다. 이번 범위의 콘텐츠 및 시각자료 게이트는 **PASS**입니다.

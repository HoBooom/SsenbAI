# 8장 stateful SVG·목차 계약 저자 보고서

작성일: 2026-08-02
대상: `math.transformer-math` chapter 8 전체

## 수정 결과

### 1. §8.1 stateful SVG 버튼 전환 수리

- 원인: SVG `<g>`는 `SVGElement`이므로 `g.hidden = true/false`가 HTML의 `hidden` 속성을 안정적으로 반영하지 않습니다. 자산 CSS는 `.state[hidden]`을 기준으로 상태를 감추기 때문에, 버튼의 `aria-pressed`만 바뀌고 실제 그림은 바뀌지 않는 환경이 생겼습니다.
- 수정: `_workspace/content/math/transformer-math/visualizations/src/attention-foundations-v3.py`의 공통 `stateful_svg()` helper에서 선택 상태는 `removeAttribute('hidden')`, 비선택 상태는 `setAttribute('hidden', '')`로 명시적으로 전환합니다.
- 영향 자산:
  - `qkv-matrix-pipeline-states.html` — Q/K/V 3상태
  - `token-attention-weight-states.html` — 대상 token 2상태
  - `attention-matrix-steps.html` — 점수→스케일→softmax→문맥 4상태
- 상태 수·상태별 교육 내용·수치·레이아웃·`aria-pressed` 동기화는 유지했습니다. 생성된 세 HTML에도 동일한 명시적 속성 전환 코드가 들어가 있습니다.

### 2. chapter 8의 6개 절 목차 계약 동기화

다음 네 표현의 6개 제목과 요약을 현재 `concept.json`에 맞췄습니다.

- `_workspace/content/curriculum.json`
- `frontend/src/content/curriculum.json`
- `_workspace/content/math/sub_topics.json`
- `frontend/src/content/curriculum-data.ts`

동기화한 제목은 아래와 같습니다.

1. `어텐션의 탄생 — RNN 병목에서 Q·K·V와 위치 정보까지`
2. `multi-head attention — 여러 관점으로 동시에 보기`
3. `마스킹과 자기회귀 — 미래를 가리고 다음 토큰 예측하기`
4. `residual과 layer norm — 깊게 쌓아도 무너지지 않게`
5. `트랜스포머 블록 전체 흐름 — attention·FFN·인코더·디코더`
6. `AI 연결: LLM·ViT·추천·그래프 — 하나의 골격, 여러 분야`

요약도 각 절의 실제 학습 범위에 맞춰 RNN 병목→QKV·positional encoding, multi-head의 부분공간·trade-off, padding/causal mask와 자기회귀, residual/LN, pre-LN block·FFN·모델 계열, 도메인별 공통 attention 골격을 반영했습니다.

### 3. 기록 정정

- `_workspace/content/math/transformer-math/notes.md`에서 실제 검증 없이 “동기화 완료”로 적혀 있던 과거 기록을 바로잡았습니다.
- 이번 변경은 네 curriculum 표현을 모두 대조한 수리라는 점과, 이전 기록이 `curriculum-data.ts`까지 확인하지 않았다는 점을 명시했습니다.

## 저자 단계에서 확인한 범위

- source generator와 생성된 세 HTML 모두 `removeAttribute('hidden')` / `setAttribute('hidden', '')`를 포함합니다.
- canonical `concept.json`, workspace curriculum JSON, frontend curriculum JSON에서 여섯 제목이 같은 순서로 확인됩니다.
- scoped diff는 source helper 1곳, 생성 HTML 3곳, curriculum 표현 4곳, notes 1곳입니다.

## 루트 검증 예정

공유 worktree의 권한·동시 작업을 보호하기 위해 저자 에이전트는 추가 권한 승격, frontend mirror sync, seed, build를 실행하지 않습니다. 루트 에이전트가 다음을 실행하고 결과를 최종 검수 보고에 합칩니다.

- generator 재실행 및 생성 결정성 확인
- 세 HTML `mathcheck`
- `python3 scripts/sync-viz-assets.py`
- 네 curriculum 표현의 JSON parse·제목/요약 mirror equality
- backend seed
- frontend production build
- `git diff --check`
- 실제 앱에서 각 버튼 클릭 후 비선택 SVG 상태가 숨겨지고 선택 상태만 보이는지 확인

## 보호 불변식과 자가신고

- 사용자 작업이 섞인 dirty worktree에서 작업했으며, 관련 없는 변경을 되돌리거나 stage/commit하지 않았습니다.
- 시각자료의 수학 claim, 숫자 fixture, 상태 순서, viewBox와 레이아웃은 바꾸지 않았습니다.
- 이번 저자 단계의 시각 수정은 “보이지 않던 기존 상태를 정상 전환”하는 런타임 수리입니다. 새로운 시각자료 추가나 교육 내용 재작성은 포함하지 않습니다.
- 최종 PASS는 위 루트 검증과 독립 검수 후에만 판정해야 합니다.

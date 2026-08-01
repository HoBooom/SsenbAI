# 수학 8장 `math.transformer-math` story-first 개선 저자 보고서 R1

## 제출 상태

- **독립 검수 요청 가능 상태**입니다. 저자 자기검증은 모두 통과했지만, 최종 PASS 판정은 `refinement-critic`에게 맡깁니다.
- 이번 라운드는 canonical `concept.json`, `notes.md`, 프론트엔드 mirror, backend seed를 수정하지 않았습니다. 본문은 `_workspace/refine/math-transformer-math/sections/`의 6개 staging JSON에만 반영했습니다.
- 시각자료는 transformer 전용 source와 생성 HTML, `visualizations/index.json`만 갱신했습니다.

## 기준선 결함에 대한 개선

### 1. attention 문제 장면을 첫 화면으로 이동

§1의 첫 흐름을 `embedding → position` 설명에서 다음 story로 바꿨습니다.

1. 표면 문장 `The cat ate the fish, then it slept.`를 보여 줍니다.
2. 장 전체 공용 strip `[cat][ate][fish][then][it][slept]`으로 놓습니다.
3. `it` Query 하나가 미래 `slept`를 제외한 과거·현재 Key로 fan-out합니다.
4. 비율대로 Value를 섞어 새 `it` 문맥 벡터를 만듭니다.
5. 그 계산에 필요한 숫자 입력을 만들기 위해 token id, embedding lookup, position, PE로 내려갑니다.

새 3상태 interactive `sentence-attention-overview-states`를 §1 첫 시각자료로 추가했습니다. 기본 상태는 문장과 strip만 보이며, `cat` 관계나 가중치 정답은 드러나지 않습니다. 두 번째 상태에서 Query-to-Key fan-out, 세 번째 상태에서 Value 가중합을 공개합니다.

기존 `embedding-position-vector-states`는 staging flow에서 제거해 비노출 처리했습니다. embedding lookup, 위치 덧셈, sinusoidal PE의 기존 수치·공식 계약은 유지했습니다.

### 2. §2~§4의 계산 대상을 하나의 문장으로 통일

- §2의 Q·K·V 역할을 공용 여섯 토큰, 특히 `it → cat` 관계에 붙였습니다.
- §2에서만 공용 6-token story와 보호된 작은 수치 검산 사이의 전환을 명시했습니다. §3·§4에서는 같은 작은 검산을 이어 가므로 반복 전환 문구를 두지 않았습니다.
- §3의 `attention-token-vector-matrix-states` 첫 상태를 `it → cat → ate → it` 직렬 사슬에서 **하나의 `it` Query가 세 Key로 동시에 뻗는 fan-out**으로 고쳤습니다.
- `attention-three-steps-states`의 점수·softmax 셀에 수치 강도 색을 적용했습니다. 숫자를 읽기 전에도 관계의 상대 크기를 가를 수 있습니다.
- causal mask를 익명 `t1~t4` 대신 공용 `[cat][ate][fish][then][it][slept]` 6×6 표로 바꿨습니다. `it` 행에서 `cat` 가중치 `0.834`, 미래 `slept` 가중치 `0`을 수치 계약으로 검산합니다.
- §4는 같은 문장의 관계를 여러 head가 병렬로 보는 장면과 `(6,4) → (2,6,2) → (6,4)` shape 흐름을 연결했습니다. 특정 head가 반드시 특정 언어 기능을 맡는다는 보장은 하지 않는다는 개념 경계는 남겼습니다.

### 3. §5~§6에서 같은 token의 출력 경로를 닫음

- §5는 §4에서 나온 `it` 문맥 행이 residual 덧셈과 LayerNorm에 들어간다고 명시했습니다.
- residual의 보호된 동일 함수 `F`, LayerNorm 미적용 조건, `+h` 하나만 다른 통제 조건과 수학적 보장 범위는 그대로 유지했습니다.
- §6은 공용 문장이 `X → Transformer block의 H → task head`로 이동하는 흐름으로 정리했습니다.
- LLM 시각자료를 4상태로 고쳐 `it`의 문맥 행 `h_it → W_U` unembedding → logits `[2.4,1.2,0.4,0.1]` → softmax `[0.651,0.196,0.088,0.065]` → `slept` 선택을 보여 줍니다.
- ViT·추천·그래프는 같은 attention 계산에서 token 정의와 가시 범위만 달라진다는 응용 비교로 압축했습니다.

## 분량과 정확성 경계

- §1~§4의 긴 심화 설명을 기본 통독에서 분리해 collapse를 `2/1/1/1`개 배치했습니다.
  - §1: PE 항별 계산·여러 주기, sinusoidal/학습형/RoPE 비교
  - §2: 모든 위치가 Q·K·V 가중치를 공유하는 이유
  - §3: score 표준편차가 `√d_k`만큼 커지는 유도
  - §4: head 수와 `d_head` trade-off
- 핵심 공식, shape, 손계산 결과는 collapse 밖에 남겨 접기를 열지 않아도 `X → Q/K/V → score → weights·V → heads → residual/LN → block → output`을 따라갈 수 있게 했습니다.
- 장 전체 예시 경계 문장은 아래 한 문장만 본문에 1회 둡니다.

  > 이 장에서 쓰는 작은 숫자는 손계산용 고정 예이며 실제 모델도 같은 연산을 학습된 값으로 반복합니다.

- 생성 자산에서 반복되던 `fixture —`, `설명용`, `실제 측정값`, `증명` 방어 문구는 제거했습니다. 단, §5의 수학적 보장 범위처럼 실제 오개념을 막는 경계는 유지했습니다.

## 보호 계약

- canonical 대비 code/static pair **5/5 exact match**입니다.
- 5개 코드를 실행해 stdout이 각각의 `static_output`과 **5/5 exact match**임을 확인했습니다.
- embedding lookup의 `2·4·2`, PE(0)/PE(2), QKV 행×열, scaled attention, head split/concat, residual/LN의 기존 수치 계약을 보호했습니다.
- 신규 수치 표시는 `viz-math` 선언과 `viz-math-js` 순수 함수로 교차검증되도록 작성했습니다.

## 시각자료 구현

- 새 direct HTML/SVG: `sentence-attention-overview-states`
- direct generator 갱신: 문장 공용화, score intensity, 6×6 causal mask, 4상태 LLM output path, 반복 방어 문구 제거
- Path C 갱신: `attention-token-vector-matrix-states.py`를 matplotlib token SVG로 재생성해 Query fan-out을 구현
- index 상태: **23 interactive + 1 hidden legacy frames**
- staging 노출 참조: **22개**, 모두 index에 존재하고 section binding이 일치합니다. index의 추가 interactive 1개는 staging에서 비노출한 `embedding-position-vector-states`입니다.

## 검증 증거

| 검사 | 결과 |
|---|---:|
| staging JSON parse | 6/6 PASS |
| 6절 aggregate `validate_concept` | violation 0 |
| `tools/viz/mathcheck.py` | 23/23 HTML PASS |
| code/static 보호 및 실행 | 5/5 exact, 5/5 stdout PASS |
| visible visual refs | 22 unique, missing 0, binding mismatch 0 |
| 장 전체 고정 예 경계 문장 | 정확히 1회 |
| visible `fixture —`·`설명용`·`실제 측정값`·`증명` | 0회 |
| slider·`requestAnimationFrame`·외부 script/link/fetch/XHR | 0회 |
| generator 재실행 전후 SHA-256 | 24 files 모두 동일 |

### 실제 브라우저 반응형 검사

Chrome에서 핵심 갱신 자산 5개(`sentence-attention-overview`, `attention-three-steps`, `causal-mask`, `llm-causal-attention`, `embedding-lookup`)의 모든 상태를 298·360·770px로 클릭했습니다. 총 **48개 상태 렌더**를 검사했습니다.

| viewport | 문서/본문/핵심 자식 최대 가로 넘침 | 최대 본문 높이 | 최소 상태 버튼 글자 |
|---:|---:|---:|---:|
| 298px | 0 / 0 / 0px | 695px | 12px |
| 360px | 0 / 0 / 0px | 622px | 12px |
| 770px | 0 / 0 / 0px | 650px | 12px |

새 §1 개요의 기본 상태는 `① 문장과 토큰`이며, 보이는 stage text에 가중치 `0.52`나 `cat` 우선 관계 정답이 없음을 별도로 확인했습니다.

## 독립 검수 요청 초점

1. §1 기본 통독이 실제로 “attention의 필요 → 입력 벡터 준비” 순서로 읽히는지
2. §2~§4의 공용 6-token story와 보호된 2×2·2×3 손계산 사이 전환이 한 번만 명확히 일어나는지
3. §5의 수학적 보장 경계를 해치지 않으면서 반복 방어 문구가 충분히 줄었는지
4. collapse를 열지 않아도 핵심 공식과 shape 인과가 닫히는지
5. 신규 §1 개요 기본 상태가 정답을 미리 노출하지 않는지

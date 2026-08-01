# 수학 8장 `transformer-math` 수식 설명·시각자료 재검수 — 2026-07-31

## 판정: FAIL

- **진단 점수: 94/100**
- **절별 게이트: PASS 5개 / FAIL 1개**
- 노출 시각자료 20개·58상태는 현재 localhost 360px 렌더와 소스 검산에서 PASS입니다. `mathcheck.py`도 20/20 통과했습니다.
- 본문은 embedding→Q·K·V→scaled attention→multi-head→residual·layer norm→응용으로 자연스럽게 이어지고, 6개 절 모두 왜 배우는지와 구체적인 AI 사용 지점을 핵심 경로에 둡니다.
- 다만 §8.5의 `∂y/∂x=I+J_F`는 이 절의 핵심인 gradient 지름길을 설명하는 대표 수식인데, 대상 학습자가 `I`, `J_F`, Jacobian과 직접 경로의 관계를 실제로 읽을 수 있는 설명이 없습니다. 이어지는 시각자료도 같은 기호와 결론을 반복하므로 이 지점에서 핵심 인과를 이해할 수 없습니다.
- 점수는 진단값일 뿐이며, 위 결함 한 건이 학습을 실제로 방해하므로 게이트는 FAIL입니다.

## 절별 점수와 판정

| 절 | 점수 | 판정 | 독립 판단 |
|---|---:|:---:|---|
| §8.1 embedding·위치 | 96 | PASS | PE 대표 수식의 모든 기호, 짝수·홀수 차원 역할, 여러 속도의 이유, `d=4` 손계산과 LLM 위치 정보의 쓰임이 핵심 경로에 있습니다. |
| §8.2 Q·K·V | 98 | PASS | `Q=XW_Q`, `K=XW_K`, `V=XW_V`의 기호·shape·행벡터 convention·2×2 손계산·AI 역할이 한 흐름에서 연결됩니다. |
| §8.3 scaled attention | 95 | PASS | 대표 공식은 점수→scaling→행별 softmax→Value 가중합으로 읽히고, 2×3 수치와 causal mask까지 본문·코드·시각자료가 일치합니다. |
| §8.4 multi-head | 97 | PASS | head 수와 차원, projection→reshape→attention→concat→`W^O`의 역할 및 실제 GPU 텐서 표기가 설명되어 있습니다. |
| §8.5 residual·layer norm | 82 | **FAIL** | residual 순전파와 layer norm 계산은 충분하지만, gradient 지름길을 뒷받침하는 `I+J_F`가 설명되지 않은 선행 개념에 의존합니다. |
| §8.6 LLM·ViT·추천·그래프 | 96 | PASS | 같은 attention 공식에서 토큰 정의와 가시 범위만 달라지는 판단을 네 구체 AI 장면으로 확인할 수 있습니다. |

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- 이번 파일은 새 개선본을 평가한 것이 아니라, 2026-07-31의 강화된 **수식 설명·접기·시각자료 기준**으로 현재 확정본을 다시 읽은 baseline 보고서입니다.
- staging의 6개 section JSON과 canonical `concept.json`의 대응 section을 객체 단위로 비교했으며 **6/6 exact match**였습니다. 따라서 이번 판정에서 staging과 canonical 사이의 내용 차이는 없습니다.
- `notes.md`는 이 작업 디렉터리에 없었습니다. 보호 이력은 `BRIEF.md`, `followup-code-viz-critic-r1.md`, `followup-mobile-regression-critic.md`를 대조군으로 사용했습니다.
- 직전 PASS에서 보호한 code 주석 12개, code/static 5/5, §2 실제 X/W/result, §3 Query×Key 축과 `0.707/0.401/6.017`, §4 6×6 head 관계, §5 동일 `F(h)` 통제와 affine 전후, §6 네 도메인 실제 구조는 현재 판본에 그대로 남아 있습니다.

## 접힘 통독 검사

- 6개 절 모두 collapse가 0개이므로 “접기를 열지 않는 경로”가 곧 전체 본문입니다.
- §8.1·§8.2·§8.3·§8.4·§8.6은 대표 수식의 기호, 말로 읽은 결론, 작은 수치 또는 구체 구조, AI 사용 지점이 핵심 경로에 있어 접기 없이 목표에 도달합니다.
- §8.5도 residual의 순전파 `y=x+Sublayer(x)`와 layer norm의 평균·분산·표준화·affine은 접기 없이 이해할 수 있습니다.
- 그러나 같은 절의 gradient 핵심 경로는 `∂y/∂x=I+J_F`에서 갑자기 Jacobian 표기로 넘어갑니다. 접기 유무와 무관하게 현재 핵심 경로만으로는 “왜 `I`가 지름길인지”를 이해할 수 없어 완결성이 끊깁니다.
- collapse가 없다는 사실 자체는 결함이 아닙니다. 선택 설명을 열지 않아도 목표에 도달하는가가 게이트이며, 실패 지점은 §8.5의 대표 미분식 한 곳입니다.

## 하류 인용 보존 확인

- §8.1의 token id=주소, embedding+position, `d=4` PE fixture가 §8.2의 입력 `X`로 이어집니다.
- §8.2의 행벡터 convention과 Q/K/V 역할이 §8.3의 `QK^T` 점수와 `V` 가중합에서 그대로 호출됩니다.
- §8.3의 scaled attention과 causal mask가 §8.4의 head별 attention 및 §8.6의 LLM/ViT/추천/그래프 응용에서 보존됩니다.
- §8.4의 projected QKV→reshape→head attention→concat→`W^O`가 §8.6 Transformer block 시각자료와 일치합니다.
- §8.5의 residual/LN 개념은 §8.6의 MHA·FFN 두 경계에 연결됩니다. 다만 §8.5에서 gradient 직접 경로의 근거를 이해하지 못하면 §8.6의 “안정화”라는 이름만 기억하게 되는 하류 손실이 남습니다.
- 사라진 문장을 뒤 절이 호출하거나, 이전 fixture를 다른 뜻으로 재사용한 회귀는 발견하지 못했습니다.

## 수식 설명 재검사

### §8.1 embedding·positional encoding

- `pos`, `i`, `d`, `10000`을 모두 정의하고, 짝수 차원은 sin·홀수 차원은 cos라는 읽는 법을 본문에서 반복합니다.
- `d=4`, `pos=0/1/2`의 작은 계산이 공식, code, static output, 위치 덧셈 시각자료와 일치합니다.
- “여러 속도의 눈금”이 가까운 위치와 먼 위치를 구분하는 이유 및 GPT/BERT/RoPE와의 연결이 핵심 경로에 있습니다.

### §8.2 Q·K·V

- `X`, `W_Q`, `W_K`, `W_V`, `d_model`, `d_k`, `d_v`의 역할과 shape를 정의합니다.
- `[1,2]W_Q=[3,2]`의 한 칸 손계산과 2×2 행렬판이 있어 “같은 입력, 다른 가중치, 다른 역할”을 검산할 수 있습니다.
- fused QKV가 수학을 바꾸는 것이 아니라 GPU용 묶음 계산이라는 실무 판단까지 연결됩니다.

### §8.3 scaled dot-product attention

- 대표 공식의 Q·K·V·`d_k`, 행렬 shape와 세 단계가 본문·시각자료에서 1:1 대응합니다.
- 직사각 2×3 예에서 score 0.707→weight 0.401→출력 6.017을 실제로 계산합니다.
- `d_k=64`일 때 8로 나눈다는 작은 수와 causal mask의 적용 위치가 LLM의 미래 정보 차단에 연결됩니다.

### §8.4 multi-head attention

- `h`, `head_r`, `Concat`, `W^O`, `d_head=d_model/h`를 정의하고, 512÷8=64와 3×4→2×3×2→3×4 shape로 읽습니다.
- 설명용 head fixture라는 한계를 명시해 특정 head의 고정 역할이라는 오개념을 막습니다.
- 수학의 head 나열과 코드의 병렬 head 축이 같은 계산이라는 AI 구현 판단이 분명합니다.

### §8.5 residual·layer norm

- `y=x+Sublayer(x)`는 `[2,1]+[0.3,-0.2]=[2.3,0.8]`로 충분히 풀립니다.
- layer norm은 `d`, `μ`, `σ²`, `ε`, `x̂`, `γ`, `β`의 역할과 `[2,4,6]→[-2,0,2]→[-1.225,0,1.225]` 계산, affine 전후 및 pre/post-LN까지 설명합니다.
- 반면 `∂y/∂x=I+J_F`는 수식 직후 `I`를 identity 항, `J_F`를 하위층 Jacobian이라고 이름 붙이는 데 그칩니다. 초심자가 Jacobian을 무엇의 변화표로 읽어야 하는지, `I`가 입력 gradient를 어떤 방식으로 직접 전달하는지, 앞의 벡터 더하기와 이 미분식이 어떻게 이어지는지를 알 수 없습니다. 시각자료의 ③ 상태도 같은 기호와 “도움을 줌 ≠ 항상 보존”이라는 결론을 반복하므로 설명 공백을 메우지 못합니다.

### §8.6 네 도메인 연결

- 반복되는 attention 공식의 기호와 말풀이가 보존되고, LLM 토큰·ViT 패치·추천 item·그래프 이웃으로 입력의 정체가 바뀌는 지점을 분리합니다.
- 토큰 수가 두 배면 attention 점수 칸이 네 배가 된다는 `n²` 판단도 실제 모델 비용과 연결됩니다.

## 시각자료 독립 재검사

- 노출 자산은 **20개**, 버튼 상태는 **58개**이며, index는 **21개 = interactive 20 + hidden frames 1**입니다.
- 본문의 visual ref는 20개·unique 20개, missing 0, `bound_section` mismatch 0입니다. 숨김 `multi-head-pattern-states` 1개는 본문에 노출되지 않습니다.
- `mathcheck.py`: **20/20 PASS**.
- 현재 localhost의 6개 route를 CSS viewport **360×640**에서 열어 20개 iframe과 58개 버튼 상태를 순회했습니다. 바깥 article은 `clientWidth=scrollWidth=300`, iframe 문서는 모두 `clientWidth=scrollWidth=298`로 가로 잘림이 없었습니다.
- 모든 iframe에는 상태에 맞는 `role=img` 대체 설명이 있고, 상태 버튼의 active 라벨과 설명 라벨이 함께 바뀌었습니다. 첫 클릭에서 parent가 iframe을 교체한 네 자료는 새 iframe을 다시 잡아 각 상태를 재검사했습니다.
- 이전 모바일 회귀 검증의 §8.1 PE 2줄 수식과 §8.5 LayerNorm affine 수식의 360/1280 PASS 상태가 현재 canonical/staging exact match에서 보존됩니다.
- 8장의 판단 대상은 행렬 원소, Query×Key 축, 토큰/패치/item/edge 관계와 계산 파이프라인입니다. 현재 숫자 격자·heatmap·2D patch·node-edge 표현은 3D보다 결론을 직접 노출하며, 불필요한 공간 차원을 추가하지 않은 선택이 적절합니다.

### 본문·시각자료 수치 정합

- §8.1: lookup `[2,4,2]`, PE(0), PE(2), high-dim 파장 약 200이 본문·code·visual과 일치합니다.
- §8.2: `xW_Q=[3,2]`, `xW_K=[2,1]`, `xW_V=[2,2]` 및 전체 Q/K/V 격자가 일치합니다.
- §8.3: 2×3 축, 0.707/0.401/6.017, scaling 90.1%→29.1%, causal mask 순서가 일치합니다.
- §8.4: 6×6 토큰 좌표와 `it→cat=0.83`, `ate→fish=0.85`, `slept→it=0.76`, reshape/concat shape가 일치합니다.
- §8.5: 동일 `F(h)` 통제, residual 순전파 수치, LayerNorm `[2,4,6]` fixture와 affine 전 표시가 일치합니다. gradient 상태의 수학값은 거짓이 아니지만 본문 설명 공백을 독자적으로 보완하지 못합니다.
- §8.6: LLM 6×6 causal 범위, ViT 4×4 patch, 추천 weight, 그래프 E의 이웃 A/C/D와 비이웃 B가 본문과 일치합니다.

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓** — 없음. 모든 지정 수치·축·관계가 화면에 있습니다.
2. **목록 판본 어긋남** — 없음. §8.4와 §8.6 LLM은 같은 여섯 토큰 판본을 씁니다.
3. **인용 문자열이 화면에 없음** — 없음. q/k, t1~t4, token, patch, item, node가 실제 화면에 있습니다.
4. **결론을 가르는 변수가 화면에 없음** — §8.5 gradient 판단에서 발생. 화면은 `I+J_F`를 보여 주지만 초심자가 `I`와 `J_F`의 작용을 해석할 정보가 없어, 핵심 결론을 가르는 의미 변수가 사실상 닫혀 있습니다.
5. **고정 높이·좁은 폭 잘림** — 현재 360px의 20개·58상태에서 없음.
6. **같은 문자열·개념의 색 충돌** — 없음. 선택 대상·비대상·마스크의 의미가 자산 사이에서 충돌하지 않습니다.
7. **무출처 빈도·최상급 단정** — 없음. head 패턴과 도메인 weight는 설명용 fixture로 한정합니다.
8. **순서 없는 것에 순서 주장** — 없음. projection→reshape→attention→concat, mask→softmax, neighbor→weight→집계는 계산 의존 순서입니다.
9. **자산 간 상호작용** — 노출 20개 자산의 **190쌍**을 section 경계·공통 fixture·축 의미 기준으로 대조했습니다. 수치나 역할 충돌은 없고, §8.5 본문↔residual-path 한 쌍만 같은 설명 공백을 공유합니다.
10. **자가신고와 실제 불일치** — 기존 보고의 20/58, index 21, code 주석 12, code/static 5/5, 현재 canonical/staging 6/6 exact match 주장은 실제와 일치합니다.

## 아쉬운 점

- **[Major] §8.5 `residual은 입력을 잃지 않게 하는 더하기입니다`의 `∂y/∂x=I+J_F` 문단 및 `residual-path-states` ③ 상태** — 앞 문장의 2차원 벡터 덧셈에서 다변수 미분·Jacobian 표기로 갑자기 넘어가며 `I`, `J_F`, Jacobian이 입력의 작은 변화와 출력 변화 사이에서 무엇을 뜻하는지 설명되지 않습니다. 시각자료도 기호와 결론만 되풀이합니다. 이 때문에 대상 학습자는 residual이 순전파에서 입력을 더한다는 사실은 이해해도, 이 절이 강조하는 “gradient가 지나갈 직접 경로”의 수학적 이유를 확인하지 못하고 문장을 암기하게 됩니다.

## 남은 관찰 (PASS 사유 아님)

- §8.3 softmax 일반식의 합 상한 `n`은 바로 앞의 직사각 attention 설명이 쓰는 `n_q`, `n_k`와 표기가 다릅니다. 문맥과 `[2,1,0]` 예시로 “한 Query가 보는 Key 수”를 추론할 수 있어 현재는 학습 차단 결함으로 올리지 않았습니다.
- §8.1 약 16.1분, §8.5 약 15.2분이라는 기존 측정은 10~15분 목표의 상단을 조금 넘습니다. 현재 흐름을 무너뜨릴 만큼의 반복은 아니므로 게이트 사유는 아닙니다.
- 이번 현재판 실측은 360px 전 상태에 집중했습니다. 태블릿·데스크톱은 직전 독립 PASS와 canonical/staging 동일성으로 회귀 없음을 확인했지만, 이번 브라우저 세션에서 20개·58상태 전량을 다시 순회한 값은 아닙니다.

## 자가신고 판단

- 이번 재검수에 별도의 신규 저자 자가신고는 없었습니다.
- BRIEF 및 직전 보고의 구조 주장 6건을 실제 정본과 대조했습니다: staging/canonical 6/6 exact, visible 20, state 58, index 21, code 5·주석 12, collapse 0은 모두 일치합니다.
- “직전 code·visual PASS 항목을 보호한다”는 주장도 실제 판본에서 유지됩니다. 이번 FAIL은 그 보호 항목을 되돌리는 판정이 아니라, 강화된 수식 설명 기준이 기존 §8.5 설명 공백을 새로 드러낸 결과입니다.

## 잘 된 점 (되돌리지 말 것)

- 모든 절의 첫 블록에 `TL;DR → 왜 배우나요? → AI 어디에 쓰이나요?`를 두고, 앞 절 결과를 다음 절의 입력으로 넘기는 장 흐름.
- §8.1의 sin/cos 2줄 모바일 표시, 기호표, `d=4` 손계산, embedding과 위치 덧셈 fixture의 연결.
- §8.2의 같은 X 고정, 실제 W와 결과 동시 제시, 한 칸 행×열 검산, fused QKV의 수학·GPU 표기 분리.
- §8.3의 Query×Key 축, 0.707→0.401→6.017 수치 사슬, scaling의 비보장 한계, causal mask의 softmax 전 위치.
- §8.4의 projection→reshape→head attention→concat→`W^O`, 6×6 설명용 head fixture와 과장 방지 문장.
- §8.5의 동일 `F(h)` 통제 비교, residual이 안정성을 보장하지 않는다는 한계, `[2,4,6]` LayerNorm 손계산, affine 전후 및 pre/post-LN 구분.
- §8.6에서 MHA가 scaled attention을 포함한다는 구조와 LLM·ViT·추천·그래프의 실제 가시 범위 차이를 각각 다른 2D 표현으로 보여 준 점.
- code 주석 12개와 static output 5/5, 본문·시각자료의 수치 fixture, 20개 자산의 58개 이산 상태 및 모바일 접근성.

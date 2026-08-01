# 수학 for 인공지능 8장 `transformer-math` 기준선 평가

## 판정: FAIL

- 6개 절 평균: **78.0/100**
- 절별 게이트: **PASS 1개 / FAIL 5개**
- 점수는 개선 우선순위를 위한 진단값이고 PASS/FAIL은 점수 컷이 아닙니다. 수식·shape·구현 순서를 거짓으로 연결하거나 화면이 두 변수의 효과를 하나로 귀속시키는 경우처럼 학습을 실제로 훼손하는 결함이 있으면 FAIL입니다.
- 대상 학습자는 중학생 수준의 설명에서 시작해야 하는 AI 엔지니어 지망 대학생입니다.
- 기준선 section 6개는 현재 `concept.json`과 canonical JSON이 같습니다. 아직 개선 diff는 없으므로 이번 판정은 현재 워킹트리 자체에 대한 선채점입니다.

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- 이번 산출물은 개선 전 기준선을 만드는 단계이므로 직전 확정본 대비 개선 diff는 없습니다.
- `sections/`의 6개 staging JSON은 현재 `concept.json`의 대응 section 객체와 canonical JSON 기준으로 모두 동일합니다.
- `_workspace/content/math/transformer-math/**`와 frontend 파일은 변경하지 않았습니다.

## 확인 범위와 직접 검증

- concept의 visible viz **19개**와 실제 상태 프레임 **53장**을 원본 픽셀로 전수 확인했습니다.
- index 20개 중 hidden은 `multi-head-pattern-states` 1개이며, concept orphan ref 0개, index 밖 frame 디렉터리 0개, source/frame 누락 0개입니다.
- visible 19개의 index 상태 수·default state·라벨·bound section과 source를 대조했습니다. 다중 상태의 body label은 index 문자열과 모두 일치합니다.
- 5개 code 블록을 직접 실행해 `static_output`과 **5/5 문자 일치**를 확인했습니다.
- 핵심 fixture를 독립 재계산했습니다: PE 덧셈, `XW_Q/XW_K/XW_V`, attention의 `0.707→0.401→6.017`, scaling seed 88의 `90.1%→29.1%`, causal row sum, layer norm `[-1.225,0,1.225]`, residual 안정성 source의 norm.
- 19개 visible 자산의 **171쌍**을 fixture·shape·색·선공개·본문 역할 관점에서 대조했습니다.

## 100점 진단표

각 축은 10점입니다: 정확성 / 접근성 / 왜 배우는지 / 구체적 AI 사용지점 / 실무 판단 / 기승전결 / 앞뒤 연결 / 분량 / 접힘 통독 / 본문↔시각자료 정합.

| 절 | 정확 | 접근 | 이유 | AI | 실무 | 기승전결 | 연결 | 분량 | 접힘 | 시각 정합 | 합계 | 게이트 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---:|
| 1. embedding·위치 | 9 | 9 | 9 | 9 | 8 | 9 | 9 | 6 | 9 | 9 | **86** | PASS |
| 2. Q·K·V | 7 | 8 | 9 | 9 | 9 | 9 | 9 | 7 | 9 | 6 | **82** | FAIL |
| 3. scaled attention | 6 | 8 | 9 | 9 | 8 | 9 | 9 | 6 | 9 | 7 | **80** | FAIL |
| 4. multi-head | 4 | 7 | 9 | 8 | 8 | 8 | 8 | 6 | 9 | 5 | **72** | FAIL |
| 5. residual·layer norm | 4 | 8 | 9 | 9 | 8 | 8 | 8 | 6 | 9 | 3 | **72** | FAIL |
| 6. AI 연결 | 4 | 8 | 9 | 10 | 9 | 7 | 8 | 8 | 9 | 4 | **76** | FAIL |

## visible 19개 frame/source/fixture 전수 결과

| viz | 상태 | 실제 frame/source/fixture 판단 |
|---|---:|---|
| `embedding-lookup-states` | 3 | id `2/4/2`, 5×4 table, pos 0=2 행이 frame·body·source에서 일치 |
| `position-added-input-states` | 2 | `[0.5,-0.2,0.8,0.1]+PE(0/2)`와 두 출력이 일치 |
| `positional-encoding-frequency-states` | 3 | `d_model=64`, `i=0/12`, 파장 약 `6.3/199`가 source·frame·body에서 일치 |
| `qkv-projection-states` | 3 | source는 실제 `M @ X`로 Q/K/V를 계산하지만 본문의 `XW` 행벡터 규약과 순서가 충돌. 상태별 픽셀 폭도 `680/609/651`로 달라짐 |
| `qkv-matmul-grid` | 1 | `Q=[[3,2],[1,1]]`, `K=[[2,1],[1,0]]`, `V=[[2,2],[0,1]]` 일치 |
| `fused-qkv-states` | 2 | separate/fused 상태·라벨·결과 축의 수학적 동치 설명이 일치 |
| `attention-three-steps-states` | 3 | `Q(2×2)·K(3×2)·V(3×2)` 계산 수치는 일치하나, 직전의 self-attention `n×n` 설명과 다른 `2×3` 범위가 설명되지 않음 |
| `attention-scaling-states` | 2 | seed 88 계산 `unscaled max=.9013`, `scaled max=.2913` 재현. frame의 두 번째 x 라벨만 `tok2`가 아니라 `k2`로 보임 |
| `causal-mask-states` | 3 | 점수→미래 `-∞`→softmax 후 0, 행합 1이 source·frame에서 일치 |
| `multi-head-roles-states` | 3 | 행합 1과 `0.83/0.85/0.76`은 재현되지만 source가 설계한 고정 logits이며 실제 학습 head 측정값은 아님 |
| `head-split-concat-states` | 4 | `X=arange(12).reshape(3,4)` reshape 자체는 일치하지만 raw X의 앞/뒤 열을 곧 head 입력으로 가르쳐 projection 선후가 거짓 |
| `head-loop-vs-parallel-states` | 2 | 수학의 head 나열과 `(batch,heads,seq,d_head)` batched matmul 대응이 일치 |
| `residual-stability-states` | 2 | source 실측 no-residual 최종 norm은 `72.9/13.3/17.6/22.3/6.20`; 반대 상태는 residual과 LN을 동시에 넣어 LN 정의상 전부 정확히 `4.0` |
| `residual-path-states` | 3 | `[2,1]+[0.3,-0.2]=[2.3,0.8]`은 맞지만 identity 항을 전체 gradient 보장으로 확대함 |
| `layer-norm-steps-states` | 3 | affine 전 정규화 수치가 일치. frame의 “모든 token이 LN에서 평균0·분산1로 나옴”은 뒤의 $\gamma,\beta$ 설명과 충돌 |
| `transformer-block-pipeline-states` | 4 | 상태·라벨은 존재하지만 QKV→single attention→multi-head 직렬화, embedding 반복, FFN 누락으로 블록 구조가 거짓 |
| `llm-causal-attention-states` | 3 | causal mask와 `it→cat .82`는 source가 만든 고정 설명 fixture로 계산 일치 |
| `vit-patch-states` | 4 | 16 patch와 patch 15 row 합 1이 일치. attention 값은 설계 fixture |
| `recsys-sequence-states` | 3 | `.04/.18/.06/.30/.42` 합 1과 라벨이 일치. attention 값은 설계 fixture |

## 1절 — embedding과 positional encoding: 86/100, PASS

### 학습자의 눈

- 토큰 id를 “크기”가 아니라 “주소”로 정의하고, 같은 id가 같은 행을 꺼내는 5×4 표로 바로 확인하게 합니다. 중학생 수준의 학습자가 embedding을 임의의 숫자 마법으로 외우지 않게 합니다.
- 같은 id 2가 pos 0과 pos 2에서 같은 벡터를 갖는 장면 뒤에 PE 덧셈을 놓아, 순서 정보가 왜 별도인지 인과가 분명합니다.
- 사인·코사인의 빠른/느린 눈금을 시계 비유와 수치 `d=4` 코드에 연결하고, sinusoidal/학습형/RoPE의 실무 차이까지 닫습니다.

### 교육자료 설계자의 눈

- id→lookup→순서 문제→PE 공식→코드→주파수→LLM 방식으로 기승전결이 완결됩니다.
- 3개 자산의 3쌍은 같은 embedding fixture와 PE 값을 공유하며 서로 다른 판단을 맡습니다. code/static output도 일치합니다.
- 다음 절이 받는 “embedding+위치 정보가 합쳐진 $X$”가 마무리에 명시돼 있습니다.

### 남은 관찰 (PASS 사유 아님)

- 약 **16.1분**으로 개별 목표 상단을 넘고 주 흐름이 6,357자입니다. 핵심 정의가 숨겨진 문제는 없으나 반복 설명 밀도는 높습니다.
- `최근 LLM에서 RoPE가 많이 쓰인다`, 학습형 위치 embedding은 `보통` 최대 길이에 묶인다는 빈도 문장은 이 기준선에서 별도 출처를 확인하지 않았습니다.
- 세 frame 내부가 영문이고, 주파수 자산은 `bbox_inches=tight`로 실제 비율이 index의 16:9와 정확히 같지 않습니다. 본문이 상태별 의미를 모두 다시 설명해 현재 학습 목표를 막지는 않습니다.

### 잘 된 점 (되돌리지 말 것)

- id=주소, embedding=행 룩업, PE=자리 정보의 세 역할 구분.
- 4차원 공통 fixture와 PE 수식·code·두 visual의 수치 결속.
- 빠른/느린 주파수를 위치 표현으로 착지하고 §2 입력으로 넘기는 연결.

## 2절 — Q·K·V: 82/100, FAIL

### 학습자의 눈

- 검색어/색인/문서 내용 비유는 Query/Key/Value의 역할을 처음 접하는 학습자에게 1:1로 붙습니다.
- 작은 2×2 행렬의 행×열 내적, code `@`, fused QKV, 위치별 가중치 공유까지 실무 구현을 읽는 흐름은 좋습니다.
- 그러나 첫 visual은 $Q=W_Qx$를 열벡터로 계산하고, 공식·손계산·code는 $Q=XW_Q$를 행벡터로 계산합니다. 같은 $W_Q$ 기호를 쓰면서 convention 전환을 알리지 않습니다.

### 교육자료 설계자의 눈

- 세 자산 중 숫자 격자와 fused 흐름은 본문 규약과 맞지만, 첫 자산이 장의 핵심 표기와 반대 곱셈 순서를 화면 최상단에 둡니다.
- `qkv-projection-states`는 `bbox_inches=tight` 때문에 상태마다 680×574, 609×574, 651×574로 크기가 달라 16:9 선언과 상태 비교 캔버스도 일치하지 않습니다.

### 아쉬운 점

#### [중대] 같은 Q·K·V 투영에 서로 반대인 벡터 convention을 사용함

- **위치:** flow 3 `qkv-projection-states`와 source 6·37·상단 frame 식 ↔ flow 7·12·13·14의 $XW$ 규약.
- **무엇이 아쉬운가:** source/frame은 `M @ X`, 즉 $Q=W_Qx$인 열벡터 convention이고 본문·formula·code·숫자 격자는 $Q=XW_Q$인 행벡터 convention입니다. 전환이나 전치 관계를 설명하지 않습니다.
- **왜 문제인가:** 이 절의 실무 목표는 $X:(n,d_{model})$와 $W:(d_{model},d_k)$의 shape를 읽는 것입니다. 첫 화면을 따라 $W_QX$로 구현하면 행렬 차원이 맞지 않고, 학습자는 같은 기호의 어느 순서가 정본인지 판단할 수 없습니다.

### 접힘 통독·시간

- collapse 0개라 접힘 경로와 전체 경로가 같습니다. 주 흐름만으로 역할과 fused 구현에는 도달하지만 convention 충돌도 그대로 노출됩니다.
- 5,746자, visual 3개, code 1개로 약 **15.1분**입니다.

### 잘 된 점 (되돌리지 말 것)

- Q·K는 점수를 만들고 V는 내용을 운반한다는 역할 분리.
- `X=[[1,2],[0,1]]` fixture의 손계산·code·grid 일치.
- fused projection과 위치별 가중치 공유의 실무 연결.

## 3절 — scaled dot-product attention: 80/100, FAIL

### 학습자의 눈

- 점수→행별 softmax→V 가중평균의 세 단계가 formula, 숫자 grid, code에서 문자 그대로 대응합니다.
- causal mask가 softmax 전에 들어가 미래 칸을 0으로 만든다는 순서도 명확합니다.
- 다만 “$\sqrt{d_k}$로 나누면 여러 토큰을 균형 있게 참고한다”는 결론을 여러 번 반복해, scaling을 분산 안정화가 아니라 attention 균등화 장치로 기억하게 합니다.

### 교육자료 설계자의 눈

- attention fixture와 code 출력은 정확합니다. scaling seed 88도 source 수치가 frame과 일치합니다.
- 본문은 self-attention에서 토큰 $n$개면 점수표가 $n×n$이라고 세운 직후, query 2개·key 3개인 $2×3$ 자산을 설명 없이 “토큰” 예제로 사용합니다.

### 아쉬운 점

#### [중대] scaling의 목적을 attention 균등화로 확대함

- **위치:** flow 15~17과 `attention-scaling-states` body/source 설명.
- **무엇이 아쉬운가:** 본문은 scaling이 “여러 토큰을 균형 있게 참고”하게 바꾸고 scaled 상태를 “고르게” 퍼진 분포라고 결론냅니다. 실제 fixture도 29.1%와 8.4%로 차이가 있고, 학습된 logits가 충분히 벌어지면 scaling 뒤에도 attention은 매우 뾰족할 수 있습니다.
- **왜 문제인가:** 학습자는 $1/\sqrt{d_k}$를 초기 점수 분산과 softmax 포화를 안정화하는 장치가 아니라 weight를 고르게 만드는 규칙으로 저장합니다. 이후 실제 LLM의 희소·집중 attention을 보면 scaling이 실패했거나 구현이 틀렸다고 판단하게 됩니다.

#### [중대] self-attention의 $n×n$ shape와 곧바로 나오는 $2×3$ 예시의 범위가 끊김

- **위치:** flow 4의 “토큰 $n$개면 $n×n$” ↔ flow 5 `attention-three-steps-states`의 Q 2개·K/V 3개.
- **무엇이 아쉬운가:** 직사각 점수표는 query 길이와 key/value 길이가 다른 attention에서는 가능하지만, 이 절은 그 범위를 밝히지 않고 같은 self-attention 토큰쌍 설명으로 읽힙니다.
- **왜 문제인가:** shape를 처음 배우는 학습자는 “self-attention 점수표는 $n×n$”과 실제 화면의 $2×3$ 중 하나를 틀린 것으로 받아들입니다. $QK^T$의 안쪽 차원과 바깥 길이를 구현에서 판단하는 능력이 끊깁니다.

### 접힘 통독·시간

- collapse 0개이고 약 **15.8분**입니다. 핵심 단계는 전부 주 흐름에 있지만 위 두 오개념도 주 흐름의 반복 결론입니다.

### 잘 된 점 (되돌리지 말 것)

- `0.707→0.401→6.017`의 formula/frame/code 결속.
- softmax를 행별로 적용하고 weight와 score를 구분한 설명.
- causal mask의 적용 위치와 GPT/BERT 범위 구분.

## 4절 — multi-head attention: 72/100, FAIL

### 학습자의 눈

- 여러 관계를 한 attention map에 담는 한계, $d_{head}=d_{model}/h$, concat, $W^O$, 병렬 tensor 축의 동기는 이해하기 쉽습니다.
- 그러나 핵심 shape 화면은 raw 입력 `X`의 앞 2열·뒤 2열을 곧 두 head가 가져간다고 보여 줍니다. 바로 앞 문장은 “단순히 입력을 물리적으로 자르는 것이 아니고 먼저 Q·K·V를 만든다”고 말해 화면과 정면 충돌합니다.
- 역할 heatmap은 사람이 만든 logits인데 실제 학습된 head가 문법 역할로 분화한 관측처럼 서술됩니다.

### 교육자료 설계자의 눈

- projected Q·K·V→head 축 reshape라는 구현 계약과 raw X reshape를 보여주는 code/viz가 서로 다른 일을 합니다.
- 공식 `head_r=Attention(QW_r^Q,KW_r^K,VW_r^V)`은 앞 절에서 이미 $Q=XW_Q$로 정의한 기호와 이어 읽으면 투영을 두 번 적용하는 모양이 됩니다.

### 아쉬운 점

#### [치명] raw 입력 열 분할을 실제 multi-head의 learned projection처럼 가르침

- **위치:** flow 7~8, code 18, `head-split-concat-states` 4상태와 source 2~8·32.
- **무엇이 아쉬운가:** 본문은 먼저 Q·K·V를 만든다고 말하지만 예시와 화면은 raw `X=arange(12)`의 앞 2열·뒤 2열을 head 0/1에 직접 배정하고 그 조각으로 attention을 한다고 표시합니다.
- **왜 문제인가:** 학습자는 각 head가 입력 feature의 고정된 연속 구간만 본다고 이해합니다. 실제로는 learned Q/K/V projection이 모든 입력 차원을 조합한 결과를 head 축으로 reshape하므로, 이 오개념은 fused QKV 출력 shape와 실제 PyTorch 코드를 잘못 읽게 만듭니다.

#### [중대] 설계한 heatmap을 학습된 head 역할의 증거로 제시함

- **위치:** flow 2~3 `multi-head-roles-states`와 source 2~8·고정 SA/SB/SC.
- **무엇이 아쉬운가:** source는 원하는 패턴이 나오도록 logits를 설계했지만 본문은 “다른 것은 학습된 투영 가중치뿐”이며 대명사·논항을 “찾아간 것”이라고 서술합니다.
- **왜 문제인가:** 학습자는 특정 head가 안정적으로 인간이 이름 붙인 문법 기능을 담당하고 attention weight가 곧 설명이라는 해석을 사실로 받아들입니다. 실제 모델을 분석할 때 고정 역할과 인과적 설명을 과신하게 됩니다.

### 접힘 통독·시간

- collapse 0개, 약 **16.0분**입니다. 주 흐름에 올바른 caveat가 한 문장 있지만 이어지는 예시·code·visual이 반대 판본을 더 강하게 반복합니다.

### 잘 된 점 (되돌리지 말 것)

- 여러 관점의 동기, concat과 $W^O$의 역할, head 수와 $d_{head}$의 tradeoff.
- 수학의 head 나열과 코드의 batched head 축을 구분한 실무 읽기.
- head pruning을 모든 head가 필수라는 단정의 반례로 둔 범위 제한.

## 5절 — residual과 layer norm: 72/100, FAIL

### 학습자의 눈

- 깊은 층에서 활성화·gradient가 흔들리는 문제, residual 더하기, token 내부 layer norm, pre/post 위치를 한 절로 연결합니다.
- `[2,4,6]` 손계산은 쉽고 code/frame도 정확합니다.
- 그러나 첫 그래프는 residual의 효과를 보는 비교처럼 시작하면서 한쪽에 residual과 layer norm을 동시에 넣습니다. layer norm이 매 층 norm을 4로 강제하므로 완벽한 평평한 선은 residual의 증거가 아닙니다.
- identity 항 `1`도 전체 Jacobian $1+J_F$의 상쇄 가능성을 지운 채 “no shrinking, no exploding”, 96층까지 신호 도착 보장으로 확대됩니다.

### 교육자료 설계자의 눈

- 세 자산은 안정성·회로·정규화 계산이라는 역할 분담이 있지만 첫 두 자산의 결론 범위가 수학보다 넓습니다.
- body는 실제 LN이 $\gamma,\beta$를 적용한다고 올바르게 설명하면서 frame은 “모든 token vector가 LN에서 평균0·분산1로 나온다”고 닫아 내부 판본이 갈립니다.

### 아쉬운 점

#### [치명] 두 변수를 동시에 바꾼 그래프를 residual의 안정성 증거로 읽게 함

- **위치:** flow 3 `residual-stability-states`, index title, source 40~61.
- **무엇이 아쉬운가:** without 상태는 `h=W@h`, with 상태는 `h=layer_norm(h+W@h)`라 residual과 layer norm을 동시에 바꿉니다. hidden dim 16에서 LN은 정의상 매 층 norm을 정확히 $\sqrt{16}=4$로 만들어 다섯 경로가 평평합니다.
- **왜 문제인가:** 학습자는 residual과 layer norm 중 무엇이 어떤 현상을 바꿨는지 판단할 수 없고, LN이 norm을 강제로 고정한 tautology를 깊은 학습 안정성의 실험 증거로 받아들입니다. 두 장치의 역할을 분리해 실무 구조를 읽는 목표가 무너집니다.

#### [중대] identity 항을 전체 gradient 보장으로 확대함

- **위치:** flow 8~10과 `residual-path-states` gradient frame.
- **무엇이 아쉬운가:** $\partial y/\partial x=1+\partial F/\partial x$의 `1`은 맞지만, frame은 direct branch에 “no shrinking, no exploding”이라고 쓰고 본문은 96층 아래까지 학습 신호가 살아 도착하는 비결이라고 단정합니다. 전체 항은 $J_F$와 상쇄되거나 다른 층·norm의 영향을 받습니다.
- **왜 문제인가:** 학습자는 residual이 gradient 소실·폭발을 수학적으로 불가능하게 만든다고 오해합니다. 실제 학습 불안정이나 pre/post norm 차이를 진단할 때 identity 경로의 도움과 보장을 구분하지 못합니다.

#### [중대] affine 전 정규화와 실제 layer norm 출력을 같은 상태로 부름

- **위치:** flow 14~17, `layer-norm-steps-states` normalized frame 하단.
- **무엇이 아쉬운가:** frame은 “every token vector leaves layer norm with mean 0 and variance 1”이라고 하지만 body는 실제 LN이 이어서 학습 가능한 $\gamma,\beta$를 적용한다고 설명합니다. affine 뒤 출력의 평균·분산은 일반적으로 0과 1이 아닙니다.
- **왜 문제인가:** 학습자는 프레임워크 `LayerNorm(d_model)` 출력에 항상 평균0·분산1을 기대합니다. 디버깅에서 affine parameter가 정상 작동한 출력을 오류로 판단하게 됩니다.

### 접힘 통독·시간

- collapse 0개, 약 **15.9분**입니다. 핵심 정의는 접히지 않았지만 거짓 보장과 교란 비교도 기본 경로에 있습니다.

### 잘 된 점 (되돌리지 말 것)

- residual 식과 layer norm의 token 내부 축을 별개로 정의한 골격.
- layer norm 수치 fixture와 $\epsilon$, $\gamma$, $\beta$의 등장.
- batch norm 비교와 pre-LN/post-LN 위치 구분.

## 6절 — AI 연결: LLM·ViT·추천·그래프: 76/100, FAIL

### 학습자의 눈

- 단어 조각, 이미지 patch, 행동 item, 이웃 node를 모두 vector token으로 보는 관점은 이 장을 실제 AI로 확장하는 힘이 있습니다.
- LLM causal mask, ViT patch+position, 추천의 행동 순서, 그래프 이웃 mask, $n^2$ 계산량까지 구체적 사용지점과 실무 판단이 풍부합니다.
- 그러나 절의 첫 종합 그림이 single attention 뒤에 multi-head를 별도 단계로 놓고, embedding부터 residual까지를 N번 반복하며, transformer block의 FFN을 빼고도 “블록 하나 완성”이라고 말합니다.

### 교육자료 설계자의 눈

- §1~§5의 역참조 문장은 실제 앞 절에 존재하지만, 그 관계를 한눈에 고정하는 첫 자산이 포함 관계와 반복 범위를 뒤집습니다.
- LLM/ViT/추천의 attention 수치는 모두 source가 만든 설명용 고정 fixture인데 learner-facing body에는 그 provenance가 없어 실제 모델이 관측한 패턴처럼 읽힙니다. 그래프만 visual이 없습니다.

### 아쉬운 점

#### [치명] “하나의 transformer block” 종합 파이프라인이 실제 포함 관계와 반복 범위를 거짓으로 그림

- **위치:** flow 2~3 `transformer-block-pipeline-states`, source 2~13·30~34·82, frame 4상태.
- **무엇이 아쉬운가:** 그림은 QKV projection→single scaled attention→multi-head concat을 직렬 단계로 두지만 multi-head는 여러 projected Q/K/V의 scaled attention을 포함합니다. `repeat x N layers` 괄호는 embedding+position까지 포함하고, 실제 block의 별도 FFN sublayer와 그 residual/norm 경계는 없습니다.
- **왜 문제인가:** 학습자는 구현에서 attention을 한 번 계산한 뒤 다시 multi-head를 계산하고 embedding도 층마다 반복한다고 해석합니다. 모델 summary, tensor trace, production inference graph를 읽을 때 이 장 전체의 조립 순서를 잘못 적용합니다.

#### [중대] 설명용 고정 attention weight를 실제 도메인 모델의 판단처럼 제시함

- **위치:** `llm-causal-attention-states`, `vit-patch-states`, `recsys-sequence-states`와 flow 12~21.
- **무엇이 아쉬운가:** `.82`, 패치 `.16`, 추천 `.30/.42`는 source가 의도한 이야기가 나오도록 만든 고정값인데, 본문은 LLM이 대명사를 찾고 ViT가 반사와 해를 연결하며 추천이 최근 SF를 배웠다고 서술합니다.
- **왜 문제인가:** 학습자는 예시 구조와 실제 학습 관측을 구분하지 못하고 attention weight 하나를 모델의 의미 이해·추천 이유에 대한 검증된 설명으로 받아들입니다. 구체적 AI 사용지점이 오히려 해석 가능성의 과신으로 남습니다.

### 접힘 통독·시간

- collapse 0개이고 약 **14.5분**으로 유일하게 목표 안입니다. §1~§5의 역참조는 접힘 없이 살아 있지만 첫 종합 구조가 거짓이라 장 마감이 무너집니다.

### 잘 된 점 (되돌리지 말 것)

- 도메인마다 token·position/structure·visible neighborhood가 달라진다는 공통 질문.
- LLM/ViT/추천/그래프의 구체적인 learner-facing 사례와 계산량 $n^2$ 판단.
- “공식이 같아도 전처리가 같다는 뜻은 아니다”라는 범위 제한.

## 접힘 통독 검사

- 6개 절 모두 collapse 0개라 접기를 열지 않는 경로와 전체 경로가 같습니다.
- §1은 lookup→PE→실무 방식과 §2 전제에 도달합니다.
- §2~§5도 명목상 학습 목표와 다음 절 문장에는 도달하지만, convention·shape·scaling 목적·head projection·residual/LN 보장 범위가 주 흐름 안에서 충돌합니다.
- §6은 네 도메인 적용과 계산량 판단에 도달하지만 transformer block 종합 구조가 잘못돼 장 전체의 조립 결론을 신뢰할 수 없습니다.

## 하류 인용 보존 확인

- §1의 “embedding+위치”는 §2 입력과 §3의 positional 역참조, §6 ViT 위치 설명에서 실재합니다.
- §2의 Q·K 점수 / V 운반은 §3 공식과 §6 네 도메인 설명에서 살아 있습니다.
- §3의 점수→softmax→V 가중합과 causal mask는 §4·§6에서 직접 회수됩니다.
- §4의 concat·$W^O$와 §5의 residual/LN은 §6이 직접 부릅니다.
- 사라진 문장을 부르는 허위 하류 인용은 없습니다. 문제는 인용 대상의 존재가 아니라 §6 종합 자산이 그 관계를 잘못 재배열한다는 점입니다.

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓** — 재발. §4 raw X=head 조각, §5 residual 효과 귀속, §6 block pipeline이 대표적입니다.
2. **목록·판본 어긋남** — 재발. §2 $Wx/XW$ convention, §3 $n×n/2×3$, §6 single attention→multi-head 순서가 갈립니다.
3. **인용 문자열이 화면에 없음** — visible 19개·53상태에서 재발 없음. 다중 상태 body label은 index와 일치합니다.
4. **결론을 가르는 변수가 화면에 없음** — 재발. §5 안정성 화면은 residual과 LN을 동시에 바꾸고, §6은 FFN과 sublayer별 residual/norm 경계를 보여주지 않습니다.
5. **고정 높이/상태 캔버스** — frames라 HTML 고정 높이 검사는 해당하지 않지만 `qkv-projection-states` 세 상태 픽셀 폭이 다르고 index 16:9와 달라 상태 비교 시 무대가 움직입니다.
6. **같은 문자열/개념의 색 충돌** — 171쌍에서 학습 결론을 반대로 읽게 하는 명백한 색 극성 충돌은 찾지 못했습니다. 파랑/주황이 여러 종류의 대상을 가리키지만 전역 색 문법을 직접 가르치지는 않습니다.
7. **무출처 빈도·최상급 단정** — 재발. scaling의 균형 보장, 96층 gradient 도착, attention이 네 분야의 “유일한 엔진”, RoPE·pre-LN 빈도 주장이 있습니다. 앞 세 개는 본문 결론 범위를 실제보다 넓혀 FAIL 근거에 포함했습니다.
8. **순서 없는 것에 순서 주장** — 재발. §6은 포함 관계인 scaled attention과 multi-head를 직렬 순서로 만들고 embedding을 반복 범위에 넣습니다. causal mask→softmax 순서는 올바릅니다.
9. **자산 간 상호작용** — visible 19개 **171쌍**을 대조했습니다. §2 projection arrow↔grid, §4 head split↔parallel tensor, §5 stability↔residual/LN step, §6 pipeline↔앞 절 자산에서 핵심 충돌이 확인됐습니다.
10. **“반영했다”와 실제** — notes의 2026-07-18 블록 수 `32/35/36/36/35/38`은 실제 `28/31/32/32/31/34`와 다르고, 과거 residual norm `2.83` 기록은 현재 source/frame의 `4.0`과 다릅니다. code 5/5와 19 visible 구성 주장은 재현됐습니다.

## 자가신고 6건에 대한 판단

1. **code/static output 5/5** — 일치. 직접 실행해 모두 문자 단위 PASS였습니다.
2. **신규 15 + 재사용 4 = visible 19** — 일치. concept 고유 visual ref는 정확히 19개입니다.
3. **신규 43장 전 프레임 검수·한글 유입 0** — 현재 15개 신규 자산 상태 수 합이 43이고 실제 frame 내부는 영문입니다. 겹침 4건 해소 주장도 원본 픽셀에서 다시 확인했으며 눈에 띄는 라벨 겹침은 없습니다.
4. **재사용 4종의 상태·내용 일치** — 상태 수와 수치는 대체로 일치하지만 `residual-stability-states`는 residual 유무라는 제목과 달리 한쪽에 LN까지 추가해 교육 결론이 교란됩니다. 무조건 수용할 수 없는 신고입니다.
5. **section 블록 수 `32/35/36/36/35/38`** — 불일치. 현재 실제는 `28/31/32/32/31/34`입니다.
6. **residual with 상태 norm `2.83`** — 불일치. 현재 source의 hidden dim은 16이고 layer norm 뒤 norm은 정확히 `4.0`입니다.

## 남은 관찰 (PASS 사유 아님)

- 전체 평균 약 15.6분이고 §1·§3·§4·§5가 15분을 넘습니다. 분량은 개선 목표지만 현재 FAIL은 시간 초과가 아니라 학습 오개념 때문입니다.
- visible 19개가 모두 `frames` 레거시이고 내부 텍스트가 영문입니다. 한국어 대상 학습자가 상태 자체를 자립적으로 읽기 어렵지만 body가 재설명해 이 사실만으로 추가 FAIL을 세지는 않았습니다.
- frame 자산에는 현재 `viz-math` 독립 검산 선언이 없고, 신규 v3.1 HTML mathcheck 경로도 적용되지 않습니다. 이 기준선에서는 source와 fixture를 직접 재계산했습니다.
- §6 그래프 적용만 별도 visual이 없지만 산문이 이웃 mask와 Value 가중합을 설명하므로 단독 FAIL 사유는 아닙니다.

## 잘 된 점 (되돌리지 말 것)

- 토큰 id→embedding+위치→Q·K·V→점수·softmax·V 가중합이라는 장의 큰 인과 사슬.
- PE·QKV·attention·layer norm의 작은 수치 fixture와 5개 code/static output의 실제 일치.
- Q·K와 V, score와 weight, mask 전/후, concat과 $W^O$, batch norm과 layer norm, pre-LN과 post-LN의 역할 구분 의도.
- fused QKV, head 축 병렬화, causal mask, tokenization, $n^2$ 계산량을 실제 구현 언어로 연결한 부분.
- §6이 LLM뿐 아니라 ViT·추천·그래프까지 확장하고 “전처리까지 같은 것은 아니다”라고 범위를 제한한 결론.
- `### 스스로 확인하기`를 개념 본문에서 제거하고 assessment 소관으로 분리한 사용자 결정.

# 수학 for 인공지능 8장 — 트랜스포머 수학 개선 브리프

## 기준선

- 기준 시점: 2026-07-31 현재 워킹트리
- 원본: `_workspace/content/math/transformer-math/`
- staging: `_workspace/refine/math-transformer-math/sections/`
- staging 6개 JSON은 현재 `concept.json`의 section 객체를 수정 없이 분리한 기준선입니다. 원본 `concept.json`·`notes.md`·visualization·frontend는 이 기준선 작업에서 수정하지 않습니다.
- 레슨은 concept-only이며 `notebook.json`과 `binds_cells`가 없습니다. flow 안 code 블록은 5개이고 모두 결정론 예시입니다.

## 대상 학습자와 개선 목표

- 대상은 AI 엔지니어를 희망하는 대학생이지만, 수학 설명은 중학생이 처음 읽어도 따라갈 수 있는 언어와 작은 숫자에서 시작합니다.
- embedding+위치 → Q·K·V → scaled dot-product attention → multi-head → residual/layer norm → LLM·ViT·추천·그래프의 순서가 하나의 계산 이야기로 이어져야 합니다.
- 공식 암기가 아니라 각 행렬의 shape, 어느 축에 softmax를 적용하는지, 무엇이 점수를 만들고 무엇이 실제 정보를 운반하는지 판단하게 합니다.
- 실무 연결은 fused QKV, head 축 reshape, causal mask, pre/post norm, 토큰화와 $n^2$ 계산량처럼 실제 구현을 읽는 데 필요한 범위로 유지합니다.
- 정확성 보호선은 행벡터/열벡터 표기, projected Q·K·V와 raw input $X$의 구분, scaling의 목적, multi-head의 포함 관계, residual identity 항의 보장 범위, layer norm의 affine 전후, 한 transformer block의 실제 반복 범위입니다.

## 분량 예산과 현재 baseline

추정식은 `주 흐름 문자수/600 + visible visual×1.0 + code×2.5`입니다. 문자는 접기 밖 `text/visual.body_md + code.explanation_md + formula note/plain`을 셌습니다. 현재 collapse는 전 절 0개입니다.

| 절 | 주 흐름 | 접기 | visible viz | code | 추정 |
|---|---:|---:|---:|---:|---:|
| 1. `embedding-and-positional-encoding` | 6,357자 | 0자 | 3 | 1 | 16.1분 |
| 2. `qkv` | 5,746자 | 0자 | 3 | 1 | 15.1분 |
| 3. `scaled-dot-product-attention` | 6,188자 | 0자 | 3 | 1 | 15.8분 |
| 4. `multi-head-attention` | 6,329자 | 0자 | 3 | 1 | 16.0분 |
| 5. `residual-and-layer-norm` | 6,216자 | 0자 | 3 | 1 | 15.9분 |
| 6. `ai-link-llm-vit-recsys-graph` | 6,317자 | 0자 | 4 | 0 | 14.5분 |

- 평균은 약 15.6분으로 목표 10~15분의 상단을 조금 넘습니다. §1·§3·§4·§5는 개별 상단도 넘습니다.
- 분량 수치만으로 핵심 정의·shape·오개념 방지 문장을 접지 않습니다. 접기를 열지 않아도 각 절의 판단 목표와 다음 절 전제가 남아야 합니다.

## 절 앞뒤 연결과 하류 인용 앵커

1. 토큰 id는 주소이고 embedding은 행 룩업이라는 정의에서 시작해, 같은 토큰의 같은 벡터만으로는 순서를 구분할 수 없다는 문제를 positional encoding으로 해결합니다. 마지막의 “의미 벡터+자리 벡터”가 §2의 입력 $X$입니다.
2. 같은 $X$를 서로 다른 투영으로 Q·K·V 세 역할로 나누고, Q·K는 점수, V는 운반 내용이라는 구분을 §3에 넘깁니다.
3. $QK^T/\sqrt{d_k}$ → 행별 softmax → $V$ 가중합을 세우고, 하나의 attention을 여러 투영 공간에서 병렬화하는 §4로 넘깁니다. §1의 위치 정보 필요성을 다시 부릅니다.
4. projected Q·K·V의 마지막 차원을 head 축과 $d_{head}$로 보고, head별 attention→concat→$W^O$의 포함 관계를 세운 뒤 깊은 적층의 안정성 문제를 §5에 넘깁니다.
5. residual의 additive identity 경로와 layer norm의 정규화 축·affine을 구분하고, pre/post 배치를 포함해 §6의 블록 종합 전제가 됩니다.
6. §1~§5를 직접 역참조해 LLM·ViT·추천·그래프에서 토큰 정의와 가시 범위가 달라진다는 실무 판단으로 회수합니다.

보호할 문면·의미 앵커:

- §1 `토큰 번호는 뜻이 아니라 주소`, `embedding + 위치 정보`, PE의 $d=4$, `PE(0)=[0,1,0,1]`, `PE(2)=[0.909,-0.416,0.02,1]`.
- §2 $Q=XW_Q$, $K=XW_K$, $V=XW_V$의 행벡터 규약과 $n\times d_{model}$ shape, Q·K=점수 / V=내용의 역할 분리, fused QKV의 수학적 동치.
- §3 행별 softmax, $2\times3$ fixture의 `0.707/0.401/6.017`, causal mask가 softmax 전에 들어가 미래 확률을 0으로 만든다는 순서.
- §4 $d_{head}=d_{model}/h$, head별 독립 attention, concat 뒤 $W^O$, 수학의 head 나열과 코드의 head 축 병렬화 구분.
- §5 residual 식 $y=x+\text{Sublayer}(x)$, layer norm의 토큰 내부 축, fixture `[2,4,6]→[-2,0,2]→[-1.225,0,1.225]`, $\gamma/\beta$, pre-LN/post-LN의 위치 구분.
- §6 토큰이 도메인마다 단어 조각/패치/아이템/이웃 노드로 달라지고, 토큰 수 $n$이면 점수 행렬이 $n\times n$이라 칸 수가 제곱으로 늘어난다는 실무 판단.

## notes에서 추출한 되돌리지 말 것

- 2026-07-18 전면 이관 결과인 section id·title·citations·katex와 현재 flow 순서를 과거 2026-07-07/09 판본으로 되돌리지 않습니다.
- §1의 4차원 공통 fixture, §2의 `X/W_Q/W_K/W_V`, §3의 Q/K/V 손계산, §4의 shape 출력, §5의 layer norm 손계산과 code/static output을 보호합니다. 5개 code는 현재 실행값과 5/5 문자 일치합니다.
- visual 신규 15종의 fixture·상태 수와 재사용 4종의 학습 의도를 보호합니다. `multi-head-pattern-states`는 의도적으로 index에만 남긴 미배치 자산입니다.
- residual의 “지름길”과 layer norm의 “다림질”은 서로 다른 개념에 각각 붙은 비유라는 notes의 보호 의도를 유지하되, 비유가 수학적 보장 범위를 대신하지 않습니다.
- `### 스스로 확인하기`는 사용자 결정으로 concept 본문에서 폐지됐습니다. 과거 질문 목록을 되살리지 않습니다.
- citations key `Vaswani2017-attention-is-all-you-need`와 `Vaswani2017-attention`의 내부 비일관성은 notes가 리더 판단 대상으로 남긴 사항이며, 개별 절 개선 중 임의 정리하지 않습니다.
- notes의 오래된 수치·블록 계수는 보호 근거가 아닙니다. 실제 정본은 현재 concept/index/source/frame입니다.

## visible/hidden/orphan 기준선

- concept가 참조하는 visible viz: **19개**, 모두 `type: frames`.
- visible 상태 프레임: **53장**. 53/53 파일, 19/19 source, 19/19 index 상태·default state·라벨이 존재합니다.
- index 등록: **20개**. hidden: **1개**(`multi-head-pattern-states`, 2상태). concept가 부르지만 index에 없는 orphan ref **0개**, index 밖 frame 디렉터리 **0개**, source/frame 누락 **0개**입니다.
- 19개 visible 자산의 전체 쌍은 **171쌍**입니다. 같은 fixture·shape·색·선공개·본문 역할을 전량 대조하는 기준선입니다.
- visible frame 내부 텍스트는 19/19가 영문 중심 레거시입니다. 신규/개정 visual은 현재 visualization-standard의 자체완결 HTML·한국어 라벨·토큰 색·MathML·유한 상태 계약을 따릅니다.

## 시각자료 재설계 입력 — 난점·현재 표현·관찰 뒤 판단

아래 표는 해법 지시가 아니라 각 자산이 반드시 보존해야 할 학습 질문과 현재 표현의 한계를 기록합니다.

| 절 / viz | 학습 난점 | 현재 표현 | 관찰 뒤 학습자가 내려야 할 판단 |
|---|---|---|---|
| §1 `embedding-lookup-states` | id를 크기·계산값으로 읽음 | 토큰→id→테이블 행→행렬 격자 | id는 주소이며 같은 id는 같은 행을 꺼냄 |
| §1 `position-added-input-states` | 같은 토큰이 위치에 따라 왜 달라지는지 불명확 | 동일 embedding과 PE 벡터 덧셈 격자 | embedding은 같아도 PE가 다르면 모델 입력이 달라짐 |
| §1 `positional-encoding-frequency-states` | $i$와 주파수의 관계가 추상적 | 고/저주파 곡선과 위치 12 점선 | 차원마다 변화 속도가 다르고 그 값 묶음이 위치 표현을 이룸 |
| §2 `qkv-projection-states` | 같은 입력에서 세 역할이 나오는 이유 | 2D 화살표 세 상태 | 다른 학습 행렬이 다른 투영을 만듦. 현재 자산은 $W x$ 열벡터 규약이라 본문 $xW$와 충돌함 |
| §2 `qkv-matmul-grid` | 행×열 내적과 shape | 세 숫자 격자 | 같은 $X$라도 오른쪽 가중치가 달라 Q·K·V가 달라짐 |
| §2 `fused-qkv-states` | 수학 세 곱과 코드 한 층의 관계 | 세 갈래/묶음 박스 흐름 | 가중치·결과를 마지막 축으로 붙인 한 곱이 세 곱과 동치임 |
| §3 `attention-three-steps-states` | 공식 한 줄 안 세 연산과 shape | 점수/softmax/가중합 숫자 격자 | 행별 비율이 합 1이고 그 비율로 V를 섞음. 2 query·3 key의 직사각 shape 범위가 명시돼야 함 |
| §3 `attention-scaling-states` | $\sqrt{d_k}$의 역할을 “균등화”로 오해 | 동일 logits의 전후 막대 | scaling은 점수 분산·softmax 포화를 제어하지만 attention을 균등하게 만들 것을 보장하지 않음 |
| §3 `causal-mask-states` | mask가 들어가는 순서 | 점수→$-\infty$→확률 0 격자 | 미래 칸은 softmax 전에 가려지고 이후 weight가 0이 됨 |
| §4 `multi-head-roles-states` | 여러 head가 복제인지 혼동 | 설계 logits 기반 3개 히트맵 | head마다 다른 패턴이 가능하되 특정 문법 역할이 자동 보장되거나 실제 학습 결과라고 단정할 수 없음 |
| §4 `head-split-concat-states` | reshape와 projection의 선후·축 | raw `X=arange(12)`를 앞/뒤 열로 분할 | head 축으로 접히는 대상은 projected Q·K·V이며 raw 입력 열을 곧바로 head에 배정한다는 결론은 거짓임 |
| §4 `head-loop-vs-parallel-states` | 수식 나열과 텐서 구현의 외형 차이 | head 나열/4D tensor 도식 | head별 같은 계산을 head 축을 포함한 batched matmul로 표현할 수 있음 |
| §5 `residual-stability-states` | residual과 norm의 효과를 분리하기 어려움 | no residual vs residual+LN norm 곡선 | 현재 비교는 두 변수를 동시에 바꾸고 LN 정의로 norm=4를 강제하므로 residual의 효과를 이 화면에서 귀속할 수 없음 |
| §5 `residual-path-states` | 순전파 더하기와 역전파 identity 항 연결 | 3상태 회로 | $1+J_F$에 identity 항이 존재하지만 전체 gradient의 보존·비상쇄를 보장하지는 않음 |
| §5 `layer-norm-steps-states` | 어느 축과 어느 단계가 정규화되는지 혼동 | `[2,4,6]` 막대 3상태 | affine 전 $\hat{x}$의 평균·분산과 실제 LN 출력의 $\gamma,\beta$ 적용 뒤를 구분함 |
| §6 `transformer-block-pipeline-states` | 다섯 절의 포함 관계·반복 범위 | 5상자 직렬 파이프라인 | 현재 그림은 single attention 뒤 multi-head, embedding 반복, FFN 누락을 보여 실제 transformer block으로 판독할 수 없음 |
| §6 `llm-causal-attention-states` | 순서·mask·문맥 참조 결합 | 토큰열+causal heatmap | 미래가 0인 범위 안에서 과거 토큰을 가중 참조함. 0.82는 고정 설명 fixture임 |
| §6 `vit-patch-states` | 이미지가 token sequence가 되는 과정 | 4×4 patch→token→position→weight | patch embedding과 위치가 준비되면 먼 patch도 한 attention 행에서 연결될 수 있음 |
| §6 `recsys-sequence-states` | 행동 기록과 언어 token의 대응 | item 상자·고정 weight | 과거 item Value를 가중해 다음 item 표현을 만들 수 있으며 표시 weight는 생산 모델 측정값이 아님 |

## 결함 유형 자가 점검 목록

1. 본문이 화면에 대해 하는 shape·수치·관계 주장이 실제 프레임과 같은가.
2. Q/K/V·head·단계 목록이 본문·formula·code·frame에서 같은 수와 순서인가.
3. 본문 대괄호 상태 라벨이 index와 글자 그대로 일치하고 화면 상태가 실제 존재하는가.
4. 결론을 가르는 입력·축·mask·affine·반복 범위가 화면에 보이는가.
5. frames 이관 시 좁은 폭/상태 전환에서 잘림·캔버스 점프가 없는가.
6. 같은 개념의 파랑/주황 색이 자산 사이에서 반대 뜻을 갖지 않는가.
7. `자주/보통/널리/반드시/유일` 같은 세계 주장에 범위와 근거가 있는가.
8. projection→reshape→attention→concat과 mask→softmax의 순서에 실제 의존 근거가 있는가.
9. visible 19개라면 171쌍에서 fixture·shape·색·결론 선공개가 충돌하지 않는가.
10. notes의 블록 수·수치·검수 완료 주장과 실제 source/frame/concept가 일치하는가.

## 절 사이로 넘어온 미해결 항목

- §2의 행벡터 $XW$ 규약과 `qkv-projection-states`의 열벡터 $Wx$ 규약이 충돌합니다.
- §3의 “scaling=균형 있게 참고” 결론이 §4의 sparse·역할별 head 해석과 함께 읽힐 때 attention은 항상 여러 토큰에 고르게 퍼져야 한다는 오개념을 만듭니다.
- §4의 raw $X$ head 분할이 §2의 learned projection을 지워, §6 파이프라인의 잘못된 QKV→single attention→multi-head 직렬 구조로 이어집니다.
- §5의 residual/LN 결론은 §6에서 “안정화 상자 하나”로 합쳐지며, MHA와 FFN 각각의 sublayer 경계를 읽지 못하게 합니다.
- notes의 현재 section 블록 수는 실제 `28/31/32/32/31/34`인데 `32/35/36/36/35/38`로 남아 있고, residual norm도 과거 `2.83` 기록과 현재 source의 `4.0`이 다릅니다. 실제 파일을 정본으로 삼습니다.

## 2026-07-31 후속 규율 — 코드 주석·출력 구조·빠진 관계 시각화

- 5개 code 블록을 다시 읽어 핵심 수학↔NumPy 결정을 설명하는 짧은 inline `#` 주석을 둡니다. 문법을 줄마다 번역하거나 이미 변수명이 말하는 내용을 반복하지 않습니다.
- concept code는 공식 rich `outputs[]` 계약이 없으므로 임의 필드를 넣지 않습니다. 표가 필요하면 code의 `explanation_md` 안 GFM 표, 행렬·히트맵·관계 그래프는 **같은 fixture를 쓰는 인접 visual**로 보여 줍니다.
- 8장은 3D 부족이 핵심 결함이 아닙니다. embedding/QKV는 숫자 행렬판, attention은 라벨이 있는 token×token 표·히트맵, transformer block은 파이프라인, graph 응용은 node-edge 구조가 기본입니다.
- §2 `qkv-matmul-grid`는 결과 격자만 보여서는 행×열 내적의 원인을 검산할 수 없습니다. 본문 fixture의 $X$, $W_Q/W_K/W_V$, 결과의 어느 행·열이 만나는지 같은 화면/상태에서 읽혀야 합니다.
- §4 multi-head 자료의 토큰 축은 본문이 부르는 6개 토큰 관계를 실제로 식별할 수 있어야 합니다. 무라벨 3×3 heatmap으로 `it→cat`, `ate→fish`, `slept→it`을 주장하지 않습니다.
- §6의 LLM·ViT·추천 자료는 결론 문구나 숫자열만 표시하지 않고, 누가 누구를 볼 수 있고 어떤 관계가 강조됐는지를 구조로 보여 줍니다. 그래프 응용도 토큰=노드, 이웃 범위, attention 관계를 판별할 visual이 필요합니다.
- §5는 기준선 PASS입니다. residual identity 항의 보장 범위, layer norm 단계·축·affine, pre/post 경계를 보호하고 코드 주석만 필요한 만큼 보강합니다.
- 현재 canonical과 staging은 6/6 동일한 후속 기준선입니다. 과거 baseline·notes의 오래된 frames 집계를 현재 불변식으로 사용하지 않습니다. 현재 index/HTML의 실제 항목 수·타입·visible ref를 작업 전후 다시 셉니다.

## 2026-07-31 후속 규율 — 수식 설명·접기·시각자료 재검수

- 대상 독자는 중학생 수준의 설명에서 출발해야 하는 AI 엔지니어 지망 대학생입니다.
- 모든 대표 공식과 인라인 수식은 접기를 열지 않아도 기호, 식의 결론, AI 사용 지점을 이해할 수 있어야 합니다.
- 항별 계산, 유도, 두 번째 수치 예시처럼 선택적으로 읽어도 되는 보충만 구체적인 제목의 `collapse`에 둡니다. 핵심 정의·판단 규칙·뒤 절이 인용하는 전제는 접지 않습니다.
- 직전 코드·행렬판·파이프라인 시각자료 PASS 항목은 보호하며, 새 수식 설명이 화면의 fixture와 충돌하지 않는지 다시 검증합니다.

## 2026-08-01 후속 목표 — 토큰·행렬·벡터공간을 하나의 계산 이야기로 연결

- 이번 라운드는 과거 정확성 PASS를 되돌리는 재저작이 아니라, **처음 보는 학습자가 계산의 원인과 다음 단계를 눈으로 이어 보게 만드는 시각 고도화**입니다.
- 현재 핵심 결함은 숫자 예시가 `the cat the` 3×4 → 별도 2×2 QKV → 별도 2×3 attention → 별도 6-token head로 끊겨, 한 토큰 행렬이 어떻게 문맥 표현으로 갱신되는지 추적하기 어렵다는 점입니다. fixture를 무리하게 하나로 통일하지는 않되, 바뀌는 지점과 이유를 화면·본문에서 분명히 밝힙니다.
- 각 절은 다음 세 관점 중 필요한 것을 분담합니다.
  - **텍스트 토큰 관점**: 누가 query이고 어떤 token/key/value를 참고하는지 읽습니다.
  - **행렬 관점**: 행=토큰, 열=특징, `행×열 내적`, `QK^T`의 token×token 표, 행별 softmax와 `weights·V`를 실제 숫자 격자로 검산합니다.
  - **벡터공간 관점**: embedding의 위치, Q·K 방향과 내적, residual의 벡터 덧셈처럼 방향·거리·각도가 실제 원인인 지점에만 좌표축과 화살표를 사용합니다. 행렬 계산을 근거 없는 공간 변형으로 바꾸지 않습니다.
- §1~§6은 `token id → embedding row → +position → X → Q/K/V → score matrix → mask → row-softmax → V weighted sum → heads → concat/W_O → residual/LN → block`의 포함 관계를 공유합니다. 각 시각자료는 이 사슬에서 자신이 맡은 입·출력 shape을 표시합니다.
- 직접저작 자산의 공통 `stage min-height:340px`(모바일 400px) 때문에 내용이 적은 상태에 큰 공백이 생기는 현재 구조를 보호하지 않습니다. 자산별 가장 큰 상태를 기준으로 안정적인 최소 높이를 정하되, 실제 내용보다 빈 캔버스를 크게 예약하지 않습니다.
- 벡터 좌표·내적 각도처럼 축이 의미를 갖는 2D 자료는 matplotlib→`mplsvg`를 우선합니다. token strip·행렬 격자·tensor reshape·architecture·graph는 직접저작 HTML/SVG를 사용합니다.
- math 트랙 규율대로 상태는 2~4개 이산 버튼만 사용하며 자동재생·슬라이더를 추가하지 않습니다. 298px·770px에서 내부 숫자 cell 잘림, token 축 9px 축소, 바깥 overflow, 상태별 높이 점프를 모두 검사합니다.
- §1 의미공간과 §3 Q·K 내적 방향은 현재 산문에만 있는 시각 앵커이므로 이번 라운드의 필수 보강 대상입니다. 반면 §5의 residual 통제 fixture와 LayerNorm affine 전후 설명, 5개 code/static output, 기존 수식의 보장 범위는 되돌리지 않습니다.
- 개선 에이전트는 staging section·visual source/HTML/index·저자 보고서만 수정합니다. canonical `concept.json` 병합, `notes.md`, frontend mirror, backend seed는 독립 검증 PASS 뒤 리더가 수행합니다.

## 2026-08-01 최종 재설계 규율 — attention-first와 하나의 문장 추적

이번 규율은 위의 “embedding부터 선형적으로 쌓는 흐름”보다 우선합니다. 사용자가 처음 보는 학습자에게 어텐션의 효용을 먼저 보여 달라고 명시했으므로, 8장은 결과 장면에서 출발해 필요한 수학을 한 겹씩 여는 구조로 다시 설계합니다.

### 첫 화면과 공통 문장

- 첫 화면은 정의·공식이 아니라 문장 **`The cat ate the fish, then it slept.`**에서 출발합니다. 표시 token strip은 구두점·관사 복잡도를 줄여 `[cat][ate][fish][then][it][slept]`로 고정하고, 원문→token strip의 변환을 화면에서 먼저 보여 줍니다.
- 학습자는 query token `it`이 과거 token 가운데 `cat`을 강하게 참고해 문맥 표현을 갱신하는 장면을 먼저 봅니다. 이어 `ate→fish`, `slept→it`처럼 query가 달라지면 참고 관계도 달라진다는 점을 비교합니다.
- 첫 장면의 역할은 “정답 관계를 증명”하는 것이 아니라 **어텐션은 각 token이 다른 token을 얼마만큼 참고할지 계산하는 장치**라는 관찰을 만드는 것입니다. 수치 확률을 먼저 외우게 하지 말고, 연결선 굵기·강조 cell·가중합의 입력/출력으로 관계를 읽게 합니다.
- 합성 숫자라는 경계는 장 전체에서 한 번만 짧게 둡니다: `이 장의 작은 숫자는 손계산용 고정 예제입니다. 실제 모델도 같은 연산을 학습된 값으로 반복합니다.` 같은 뜻을 유지하되, 개별 visual·본문마다 `설명용`, `실제 측정값 아님`, `증명 아님`, `fixture`를 반복하지 않습니다.

### 절별 기승전결

1. **§1 attention의 필요 → token/embedding/position**: 첫 장면에서 `it`이 `cat`을 참고하는 결과를 보여 주고, 컴퓨터가 단어와 순서를 계산하려면 token id→embedding row→+position이 필요하다는 질문으로 되감습니다. 기존 PE의 $d=4$, `PE(0)`, `PE(2)`는 보존하되, 의미공간 2D 면책 visual은 첫 흐름에서 제거하거나 대체합니다.
2. **§2 같은 token 벡터에서 Q·K·V를 만드는 이유**: 공통 문장의 `it` 한 행을 확대해 Q=무엇을 찾는가, K=나는 무엇을 나타내는가, V=전달할 내용이라는 역할을 잡습니다. 그 뒤 행벡터 오른쪽 곱과 2×2 손계산·fused QKV 동치를 검산합니다. 익명 `x`로 바뀌는 지점에는 “역할 장면→작은 계산판”이라는 한 문장 브리지만 둡니다.
3. **§3 유사도→score matrix→row softmax→V 혼합**: 같은 token strip을 token×token 행렬의 행·열로 바꾸고 `it` 행을 따라갑니다. 벡터 방향은 내적의 원인을 보이는 곳에만 사용하고, 수치판은 `0.707/0.401/6.017` 계약을 보존합니다. scaling과 causal mask는 같은 계산 사슬의 확대 장면으로 이어집니다.
4. **§4 한 관계 지도로 부족한 이유와 multi-head**: 공통 문장에서 head마다 동작 관계·대명사 관계·인접 관계 같은 서로 다른 관점을 동시에 볼 수 있음을 보여 준 뒤, projection→reshape→head attention→concat→$W^O$를 행렬/tensor 공간으로 확인합니다. 특정 head가 실제 모델에서 항상 특정 문법을 맡는다는 주장으로 확대하지 않습니다.
5. **§5 여러 블록을 지나도 정보를 잃지 않는 길**: `it`의 문맥 벡터가 attention 출력을 받은 뒤 residual로 기존 표현을 더하고, token 한 행 내부에서 LayerNorm을 거치는 장면으로 앞 절과 연결합니다. 기존 residual 통제 실험, identity 항 한계, LN 축·affine, pre/post-LN 정확성은 보호합니다.
6. **§6 전체 transformer와 도메인 확장**: 공통 문장을 embedding→MHA→residual/norm→FFN→residual/norm→next-token logits까지 회수합니다. 그 후 token의 뜻만 patch/item/node로 바꾸면 ViT·추천·그래프에도 같은 관계 계산이 적용된다는 비교로 마무리합니다. $n\times n$ 비용 판단을 마지막 실무 결론으로 둡니다.

### 시각자료 역할과 자산 정리

- 새 첫 visual은 최소 세 상태를 갖습니다: `① 문장 → 토큰`, `② it이 참고할 과거`, `③ 참고한 정보를 섞어 새 it 벡터`. 상태명은 본문 대괄호 라벨과 정확히 일치합니다.
- token 관계는 token strip + 연결선 또는 token×token matrix로, Q/K/V와 attention 계산은 숫자 격자로, embedding·내적·residual처럼 방향이 원인인 부분만 벡터공간으로 표현합니다. 3D는 이 장의 핵심 관찰을 더 선명하게 만들지 못하므로 기본 선택이 아닙니다.
- 첫 절의 `embedding-position-vector-states`는 사용자 불만의 직접 원인이라 주 흐름에서 유지하지 않습니다. 기존 `llm-causal-attention-states`가 맡은 초반 동기 역할은 새 첫 visual로 이동하고, §6에서는 중복되지 않게 전체 LLM 출력 경로 역할로 바꿉니다.
- §3의 `attention-token-vector-matrix-states`는 별도 fixture 해명 중심이 아니라 `it` query의 Q 방향→각 K와의 내적→score row로 읽히게 재설계합니다. `attention-three-steps-states`는 score matrix→row softmax→V weighted sum의 주 계산판을 맡습니다.
- 직접저작 생성기의 공통 상단 `fixture — ...` 자동 삽입을 제거합니다. 화면에 꼭 필요한 입력 shape·고정 숫자는 자연어 readout이나 matrix label로만 표시합니다.
- 각 절은 주 visual 3~4개를 원칙으로 하고, 같은 결론을 다른 그림으로 반복하는 자산은 concept에서 비노출 처리합니다. index의 숨김 자산은 삭제하지 않고 정합성만 유지합니다.
- 298px·360px·770px·desktop에서 내부 스크롤, 넓은 공백, 상태별 높이 점프, 9px 이하 token/축 라벨을 허용하지 않습니다. 모든 상태 버튼은 직접 눌러 다음 상태 답이 앞 상태에 노출되지 않는지 확인합니다.

### 참고 강의에서 차용할 것은 표현이 아니라 학습 순서

- 어텐션이 필요한 장거리 관계를 먼저 제시하고 self-attention으로 전환하는 동기 구조.
- query token 하나가 모든 key token을 비교하는 모습을 큰 token×token 판으로 읽게 하는 구조.
- token embedding 행렬이 transformer block을 지나 vocabulary logits·softmax로 이어지는 끝점까지 보여 주는 구조.
- 참고 영상의 고유 문장·화면 구도·디자인을 복제하지 않고, SsenbAI의 공통 문장·Paper & Ink 토큰·유한 상태 HTML로 다시 저작합니다.
## 2026-08-02 엄격 렌더 재검수 — 8.1

- 대상 학습자: 중학생 수준의 수학 감각에서 출발하는 AI 엔지니어 지망 대학생.
- 사용자 확정 목표: `vector-similarity-3d-states`를 q·k 화살표 두 개가 아니라 여러 단어가 떠 있는 3차원 의미 공간으로 만들고, attention이 내적으로 후보 단어를 비교해 의미적으로 가까운 관계를 고르는 장면을 한눈에 이해시킨다.
- 학습 화면에 제작 방식·렌더링 환경·fallback을 설명하는 시스템 문구(`WebGL이 꺼진 환경에서도…`)를 노출하지 않는다.
- 실제 모델의 Q·K가 문맥에 맞게 학습된 표현이라는 경계를 유지하고, 3차원은 교육용 축소임을 학습 내용으로만 설명한다.
- 보호 항목: RNN 병목→attention 필요성, 내적과 방향의 관계, 이후 token attention·QKV 행렬·scaled attention·위치 인코딩으로 이어지는 순서, section id/title 및 기존 수치 검증 계약.
- 렌더 게이트: 360/772/1200px에서 실제 캡처를 육안 판독하고, 단어·선·점수표가 읽히며 가로 넘침·내부 스크롤·과도한 공백·시스템 기록 노출이 0이어야 한다.

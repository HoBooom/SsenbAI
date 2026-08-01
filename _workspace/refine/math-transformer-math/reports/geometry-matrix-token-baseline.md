# 수학 8장 `math.transformer-math` 토큰·행렬·기하 후속 기준선 검증

## 판정: FAIL

- **진단 점수: 86/100** — 점수는 개선 우선순위용이며, 게이트는 아래 학습 훼손 결함 4건 때문에 FAIL입니다.
- 절별 점수: §1 **84**, §2 **78**, §3 **84**, §4 **86**, §5 **95**, §6 **89**.
- 현재 설명은 개별 공식과 수치 계산은 정확하지만, 처음 보는 학습자가 **한 짧은 문장의 토큰이 행렬이 되고 한 Transformer block을 통과하는 과정**을 끝까지 추적할 수 없습니다. 벡터공간 관점도 실제로 필요한 두 지점에서 산문으로만 남습니다.
- 과거 PASS를 재사용하지 않았습니다. canonical·staging·HTML/source/index·실제 Chrome DOM을 현재 파일에서 다시 검사했습니다.

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- 이번 산출물은 강화된 토큰·행렬·기하 목표에 대한 **새 기준선**입니다. staging 6개 section과 canonical `concept.json`의 대응 객체는 **6/6 exact match**이므로 개선 diff는 없습니다.
- canonical과 frontend concept는 byte-identical이고, canonical/frontend visual index도 byte-identical입니다.
- 현재 flow 블록 수는 `28/31/32/32/33/35`, collapse는 전 절 **0개**, code는 **5개**, 노출 visual은 **20개**, 숨김 legacy frames는 **1개**입니다.
- 직전 라운드에서 해소된 항목은 현재도 해소 상태입니다: §2 행벡터 `XW` 규약, §3 scaling 비보장 범위, §4 projected QKV 뒤 reshape, §5 동일 `F(h)` residual 통제와 `I+J_F` 설명, §6 실제 block의 MHA·FFN 두 경계.

## 접힘 통독 검사

- 6개 절 모두 collapse 0개라 접기를 열지 않는 경로가 전체 경로입니다.
- 산문만 따라가면 `embedding+position → Q/K/V → score/softmax/V 가중합 → multi-head → residual/LN → 응용`의 명목상 순서와 각 절의 왜 배우는지·AI 사용 지점에는 도달합니다.
- 그러나 수치·시각 경로에서는 §1의 `the cat the`가 §2부터 사라지고, §2의 Q/K/V도 §3 입력으로 이어지지 않습니다. 따라서 접힘 통독은 개별 정의에는 도달하지만 새 목표인 **한 fixture의 연속 계산 이해**에는 도달하지 못합니다.

## 하류 인용 보존 확인

- §1의 token id=주소·embedding+position, §2의 Q/K=점수·V=내용, §3의 행별 softmax·mask 순서, §4의 projected QKV→reshape→concat·`W^O`, §5의 residual/LN 경계는 §6에서 의미상 회수됩니다.
- 삭제된 문장을 뒤 절이 허위로 부르는 경우는 없습니다.
- 문제는 문장 인용의 소실이 아니라 **fixture와 shape의 전달 소실**입니다. §1 `3×4 X` → §2 별도 `2×2 X` → §3 별도 `Q(2×2), K/V(3×2)` → §4 별도 `3×4` reshape와 6-token heatmap으로 바뀌어, 앞 절의 출력이 다음 절 입력이라는 말을 숫자로 확인할 수 없습니다.

## 실제 학습 훼손 결함

### [심각도: 중대] 하나의 토큰 fixture가 계산 경계를 건너가지 않습니다

- **위치**: §1 `embedding-lookup-states`·`position-added-input-states` → §2 QKV code/두 행렬 visual → §3 `attention-three-steps-states` → §4 head visual → §6 block pipeline
- **무엇이 아쉬운가**: §1은 `the cat the`, id `[2,4,2]`, embedding `X:(3,4)`로 시작하지만 위치 덧셈은 pos 0·2 두 행만 보여 줍니다. §2는 토큰 이름 없는 새 `X=[[1,2],[0,1]]:(2,2)`를 사용합니다. §3은 다시 별도 `Q:(2,2), K/V:(3,2)`의 직사각 cross-attention fixture로 바뀌며 §2 Q/K/V 수치를 사용하지 않습니다. §4는 `arange(12):(3,4)` shape fixture와 `cat ate fish then it slept` 6-token 표를 따로 사용하고, concat·`W^O`는 shape 카드만 남습니다. §6 pipeline도 구체 토큰·숫자 없이 구조 이름만 회수합니다.
- **왜 문제인가**: 처음 보는 학습자는 각 절의 계산을 따로 따라 할 수는 있어도 “이 토큰 행이 바로 이 Q/K/V 행이 되고, 이 점수 행과 가중합을 거쳐 다음 표현이 된다”는 핵심 인과를 검산할 수 없습니다. 토큰·행렬·block 관점이 하나의 모델 계산이 아니라 서로 다른 예제 묶음으로 저장됩니다.

### [심각도: 중대] 벡터공간을 실제로 부르는 지점에 기하 관찰 근거가 없습니다

- **위치**: §1 flow 6~7 `embedding 테이블은 학습되는 의미 지도`, §3 flow 7~9 `내적은 방향이 맞는 정도`
- **무엇이 아쉬운가**: §1은 토큰 벡터가 비슷한 방향·거리·코사인 유사도로 의미가 가깝다고 설명하고, §3은 `[1,0]`과 세 Key의 내적 `1,0,-1`을 방향 정렬로 설명합니다. 노출 20개 visual 중 이 두 주장에 대응하는 점·벡터 화살표·각도·방향 비교 장면은 0개입니다. 반면 행렬곱 visual은 숫자 격자를 사용해 근거 없는 2D 기하로 대체하지 않은 상태입니다.
- **왜 문제인가**: 새 목표의 세 축 중 토큰과 행렬은 화면에서 관찰되지만 벡터공간 축만 언어적 비유로 남습니다. 초심자는 “방향이 비슷하다”와 `QK^T`의 큰 내적이 같은 사실이라는 연결을 보지 못하고, embedding 의미공간과 attention score를 별개 개념으로 암기하게 됩니다.

### [심각도: 중대] fused QKV의 독립 세 투영이 화면에서 직렬 과정처럼 보입니다

- **위치**: `fused-qkv-states`의 **[수학: 세 갈래 투영]** 상태; 공통 renderer의 `.panel:not(:last-child):after`; 770px 실제 렌더
- **무엇이 아쉬운가**: 화면은 `X·W_Q → X·W_K → X·W_V` 세 카드를 자동 화살표로 직렬 연결합니다. 실제 계산은 같은 X에서 세 투영이 독립적으로 갈라지지만, 화면의 공간 문법은 앞 결과가 다음 계산으로 들어가는 순서를 나타냅니다. 세 카드에는 실제 X·W 값이나 마지막 축의 병치가 없고 모두 같은 카드 템플릿입니다. 770px stage 340px 중 실제 콘텐츠는 약 140px이며 위·아래 공백이 각각 약 100px입니다.
- **왜 문제인가**: 학습자는 fused 이전의 세 계산을 병렬 분기 대신 Q→K→V 순차 변환으로 읽을 수 있습니다. 이 오독은 바로 다음 attention에서 Q·K·V가 동시에 존재한다는 전제를 흔들며, 큰 빈 무대는 화면이 제공하는 계산 근거가 적다는 문제를 더 두드러지게 합니다.

### [심각도: 중대] 좁은 화면의 핵심 숫자와 상태 높이가 안정적으로 유지되지 않습니다

- **위치**: `position-added-input-states`의 **[위치를 더한 뒤]**, `embedding-lookup-states` 전 상태, `llm-causal-attention-states` 전 상태
- **무엇이 아쉬운가**: 298px Chrome에서 PE 결과 셀 `1.409`는 22px 셀 안에서 24px, `-0.616`은 27px로 넘쳐 이웃 숫자와 거의 붙습니다. 770px에서도 `-0.616`은 36px 셀보다 2px 넓습니다. 상태 전환 시 문서 높이는 embedding lookup이 298px에서 최대 **53px**·770px에서 **21px**, LLM visual이 770px에서 **55px** 바뀝니다.
- **왜 문제인가**: PE 성분별 덧셈은 §1에서 X를 만드는 핵심 수치 근거인데 숫자 경계가 흐려져 한 성분을 독립 값으로 읽기 어렵습니다. iframe 자동 높이 환경에서는 버튼 클릭 때 뒤 본문이 이동해 같은 좌표를 비교하는 상태 학습도 끊깁니다.

## 노출 시각자료 20개 전수 — 목적·관찰·판단

| 절 / visual (상태) | 목적 | 실제 관찰과 판단 |
|---|---|---|
| §1 `embedding-lookup-states` (3) | id=행 주소 | row 0~4와 선택 2·4는 보이며 주소 판단은 가능. 상태 높이 점프와 다음 절로 이어지지 않는 `3×4 X`가 남음. |
| §1 `position-added-input-states` (2) | embedding+PE 성분 덧셈 | pos 0·2 결과는 맞지만 전체 문장 X가 아니고 좁은 폭에서 `1.409/-0.616` 셀이 넘침. |
| §1 `positional-encoding-frequency-states` (3) | 차원별 빠른/느린 주파수 | 동일 viewBox에서 고·저주파와 겹침을 관찰해 여러 속도 판단 가능. |
| §2 `qkv-projection-states` (3) | 행벡터 `xW`와 세 가중치 | 실제 x·W·결과 격자가 있어 convention과 역할 분리 판단 가능. |
| §2 `qkv-matmul-grid` (3) | 행×열 내적으로 Q/K/V 한 칸 검산 | `Q11=1×1+2×1=3`과 세 가중치 비교가 직접 보임. 이 장의 행렬 계산 시각자료 중 가장 완결됨. |
| §2 `fused-qkv-states` (2) | 세 곱과 한 fused 곱의 동치 | fused→chunk 상태는 읽히지만 separate 상태의 자동 화살표가 독립 투영을 직렬처럼 표시함. |
| §3 `attention-three-steps-states` (3) | score→행 softmax→V 가중합 | `2×3→2×3→2×2`와 `0.707/0.401/6.017`은 맞음. 화면은 단계별 결과판 한 장씩이라 앞 절 Q/K/V와 행×열 원인을 함께 추적하지 못함. |
| §3 `attention-scaling-states` (2) | scaling과 포화 완화 | 90.1%→29.1%, 순위 유지, 균등 보장 아님을 정확히 관찰 가능. |
| §3 `causal-mask-states` (3) | mask→`-∞`→softmax 0 | t1~t4 Query×Key 축과 미래 칸이 있어 적용 순서 판단 가능. |
| §4 `multi-head-roles-states` (3) | 같은 토큰의 서로 다른 head 패턴 | 6×6에서 지정 교차점을 찾을 수 있고 설명용 fixture 한계도 표시됨. |
| §4 `head-split-concat-states` (4) | projected QKV reshape와 concat | raw X와 projected Q 구분 및 shape는 보임. split 이후는 숫자 없이 shape 카드라 앞 계산의 값은 추적되지 않음. |
| §4 `head-loop-vs-parallel-states` (2) | 수학 나열과 batched head 축 대응 | `(batch,heads,seq,d_head)` 병렬 의미 판단 가능. |
| §5 `residual-stability-states` (2) | 동일 F에서 `+h`만 비교 | 두 조건 통제가 소스·화면과 일치하고 보장 범위도 제한됨. |
| §5 `residual-path-states` (3) | 순전파 더하기와 `I+J_F` | `[2,1]+[0.3,-0.2]`와 identity 직접 경로·비보장 경계를 읽을 수 있음. |
| §5 `layer-norm-steps-states` (3) | token 내부 축과 affine 전후 | `[2,4,6]→[-2,0,2]→[-1.225,0,1.225]` 및 `γx̂+β` 범위가 정확함. |
| §6 `transformer-block-pipeline-states` (4) | block 포함 관계·반복 범위 | embedding 반복 밖, MHA/FFN 두 경계는 정확함. 구체 fixture 없이 구조 카드로만 종합됨. |
| §6 `llm-causal-attention-states` (3) | 6-token causal 범위와 장거리 참조 | `it→cat=0.82`, 미래 0, 설명용 한계를 읽을 수 있음. 상태 간 높이 55px 변화가 있음. |
| §6 `vit-patch-states` (4) | patch→token→position→attention | 4×4 공간과 patch 15의 대상 위치를 관찰해 원거리 연결 판단 가능. |
| §6 `recsys-sequence-states` (3) | item 기록과 weight 대응 | item 이름과 다섯 weight가 같은 열에 있어 Value 혼합 판단 가능. |
| §6 `graph-neighbor-attention-states` (3) | edge가 정하는 가시 범위 | E의 이웃 A/C/D, 비이웃 B, weight와 Value 집계를 node-edge 구조로 판단 가능. |

- 전수 증거: **20개 / 58상태**를 298px·770px에서 실제 Chrome으로 열어 상태를 모두 클릭했습니다.
- 자산 쌍은 **190쌍 = 20×19/2**를 fixture·token 문면·shape·색·상태 순서·결론 선공개 관점에서 대조했습니다. 같은 절 22쌍과 절 경계 168쌍 중, 절 내부 수치 충돌은 없었지만 연속 절 경계의 fixture 전달 단절이 위 첫 결함으로 확인됐습니다.

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓** — 재발: fused QKV의 산문은 세 갈래이지만 화면 화살표는 직렬입니다.
2. **목록·판본 어긋남** — 연속 계산 판본이 `3×4 → 2×2 → 2×3 → 6×6`로 바뀌며 한 fixture의 출력/입력 계약이 없습니다.
3. **인용 문자열이 화면에 없음** — 상태 라벨·토큰·q/k/t·patch/item/node 문자열은 모두 존재합니다.
4. **결론 변수 미노출** — embedding 의미공간의 방향/거리와 Q·K 내적 방향이 화면에 없어 벡터공간 결론의 관찰 변수가 닫혀 있습니다.
5. **공백·잘림·내부 overflow** — PE 숫자 셀 overflow, 상태별 21~55px 높이 변화, fused stage의 상하 각 약 100px 공백을 실측했습니다.
6. **색 충돌** — 결론을 반대로 읽게 하는 전역 색 극성 충돌은 찾지 못했습니다.
7. **무출처 빈도·최상급** — RoPE/pre-LN 빈도 문장이 있으나 인접 범위 제한과 citations가 있고 이번 게이트 결함으로 보지 않았습니다.
8. **순서 없는 것에 순서 주장** — fused separate 화면의 화살표가 독립 투영에 순서를 부여합니다. mask→softmax 등 실제 의존 순서는 맞습니다.
9. **자산 간 상호작용** — 190쌍 대조에서 색·수치의 직접 충돌은 없고, 절 경계 fixture 단절과 동일 6-token 관계의 §4 `0.83`/§6 `0.82`가 서로 다른 설명용 fixture라는 점을 확인했습니다.
10. **“반영했다”와 실제** — 현재 구조·수치·mirror 주장은 재현됐습니다. 신규 저자 보고는 없으며 과거 PASS를 새 목표의 PASS로 간주하지 않았습니다.

## 자동·브라우저 증거

- `validate_concept`: violations **0**.
- `mathcheck.py --legacy-ok`: 노출 HTML **20/20 PASS**.
- code 직접 실행: exit 0, `static_output` **5/5 exact**, 주석 수 `2/2/3/3/2 = 12`.
- index: **21 = interactive 20 + hidden frames 1**, visible ref 20·unique 20, missing/orphan/bound mismatch 0.
- Chrome 실측: **298px 58상태 + 770px 58상태 = 116상태**, body 바깥 horizontal overflow 0, 최대 높이 687px/631px로 `max_height_px:720` 초과 0.
- 6×6 token matrix는 298px에서 컨테이너 overflow 0이고 행·열 문면은 존재합니다. 축 라벨은 9px로 표시됩니다.
- canonical/frontend concept와 index는 각각 동일합니다.

## 분량

| 절 | 주 흐름 | collapse | visual | code | 추정 |
|---|---:|---:|---:|---:|---:|
| §1 | 6,357자 | 0 | 3 | 1 | 16.09분 |
| §2 | 5,588자 | 0 | 3 | 1 | 14.81분 |
| §3 | 5,440자 | 0 | 3 | 1 | 14.57분 |
| §4 | 5,712자 | 0 | 3 | 1 | 15.02분 |
| §5 | 6,197자 | 0 | 3 | 1 | 15.83분 |
| §6 | 5,985자 | 0 | 5 | 0 | 14.97분 |

- 평균은 약 **15.22분**입니다. §1·§5는 개별 상단을 넘지만 이번 FAIL의 직접 사유는 분량이 아니라 연속 fixture·벡터공간 근거·화면 인과·좁은 폭 안정성입니다.

## 남은 관찰 (PASS 사유 아님)

- §3 softmax 일반식의 합 상한 `n`은 앞 문단의 `n_q,n_k`와 문면이 다릅니다. 행별 설명과 코드 `axis=1`로 Key 축을 추론할 수 있어 차단 결함으로 올리지 않았습니다.
- 298px의 6×6 token 행·열 라벨은 9px이지만 실제 문자열과 지정 교차점은 판별됐고 컨테이너 overflow는 없었습니다. 판독성 하한에 가까운 비차단 관찰입니다.
- 여러 direct-layout 자산이 340/400px 최소 stage에 138~200px 콘텐츠만 가운데 배치합니다. `fused-qkv-states`는 잘못된 공간 인과와 겹쳐 결함에 포함했고, 나머지는 단독으로 학습을 무너뜨리지 않아 여기 남깁니다.

## 자가신고 0건에 대한 판단

- 이번 새 기준선에는 신규 저자 자가신고가 없습니다.
- BRIEF·과거 보고의 현재 구조 주장 7건(canonical=staging 6/6, code 5, 주석 12, static 5/5, visible 20/state 58, index 21, frontend mirror)은 모두 직접 확인했습니다.

## 잘 된 점 (되돌리지 말 것)

- §1의 token id=주소, 실제 row lookup, `embedding+PE`, `d=4` 손계산과 sin/cos 짝을 보호합니다.
- §2의 행벡터 `XW` convention, 실제 X/W/result 동시 노출, `Q11` 행×열 검산, Q/K=점수·V=내용 구분을 보호합니다.
- §3의 직사각 attention shape, `0.707→0.401→6.017`, 행별 softmax, scaling이 균등화를 보장하지 않는 경계, mask→softmax 순서를 보호합니다.
- §4의 raw X/projected QKV 구분, projection→reshape→head attention→concat→`W^O`, 설명용 head fixture 한계를 보호합니다.
- §5의 동일 `F_l(h)` residual 통제, Jacobian·identity의 작은 수치 설명과 비보장 경계, LayerNorm 축·affine 전후·pre/post-LN 구분을 보호합니다.
- §6의 embedding 반복 범위, MHA가 scaled attention을 포함하는 관계, MHA·FFN 두 sublayer와 두 residual/norm 경계, LLM·ViT·추천·그래프의 서로 다른 가시 범위를 보호합니다.
- code 주석 12개와 `static_output` 5/5, 20개 visual의 58개 이산 상태, 설명용 fixture를 실제 모델의 이해·인과 증거로 과장하지 않는 문장을 보호합니다.

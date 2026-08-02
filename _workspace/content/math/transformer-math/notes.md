# 저작 노트 — math.transformer-math 8장 전면 재구성

## 이번 구현 범위 (2026-08-01)

- 라이프사이클을 `in_review`에서 `draft`로 되돌렸습니다. 8장 전체 개편 중 8.1만 학습자 검수 가능한 완성 상태이고, 8.3·8.5는 목차와 학습목표만 확정한 `planned` 섹션입니다.
- 새 8.1 `attention-from-rnn-to-transformer`를 RNN 구조·병목 → attention 등장 → 벡터 유사도 → 토큰 가중치 → Q·K·V → scaled dot-product·softmax·가중합 → positional encoding의 인과 흐름으로 완성했습니다.
- 기존 완성 섹션은 의미가 맞는 위치에 보존했습니다: 기존 multi-head → 새 8.2, residual·layer norm → 새 8.4, AI 응용 종합 → 새 8.6. 기존 8.1~8.3의 중복 본문은 새 8.1로 통합했습니다.
- 8.3 masking·자기회귀와 8.5 attention·FFN·encoder/decoder 전체 흐름은 이번에 완성된 것처럼 보이지 않도록 `status:"planned"` 및 학습자 노출 개선 예정 콜아웃으로 명시했습니다.

## 새 8장 목차

1. 어텐션의 탄생 — RNN 병목에서 Q·K·V와 위치 정보까지 (완성)
2. multi-head attention — 여러 관점으로 동시에 보기 (기존 완성 본문 보존)
3. 마스킹과 자기회귀 — 미래를 가리고 다음 토큰 예측하기 (planned)
4. residual과 layer norm — 깊게 쌓아도 무너지지 않게 (기존 완성 본문 보존)
5. 트랜스포머 블록 전체 흐름 — attention·FFN·인코더·디코더 (planned)
6. AI 연결: LLM·ViT·추천·그래프 — 하나의 수식, 여러 분야 (기존 완성 본문 보존)

2026-08-02 실제 수리에서 `_workspace/content/curriculum.json`, `frontend/src/content/curriculum.json`, `_workspace/content/math/sub_topics.json`, `frontend/src/content/curriculum-data.ts`의 6개 목차를 현재 `concept.json` section 순서·제목으로 동기화했습니다. 앞선 기록은 `curriculum-data.ts`와 현재 section 계약을 확인하지 않은 상태에서 완료로 적혀 있었으므로 이 검증 기록으로 대체합니다.

## 8.1 콘텐츠 축

- ① 개념: attention을 "Q와 K의 벡터 유사도를 가중치로 바꾸고 V를 섞는 연산"으로 정의했습니다.
- ② AI 연결: 번역 RNN의 병목에서 시작해 GPT 다음 토큰, ViT 패치 관계까지 연결했습니다.
- ③ 수학↔코드 표기: 전치는 `K.T`, 행별 softmax는 `axis=1`, 마지막 가중합은 `weights @ V`로 대응시켰습니다.
- ④ 코드: NumPy attention 1개와 sinusoidal PE 1개를 소규모·결정론 코드로 제시했습니다. 두 `static_output`은 실제 실행 결과와 바이트 일치를 확인했습니다.
- ⑤ 실무: 문장·배치를 큰 행렬곱으로 병렬 처리하는 이유와 learned PE·RoPE 대안을 짧게 안내했습니다.

## 접기(collapse) 설계

본문의 인과 흐름은 유지하되 초심자가 수식에서 막힐 때 선택적으로 더 내려갈 수 있도록 design-v2의 기존 계약인 `type:"collapse"`, `title`, `blocks`, `default_open:false`를 사용했습니다. 긴 통합 절인 8.1에는 사용자의 "접기를 적극 활용" 요구에 따라 공식·shape·배경별로 6개를 두었으며, 필수 개념은 접기 밖에서도 이해되도록 작성했습니다.

- RNN 상태 갱신식의 네 단계
- RNN 병목·긴 거리 의존성·순차 계산 문제
- 내적과 코사인 유사도의 차이
- Q·K·V shape 표
- attention 공식 네 조각의 필요성
- sin·cos 쌍·다중 주파수·상대 이동 회전의 이유

## 시각자료 설계-우선 기록

### 난점 스캔 → 표현 선택

1. **RNN 구조와 병목**: 토큰이 순차적으로 전달되고 마지막 고정 길이 벡터에 압축된다는 두 문제를 산문만으로 동시에 잡기 어렵습니다. 데이터 흐름 아키텍처가 가장 명확하므로 각진 상태 박스와 화살표를 직접 배치한 Route A HTML/SVG 3상태를 선택했습니다.
2. **벡터 유사도**: "내적이 방향 유사도"라는 말을 고차원 정의만으로 받아들이기 어렵습니다. 실제 3차원 좌표를 고정 등각 투영한 SVG 벡터장으로 aligned/orthogonal/opposite 3상태를 구성했습니다.
3. **집중한다는 말의 수치적 의미**: 추상적인 집중을 실제 토큰과 가중치로 연결하기 어렵습니다. 문장 토큰·연결선 굵기·합이 1인 막대를 함께 보여주는 Route A HTML/SVG 2상태를 선택했습니다.
4. **Q·K·V 생성**: 같은 X에서 세 결과가 나온다는 설명만으로 행렬곱의 실제 칸 계산을 놓치기 쉽습니다. 실제 숫자가 든 정사각 행렬표 X×W=Q/K/V를 Route A HTML/SVG 3상태로 구성했습니다.
5. **attention 공식**: 한 줄 공식에서 점수·스케일·확률·출력의 shape과 의미가 섞입니다. 동일한 고정 Q·K·V에서 계산한 숫자 행렬을 Route A HTML/SVG 4상태로 단계화했습니다.
6. **sin·cos를 쓰는 이유**: 파형 그래프만 보면 "주기 함수다"만 남고 2축 좌표·상대 이동 성질을 이해하기 어렵습니다. 원 위 sin/cos 쌍, 여러 주파수 시계, 같은 Δ의 같은 회전을 matplotlib→token SVG HTML(Route C) 3상태로 전면 재설계했습니다.

### 스토리보드와 flow 위치

- `rnn-bottleneck-states`: RNN 정의 직후 [순차 처리] → [고정 벡터 압축] → [긴 전달 경로]. RNN 공식과 접기 설명 앞에 둡니다.
- `vector-similarity-3d-states`: attention 정의 직후 [같은 방향] → [직각] → [반대 방향]. 내적 공식으로 착지합니다.
- `token-attention-weight-states`: 내적 설명 뒤 [it→cat 집중] → [tired의 분산 참고]. 수치 가중치 정의로 착지합니다.
- `qkv-matrix-pipeline-states`: QKV 역할 정의 뒤 [XW_Q] → [XW_K] → [XW_V]. shape 접기로 이어집니다.
- `attention-matrix-steps`: attention 파이프라인 설명 뒤 [QKᵀ] → [√d scale] → [softmax] → [×V]. 전체 공식과 NumPy 코드로 이어집니다.
- `positional-encoding-frequency-states`: attention이 순서를 모른다는 설명 뒤 [sin/cos 원좌표] → [다중 주파수 시계] → [같은 Δ 회전]. "왜 사용하는가" 접기와 PE 코드로 이어집니다.

## 수학 정확성·디자인 자체검증

- 신규 6종은 DESIGN v3.1에 맞춰 자체완결 HTML로 구성했습니다. Route A는 직접 SVG, 그래프는 `mplsvg`를 사용하며 한글 학습 라벨과 영문 용어를 함께 보존했습니다.
- QKV 표와 attention 4단계의 숫자는 소스에서 실제 NumPy 행렬곱으로 계산합니다. 손그림 근사값을 사용하지 않았습니다.
- 3D 벡터 유사도는 정규화한 벡터의 실제 내적을 표기합니다. aligned=약 1, orthogonal=0, opposite=-1입니다.
- PE 상대 이동 프레임은 각도 = 위치×주파수, 회전량 = Δ×주파수를 실제 계산합니다. 10000은 증명되는 유일값이 아니라 원 논문의 고정 스케일임을 본문에 명시했습니다.
- index의 `type:"interactive"`·asset·sandbox 정합과 외부 요청 부재를 확인했고, `tools/viz/mathcheck.py`로 6종 모두 독립 수학 정의 교차검증을 통과했습니다.

## DESIGN v3.1 HTML 이관 기록

8.1의 신규 6종은 상태 수와 학습 순서를 보존하면서 `frames` 참조를 끊고 자체완결 HTML로 이관했습니다. 기존 WebP는 회귀 비교용으로 보존하며, 옛 렌더러는 `attention-foundations.v2-frames.py.bak`, `positional-encoding-frequency-states.v2-frames.py.bak`으로 보존했습니다.

- 경로 A(자유 배치): RNN 흐름, 토큰별 가중치, Q·K·V 숫자 행렬표, attention 계산 4단계. 박스·화살표·행렬 칸의 상대 배치 자체가 학습 포인트이므로 직접 SVG가 적합합니다.
- 3D 벡터 경로(Route A SVG): 최초 Plotly/WebGL 구현은 버튼과 readout만 나오고 벡터 무대가 공백으로 남는 실제 학습 화면 회귀가 확인됐습니다. 이 개념의 핵심은 자유 회전이 아니라 같은 방향·직각·반대 방향의 유한 비교이므로, 실제 3차원 좌표를 고정된 원근으로 투영한 SVG로 교체했습니다. WebGL이 꺼진 환경에서도 축·격자·벡터·각도 호가 항상 보이며 수학 트랙의 연속 조작 금지 원칙에도 맞습니다.
- 경로 C(`mplsvg`): positional encoding은 축·눈금·sin/cos 곡선·여러 주파수의 정렬이 핵심이라 matplotlib에서 그린 뒤 토큰 SVG HTML로 내보냈습니다.
- 모든 상태 버튼은 `aria-pressed`를 가지며, 외부 요청 없이 고정 fixture로 재현됩니다. 수치 자산은 `viz-math`의 JS 계산과 독립 SymPy 정의를 교차검증합니다.

### 제작 전 네 질문

1. **무엇을 잘못 생각하기 쉬운가?** attention을 사람이 정한 강조 규칙으로, Q·K·V를 입력의 단순 복사본으로, positional encoding의 sin·cos를 이유 없는 공식으로 오해하기 쉽습니다.
2. **무엇을 바꾸거나 비교하는가?** RNN의 전달 방식, query-key 사이 각도, query 토큰, Q/K/V 투영 행렬, attention 계산 단계, positional encoding의 주파수와 위치 차이를 상태별로 비교합니다.
3. **어떤 변화·실패를 관찰하는가?** 순차 경로가 길어지고 마지막 벡터에 정보가 몰리는 현상, 방향에 따라 내적 부호가 바뀌는 현상, query에 따라 가중치가 이동하는 현상, 점수가 확률과 문맥 벡터로 바뀌는 과정, 같은 Δ가 같은 위상 차이를 만드는 현상을 관찰합니다.
4. **관찰 뒤 어떤 결정을 내릴 수 있는가?** 긴 문맥에는 직접 참조하는 attention이 필요하고, Q·K 점수로 참고 위치를 정한 뒤 V를 섞어야 하며, 순서가 없는 attention에는 여러 주파수의 위치 신호를 더해야 한다고 판단할 수 있습니다.

### 관찰 → 판단

- 마지막 상태 하나에 압축되고 전달 경로가 길어짐 → 모든 위치를 직접 비교하는 attention이 필요합니다.
- 벡터가 같은 방향일 때 점수가 크고 query가 바뀌면 가중치도 이동함 → attention의 '집중'은 Q·K 벡터 유사도에서 나온 수치 분포입니다.
- softmax 뒤 행의 합이 1이고 V 곱 뒤 문맥 벡터가 생김 → softmax는 비교 점수를 혼합 비율로, V는 그 비율로 가져올 실제 내용으로 해석합니다.
- sin·cos의 크기는 유지되고 같은 Δ는 같은 회전을 만듦 → 여러 주파수 쌍은 절대 위치와 상대 거리를 함께 제공하는 안정적인 순서 신호입니다.

## 8.2 multi-head attention 개선 (2026-08-01)

- 기존 단일 히트맵 흐름을 세 난점으로 분리했습니다: `head-split-concat-states`의 X→학습 투영→head별 attention→Concat+$W^O$, `multi-head-pattern-states`의 서로 다른 weight 패턴, `head-loop-vs-parallel-states`의 수학 나열↔배치 텐서 대응입니다.
- 고정 fixture는 손계산을 위해 열 선택 투영과 $Q_i=K_i=V_i=XW_i$를 사용합니다. 본문·그림·코드 모두 이 단순화를 밝히고, 실제 모델에서는 $W_i^Q,W_i^K,W_i^V$가 서로 다른 조밀 행렬로 학습됨을 명시했습니다.
- 학습자에게 보이는 head 번호를 `0,1,…,h-1`로 통일했습니다. 대표 공식도 $\operatorname{Concat}(\operatorname{head}_0,\dots,\operatorname{head}_{h-1})W^O$를 사용합니다.
- “attention 하나=관계 하나”, “head 역할의 자동 분화” 같은 과장을 제거했습니다. 여러 표현 부분공간에서 서로 다른 패턴을 탐색할 기회를 제공하며, 해석 가능한 역할은 가능한 관찰 사례일 뿐이라는 경계를 유지합니다.
- 주 흐름은 19블록, 배치 visual 3종(4·2·2상태), code 1종, 접기 0종이며 독립 집계 약 13.3분입니다. 중복 성격의 `multi-head-roles-states`는 index 후보로만 보존하고 본문에는 배치하지 않았습니다.
- 저작→독립 검수 3라운드를 거쳤습니다. 최종 검수는 투영·shape·상태 라벨·정적 출력·수학 검증·보호 앵커를 PASS로 판정했습니다.

## 8.3~8.6 전면 개선 완료 (2026-08-01)

- 8.3은 padding mask와 causal mask를 목적별로 분리하고, 행=query·열=key인 숫자 행렬에서 $j>i$에 $-\infty$를 더해 softmax 뒤 미래 가중치가 0이 되는 과정을 완성했습니다. teacher forcing의 입력/정답 shift와 causal mask를 유지한 병렬 학습, 한 토큰씩 반복하는 자기회귀 추론을 구분했습니다.
- 8.4는 residual의 직접 경로 $I+\partial F/\partial x$와 layer norm의 토큰별 feature 정규화를 별도 인과로 설명했습니다. 안정성 플롯은 residual 단독이 아닌 `residual + layer norm` 결합 fixture로만 해석하며, 완전한 $\gamma,\beta$ 식과 pre-LN/post-LN 순서를 포함했습니다.
- 8.5는 대표 pre-LN decoder 블록의 두 residual 기준을 분리하고, attention의 token mixing과 FFN의 tokenwise feature 변환을 구분했습니다. encoder-only·decoder-only·encoder-decoder의 self/causal/cross-attention 연결을 비교했습니다.
- 8.6은 LLM·ViT·순차 추천·그래프를 입력 단위, 허용 후보, 위치/구조, mask, 출력 목표의 다섯 축으로 종합했습니다. 모든 분야가 문자 그대로 같은 점수식을 쓴다는 과장을 제거하고 `허용 후보 score → normalize → value 가중합`이라는 공통 골격으로 제한했습니다.

### 시각자료와 검수 루프

- 8.3 visual 3개, 8.4 visual 3개, 8.5 visual 3개, 8.6 visual 4개를 본문 flow에 배치했습니다. 모두 DESIGN v3.1 자체완결 HTML이며 2~4개 이산 상태·ARIA·고정 fixture·`viz-math`를 사용합니다.
- 8.4·8.5·8.6의 구형 frames source는 `.v2-frames.py.bak`으로 보존했습니다. 기존 `transformer-block-pipeline-states`는 개념 소속을 8.6에서 8.5로 바로잡았습니다.
- 독립 검수에서 8.5 family 비교 자료의 SVG 인자 오류와 8.6 추천 자료의 시간 정보를 별도 token처럼 보이게 한 화면 충돌을 반려했습니다. 두 결함은 생성기에서 수정하고 재생성·재검수 PASS를 받았습니다.
- 최종 분량은 8.3 약 13분, 8.4 약 14분, 8.5 약 13분, 8.6 약 11분입니다. 섹션 8.1~8.6은 모두 `complete`이며 lesson lifecycle은 사람 검수 전이므로 `draft`를 유지합니다.

## 2026-08-02 §8.1 엄격 실제 렌더 재검수

- `vector-similarity-3d-states`를 q·k 화살표 두 개에서 `q(it)`과 `cat/ate/fish/then/slept`가 함께 놓인 교육용 3차원 의미 공간으로 재구성했습니다. 모든 key의 내적 점수와 순위, 1위 `cat` 관계를 세 상태로 보여 줍니다.
- 학습자 화면의 `WebGL이 꺼진 환경에서도…` 구현 문구를 제거했습니다. 3차원 단위 벡터는 교육용 축소이며 실제 Q/K는 문맥에 맞게 학습된 고차원 표현이라는 경계는 유지합니다.
- 보호: RNN 병목→attention 필요성→token attention→QKV→scaled attention→positional encoding 순서와 나머지 flow·visual·code 계약을 되돌리지 않습니다.

## 2026-08-02 §8.1 stateful SVG와 chapter 8 목차 계약 수리

- `attention-foundations-v3.py`의 상태 전환이 SVG `<g>`에 DOM property `g.hidden`만 대입해 실제 `hidden` attribute를 바꾸지 못하던 문제를 수정했습니다. 활성 상태는 `removeAttribute('hidden')`, 비활성 상태는 `setAttribute('hidden','')`로 명시해 CSS `.state[hidden]`과 같은 계약으로 동작하게 했습니다.
- 이 helper가 생성하는 Q·K·V 3상태, token attention 2상태, attention 계산 4상태 HTML을 source에서 다시 만들고 frontend public mirror를 동기화했습니다. 상태 내용·수치·viewBox는 변경하지 않았습니다.
- chapter 8의 네 curriculum 표현을 `concept.json`의 6개 section 순서·제목과 일치시켰고, 각 summary/description도 masking·autoregression·Transformer block·도메인별 공통 골격을 반영하도록 갱신했습니다.

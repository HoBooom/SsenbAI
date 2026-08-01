# 독립 사전 검수 — math.transformer-math 챕터 8 전면 개선 전 기준선

- **검수일**: 2026-08-01
- **검수자**: content-reviewer 독립 채점 에이전트
- **대상**: `_workspace/content/math/transformer-math/` (`concept.json` 6섹션, frames 시각자료 5종/12프레임, `notes.md`)
- **감사 기준점**: git `7ee39e4`; `concept.json` SHA-256 `22e082b4cb003807455feafc140b9e52716e3a129d72246dc14d586c294aaf5d`
- **적용 기준**: `content-pipeline` + `quality-gates.md` §5, `curriculum-authoring` + `math-track.md`, `docs/content-schema.md`, `tools/viz/DESIGN.md`, 이번 사용자 요구
- **재검수 합격선**: **85/100 이상 + 하드 게이트 0건**. 에이전트 통과는 사람 최종 승인을 대체하지 않음.

## 판정: **반려 — 39/100, 하드 게이트 8건**

현행 콘텐츠는 기존 스키마·정적 코드 출력 게이트는 대체로 건전하지만, 이번 개선 요청의 핵심인 **“8.1에서 RNN 구조와 한계를 본 뒤 attention이 왜 등장했는지 이해”**를 전혀 충족하지 못합니다. 현재 8.1은 embedding·positional encoding이고, attention은 8.3입니다. 접기 설명은 콘텐츠 스키마와 렌더러 모두에 구현 경로가 없으며, QKV·attention 시각자료도 2D 화살표/막대그래프 한 장 수준이라 요청한 3D 벡터장·행렬표·토큰별 가중치 흐름을 제공하지 않습니다.

이 보고서는 2026-07-07의 `_workspace/content/qa/review-ch8-full.md` 판정을 **이번 사용자 요구에 맞춰 대체하는 신규 기준선**입니다. 이전 검수는 당시 요구에는 조건부 통과였지만, 새 전면 재구성 요구의 합격 근거로 재사용할 수 없습니다.

## 1. 자동·구조 게이트 재확인

| 항목 | 결과 | 근거 |
|---|---:|---|
| JSON/flow 기본 구조 | PASS | 6/6 섹션 `body.flow` 존재; 블록 type은 `text|visual|formula|code`만 사용 |
| visual 참조·frames 파일·source·alt·label | PASS | 5개 viz, 12개 frame 참조 실재; alt/다중 상태 label 모두 존재 |
| GIF 금지 | PASS | 0건 |
| 코드 AST·`static_output` 바이트 일치 | PASS | code 블록 5/5 실행 성공 및 stdout 일치 |
| flow-레거시 배타 | PASS | flow와 `summary`/`code_illustration`/직속 `body_md` 혼용 없음 |
| 정식 `auto_check_result` | **증거 없음** | 레슨 디렉터리·검수 파일에서 해당 산출물을 찾을 수 없음. `lesson.json`의 `status: in_review`만으로 세부 단언 결과를 추적할 수 없음 |

따라서 구조 자체가 깨진 것은 아니지만, 파이프라인의 정식 `auto_check_result`가 제공되지 않아 **자동 게이트 통과 증거는 미완전**합니다. 위 PASS는 검수자가 현 파일을 대상으로 재현한 제한적 검사 결과입니다.

## 2. 100점 루브릭과 현행 채점

| 평가축 | 배점 | 점수 | 증거 기반 판정 |
|---|---:|---:|---|
| (a) 중학생 배경 대학생 친화성 | 12 | **8** | ~습니다체·전문용어 첫 풀이·도입 훅은 좋습니다. 그러나 첫 절부터 PE 공식과 긴 코드가 나오고, 정작 attention의 필요 배경은 뒤에 있어 개념 진입 순서가 어렵습니다(`concept.json:5-95`). |
| (b) RNN → 문제 → attention 인과 | 15 | **0** | 레슨 전체에 `RNN`·순환 구조·encoder–decoder 병목·긴 의존성·순차 계산 설명이 0건입니다. 8.1은 embedding/PE, attention은 8.3입니다(`concept.json:5-6`, `203-204`). |
| (c) 벡터 유사도·집중 직관 | 12 | **5** | 내적→softmax→V 가중평균 설명은 있습니다(`221-283`). 그러나 3D 벡터 비교가 없고, 내적을 방향 유사도로만 읽어 벡터 크기도 점수에 영향을 준다는 핵심 주의가 빠졌습니다(`253`). cosine similarity와 scaled dot-product의 차이도 없습니다. |
| (d) QKV·행렬·토큰 가중치 시각성 | 15 | **4** | QKV 2D 화살표 1종과 multi-head heatmap은 있습니다. 그러나 Q/K/V 행렬표, `XW_Q/XW_K/XW_V`의 셀 계산, 한 토큰의 Q가 모든 K와 만나 weight가 되고 V를 섞는 텍스트+가중치 파이프라인이 없습니다(`concept.json:130-169`, `visualizations/index.json:37-66`). |
| (e) positional encoding 공식의 ‘왜’ | 12 | **7** | 순서 부재 문제, 여러 주파수, 고정형·learned·RoPE 비교는 설명합니다(`37-95`). 하지만 왜 **sin과 cos를 쌍으로** 쓰는지, 위치 이동이 같은 주파수 평면의 회전으로 표현되어 상대 위치를 읽기 쉬운 이유, 왜 지수 간격/10000인지가 설명되지 않습니다. 그래프가 여전히 공식의 결과 확인에 치우쳐 있습니다. |
| (f) 수식 각 항의 필요성 | 10 | **6** | attention 3단계와 $\sqrt d$ 분산 설명은 장점입니다(`224-298`). 반면 $K^\top$가 왜 필요한지, row-wise softmax 축, shape 흐름, 마지막 $V$ 곱의 행렬 의미, $d$와 표준 기호 $d_k$의 관계가 한눈에 정리되지 않습니다. PE의 `2i`, `2i+1`, 10000도 “무엇”만 있고 “왜”가 부족합니다. |
| (g) 접기 설명 활용 | 8 | **0** | 접기/펼치기 블록이 0건입니다. 현재 `body.flow` 타입에도 disclosure/accordion이 없고, 프론트 개념 렌더러에도 관련 컴포넌트가 없어 긴 유도·기호 설명을 선택적으로 여는 학습 경험을 만들 수 없습니다. |
| (h) 시각자료 정확성·디자인·접근성 | 10 | **4** | 실제 수치 계산, white/blue 고대비, alt는 강점입니다. 그러나 3D·행렬 격자·토큰 가중치 시각이 없고, 모든 matplotlib 소스가 필수 `vizstyle`을 import하지 않습니다. QKV 3상태는 609×574, 680×574, 651×574로 크기가 달라 버튼 전환 시 흔들릴 수 있고, index의 `16:9` 선언과도 맞지 않습니다. |
| (i) flow·스키마·가독성 리듬 | 6 | **5** | 도입 훅, 독립 소제목, 한 줄 정리, ~습니다체, flow 배타는 대체로 통과합니다. 다만 notes의 초기 블록 수(7/7/10…)가 실제(14/16/18…)와 섞여 있고, 설계-우선 난점 스캔·표현 선택 근거·스토리보드가 없습니다. 섹션당 시각자료가 기계적으로 1개인 패턴도 학습 난점 중심 설계와 거리가 있습니다. |
| **합계** | **100** | **39** | **반려** |

## 3. 하드 게이트 — 재저작 전부 해소 필요

### H1. 8.1의 학습 서사가 사용자 요구와 반대임

- **현행**: 8.1 = embedding + positional encoding(`concept.json:5-95`), 8.2 = QKV, 8.3 = attention(`203-307`).
- **결함**: 학습자가 아직 attention의 필요를 모르는 상태에서 “attention은 순서를 모른다”와 PE 공식을 먼저 받아들여야 합니다. RNN의 구조와 한계가 0건이라 attention의 등장 이유가 없습니다.
- **수정 방향**: 8.1을 **RNN 구조(접기) → 정보 병목/긴 거리/순차 계산 문제 → 모든 입력을 직접 참조하는 attention → 벡터 관련도와 가중합** 순으로 전면 재작성합니다. RNN은 선행 복습이므로 핵심 본문을 막지 않게 접기 기본 닫힘으로 둡니다.

### H2. attention을 “벡터 유사도”로 이해시키는 핵심 시각 경험이 없음

- **현행**: `$Q_i\cdot K_j$`를 “같은 방향일수록 큰 값”으로 설명합니다(`253`).
- **결함**: 내적은 방향뿐 아니라 $\|Q\|\|K\|$에도 비례합니다. 현재 문장만 읽으면 내적=cosine similarity로 오해할 수 있습니다. 요청한 3D 벡터장도 없습니다.
- **수정 방향**: 3D 벡터 상태를 최소 3개로 둡니다: **방향 일치 / 직교 / 반대**, 그리고 같은 각도에서 길이만 바꾼 비교를 추가해 “cosine은 방향만, dot product는 방향×크기”를 명시합니다. attention은 정확히 **scaled dot-product similarity score**임을 착지시킵니다.

### H3. QKV와 attention 계산이 행렬·토큰 수준에서 보이지 않음

- **현행**: QKV는 한 입력 벡터가 세 방향으로 갈라지는 2D 화살표뿐입니다(`130-169`). `Q=XW_Q` 코드는 있으나 행렬표 시각은 없습니다.
- **결함**: 첨부 참고자료의 핵심인 “토큰 행렬 X → 세 가중치 → Q/K/V → $QK^T$ 점수표 → softmax weight → V 가중합”이 하나의 연속된 시각 서사로 연결되지 않습니다.
- **수정 방향**: 최소 4종을 배치합니다. ① 3D 한 토큰 Q/K/V 역할, ② 실제 숫자 격자 `XW_Q/XW_K/XW_V`와 shape, ③ 문장 토큰×토큰 점수/weight 행렬표, ④ 선택한 query 한 행에서 화살표 굵기·% weight로 여러 V가 출력 벡터에 합쳐지는 그림. 시각자료마다 바로 아래 해설을 붙입니다.

### H4. positional encoding의 “왜 sin·cos인가”가 미완결임

- **현행**: 여러 속도의 파형이 위치별 지문을 만든다는 설명과 그래프는 있습니다(`40-71`). `10000`은 “주파수 범위를 정하는 상수”로만 끝납니다(`58-59`).
- **결함**: 학습자는 “그렇다면 임의 숫자나 sin만 써도 되지 않나?”에 답을 얻지 못합니다.
- **수정 방향**: 본문에는 3문장 직관만 남기고 접기에서 다음을 풉니다. ① sin/cos 한 쌍은 단위원 좌표, ② 위치가 $\Delta$만큼 이동하면 같은 평면에서 일정 각도 회전하여 상대 이동을 선형 조합으로 읽을 수 있음, ③ 여러 로그 간격 주파수는 가까운 위치와 먼 위치를 동시에 구분. 10000은 보편적 필연 상수가 아니라 원 논문이 택한 주파수 범위 설계값임을 명시합니다.

### H5. 수식 쉬운 이해를 위한 접기 구조가 존재하지 않음

- **현행**: 긴 설명과 유도가 모두 열린 text 블록입니다. 코드베이스 검색에서도 개념 flow용 disclosure/accordion이 없습니다.
- **결함**: “핵심은 짧게, 더 자세한 수식 이유는 접어서 선택적으로”라는 사용자 요구를 데이터와 UI가 모두 표현하지 못합니다.
- **수정 방향**: 콘텐츠만 임시 HTML `<details>`로 우회하지 않습니다(현 렌더러는 제한 span 외 raw HTML을 정식 지원하지 않음). `body.flow`에 정식 collapsible 블록 계약 또는 text 블록의 구조화 `details` 필드를 additive로 정의하고, 프론트 렌더·인라인 편집·자동 게이트까지 함께 지원해야 합니다. 최소 접기: RNN 복습, 내적↔cosine, $K^T$/shape, $\sqrt{d_k}$ 분산, PE sin/cos 회전 항등식.

### H6. 시각자료 설계·프레임 일관성 게이트 미충족

- **현행**: 5개 matplotlib 소스 모두 팔레트를 각자 재정의하고 `from vizstyle import *`를 쓰지 않습니다. `notes.md`에는 섹션별 난점 스캔·표현 선택 근거·스토리보드가 없습니다. QKV 프레임은 상태별 폭이 서로 다르고 `aspect_ratio: 16:9`와 실제 비율이 다릅니다.
- **수정 방향**: 새 visual마다 notes에 **난점→표현→상태 스토리보드→오개념 제거 목표**를 기록하고 `vizstyle` 공용 모듈로 렌더합니다. 다중 상태는 동일 캔버스·동일 limits·동일 픽셀 크기로 고정합니다. 3D는 회전/공간 관계가 핵심일 때 Manim, 행렬·텐서·가중치표는 matplotlib 숫자 격자를 사용합니다.

### H7. full-chapter 오개념/과장 표현이 남아 있음

- **scaled attention**: 스케일링의 목적을 “여러 토큰에 고르게 참고”로 일반화합니다(`271-275`). 목적은 차원 증가에 따른 score variance와 softmax saturation/gradient 문제의 안정화이지, attention을 항상 고르게 만드는 것이 아닙니다. 관련성이 실제로 한 토큰에 강하면 스케일 후에도 날카로울 수 있음을 명시해야 합니다.
- **multi-head**: “attention 하나는 사실상 관계 하나만 학습” 및 “head마다 역할이 저절로 분화”를 보편 사실처럼 단정합니다(`325-359`). 한 head도 query 행마다 다른 패턴을 만들 수 있고, 모든 head가 사람이 해석 가능한 역할로 분화하는 것도 아닙니다. “여러 표현 부분공간에서 병렬로 관계를 포착할 기회를 늘린다”로 완화합니다.
- **residual/LN**: `without residual`과 `residual + layer norm`을 비교해 두 요인의 효과를 혼합하면서, 캡션은 residual 유무라고 부릅니다(`445-452`). 코드도 residual 단독 효과를 떼어 본다고 말하지만 실제 비교군에는 layer norm까지 함께 들어갑니다(`511-520`). residual·LN 효과를 각각 분리하거나 캡션/주장을 “결합된 안정화 예시”로 제한해야 합니다.

### H8. 검수 추적성 미완전

- 정식 `auto_check_result`가 없고, `notes.md` 앞부분의 블록 수는 현재 flow 수와 불일치합니다.
- citation id가 `Vaswani2017-attention`과 `Vaswani2017-attention-is-all-you-need` 두 형태로 혼재합니다.
- **수정 방향**: 재저작 후 정식 gate 결과를 첨부하고 notes를 새 구조·새 시각자료 기준으로 다시 작성합니다. 인용 키도 하나로 정규화합니다.

## 4. 권장 챕터 8 재구성안

| 절 | 권장 제목 | 핵심 서사/시각자료 |
|---|---|---|
| **8.1** | **왜 attention이 등장했을까 — RNN의 병목에서 벡터 집중까지** | RNN 구조(접기, hidden state 흐름) → encoder 마지막 벡터 병목·긴 거리·순차 계산 → 모든 입력을 직접 보는 attention → 3D Q/K 유사도 → 토큰 weight → V 가중합 |
| **8.2** | **Q·K·V와 행렬 계산 — 질문표·열쇠표·값표 만들기** | `XW_Q/XW_K/XW_V` 숫자 격자, shape 표, $QK^T$의 각 칸, row-softmax, $AV$ |
| **8.3** | **scaled dot-product와 mask — 왜 $\sqrt{d_k}$로 나누고 미래를 가릴까** | 분산 누적 상태, saturation 비교, causal mask 삼각 행렬. “균등화” 오개념 방지 |
| **8.4** | **위치는 어떻게 알려 줄까 — sin·cos가 필요한 이유** | attention의 permutation equivariance → 단위원 sin/cos 쌍 → 빠른/느린 주파수 → 상대 이동 회전(접기) → learned PE/RoPE는 짧게 |
| **8.5** | **multi-head와 transformer 블록** | 여러 표현 부분공간, concat+$W^O$, residual·LN·FFN 블록 구조. head 역할 단정 금지 |
| **8.6** | **LLM·ViT·추천·그래프에서 같은 계산 찾기** | 도메인별 “무엇이 토큰인가” 비교표 + 같은 attention 수식 매핑 |

핵심 순서는 **동기(RNN 문제) → 최소 attention 직관 → 행렬화 → 안정화/마스킹 → 위치 → 확장 구조**입니다. positional encoding을 attention보다 앞에 두지 않습니다. “attention은 순서를 모른다”는 문제를 먼저 실제 weight 행렬로 확인한 다음 위치 인코딩을 제시해야 공식의 필요가 자연스럽습니다.

## 5. 재검수 체크리스트

재검수에서 아래 항목을 모두 만족해야 하며, 하나라도 빠지면 PASS를 선언하지 않습니다.

- [ ] 8.1 첫 서사가 RNN 구조→세 문제→attention 등장으로 이어짐
- [ ] RNN 상세는 접기 기본 닫힘이며, 본문만 읽어도 attention 등장 이유가 완결됨
- [ ] attention을 3D 벡터 유사도와 토큰 가중합 두 단계로 모두 시각화
- [ ] dot product와 cosine similarity 차이·벡터 크기 영향 명시
- [ ] QKV를 3D 역할 그림 + 숫자 행렬표 + 텍스트/weight 흐름으로 제시
- [ ] $QK^T$, $\sqrt{d_k}$, row-softmax, $V$ 곱 각각 “왜 필요한지” 설명
- [ ] PE에서 순서 문제→sin/cos 쌍→다중 주파수→상대 위치 직관이 연결됨
- [ ] 최소 5개 접기(복습·유도·shape/기호 설명)와 접근 가능한 버튼/키보드/aria 구현
- [ ] 새 frames alt가 단순 제목 반복이 아니라 상태의 수학적 차이를 설명
- [ ] 다중 상태 프레임 크기·중심·aspect ratio 일치, `vizstyle` 사용, 프레임 안 한글 없음
- [ ] notes에 섹션별 난점 스캔·표현 선택 근거·스토리보드 기록
- [ ] 6섹션 모두 훅·2~4개 소제목·구간 정리 리듬 및 visual↔해설 교차 충족
- [ ] full-chapter 오개념 3종(scaling=균등화, one-head=한 관계, residual/LN 혼합 인과) 수정
- [ ] 정식 자동 게이트 결과 첨부, code `static_output` 전건 재실행 일치
- [ ] 독립 재채점 **85점 이상**, 하드 게이트 **0건**

## 사람 검수자용 요약

1. 현행은 기본 flow/frames/code 정합은 양호하지만, 새 요구의 핵심인 RNN→문제→attention 인과가 0건이고 8.1이 PE로 시작하여 **39/100 반려**입니다.
2. QKV·attention을 3D 벡터/숫자 행렬/토큰 weight의 연속 시각 서사로 재구성하고, 모든 공식의 “왜”는 접기에서 단계적으로 풀어야 합니다.
3. 재검수 PASS는 **85점 이상 + 하드 게이트 0건**에서만 가능하며, 최종 발행은 별도의 사람 승인이 필요합니다.

---

# 2차 재검수 — 새 8.1 및 6절 재구성

- **재검수일**: 2026-08-01
- **재검수 범위**: 새 8.1 완성본, 6절 목차, 8.1 신규/재설계 시각자료 6종, `details` 정식 계약, notes와 프론트 미러
- **범위 원칙**: 8.1의 사람 검수 준비 여부와 8장 전체의 발행 준비 여부를 분리합니다. 8.3·8.5가 `planned`인 것은 현재 작업 범위상 허용하지만, 전체 장 발행 통과로 간주하지 않습니다.

## 재검수 결론

| 대상 | 판정 | 점수/하드 게이트 |
|---|---|---|
| **8.1 단독** | **사람 검수 준비됨(PASS)** | **96/100 · 하드 게이트 0건** |
| **8장 전체** | **draft 유지 — 발행 준비 안 됨** | 8.3·8.5 미완성 + 기존 8.2·8.4·8.6 결함 잔존 |

새 8.1은 **RNN 구조와 세 한계 → attention 등장 → 3D 벡터 관련도 → 토큰 가중치 → Q·K·V 숫자 행렬 → scaled dot-product 네 단계 → positional encoding의 필요와 sin·cos 이유**로 인과가 완결됩니다. 여섯 개의 기본 닫힘 접기와 여섯 개 시각자료를 사용해, 핵심 서사는 본문에서 유지하면서 수식의 이유와 shape은 선택적으로 더 읽게 구성했습니다. 따라서 이번 사용자 요구에 한정하면 독립 합격선인 85점을 넘고 하드 게이트가 없습니다.

다만 8장 전체는 발행할 수 없습니다. 8.3과 8.5는 학습목표만 공개한 `planned` 섹션이고, 보존된 8.2의 “head가 역할별로 저절로 분화한다” 과장, 8.4의 residual 단독 효과와 residual+layer norm 결합 효과 혼동, 8.6의 옛 절 번호·내용 참조가 남아 있습니다. `lesson.metadata.status="draft"`는 이 상태와 정합합니다.

## 1. 8.1 100점 재채점

| 평가축 | 배점 | 점수 | 재검수 근거 |
|---|---:|---:|---|
| (a) 중학생 배경 대학생 친화성 | 12 | **11** | RNN·hidden state·QKV·context vector를 첫 등장에 풀고, 본문→시각→공식→접기 순으로 읽게 했습니다. 한 절에 다루는 개념이 많아 1점 유보합니다. |
| (b) RNN → 문제 → attention 인과 | 15 | **15** | 순차 상태 전달, 고정 길이 병목, 긴 의존성, 순차 계산을 보여 준 뒤 “원래 위치의 벡터를 직접 다시 보기”로 attention을 도입합니다. LSTM/GRU가 문제를 줄이지만 순차성은 남는다는 보정도 정확합니다. |
| (c) 벡터 유사도·집중 직관 | 12 | **11** | aligned/orthogonal/opposite 3D 상태, 내적 공식, 실제 토큰 weight를 연결했습니다. 내적과 cosine의 길이 차이는 접기에서 정확히 설명하지만, 길이만 바꾼 비교는 시각 상태가 아니라 글로만 제시되어 1점 유보합니다. |
| (d) QKV·행렬·토큰 가중치 시각성 | 15 | **15** | 실제 숫자 `X×W_Q/W_K/W_V` 정사각 격자, shape 표, 토큰별 굵기·가중치, `QKᵀ→scale→softmax→V` 4상태가 하나의 연속 계산으로 이어집니다. |
| (e) positional encoding 공식의 ‘왜’ | 12 | **12** | attention의 순서 부재를 먼저 제기하고, sin/cos 단위원 쌍·다중 주파수·같은 Δ의 같은 회전으로 이유를 설명합니다. 10000을 유일한 필연값이 아닌 원 논문의 설계 스케일로 제한하고 learned PE·RoPE 대안도 밝힙니다. |
| (f) 수식 각 항의 필요성 | 10 | **10** | `Kᵀ`, `√d_k`, 행별 softmax, 마지막 `×V`, PE의 짝수/홀수 차원을 각각 “왜 필요한가”와 shape/코드 표기로 풉니다. scaling을 균등화가 아니라 분산·softmax 포화 안정화로 바로잡았습니다. |
| (g) 접기 설명 활용 | 8 | **8** | 기본 닫힘 `details` 6개가 RNN 복습·RNN 한계·dot/cosine·QKV shape·attention 네 항·PE 이유를 담당합니다. 핵심 정의와 결론은 접기 밖에도 있어 선택적 보충 원칙을 지킵니다. |
| (h) 시각자료 정확성·디자인·접근성 | 10 | **9** | 8.1의 6종/18상태는 실제 NumPy 계산, ASCII-only 프레임, alt/label, 공용 `vizstyle`, 상태별 동일 픽셀 크기와 public 미러를 확인했습니다. PE 3상태의 최초 크기 불일치도 공통 1280×720으로 재렌더해 해소했습니다. 3D 길이 변화 상태가 없는 점만 1점 유보합니다. |
| (i) flow·스키마·가독성 리듬 | 6 | **5** | 도입 훅, 독립 소제목, 구간 정리, visual↔해설, 결정론 코드, 설계-우선 notes가 정합합니다. 34블록의 긴 절이므로 실제 사람 검수에서 모바일 스크롤 피로도만 확인할 필요가 있습니다. |
| **합계** | **100** | **96** | **8.1 사람 검수 준비됨** |

## 2. H1–H8 회귀 상태

| 게이트 | 8.1 상태 | 8장 전체 상태 | 근거/남은 수정 |
|---|---|---|---|
| **H1 학습 서사** | **해소** | **구조 해소** | 8.1을 RNN→문제→attention 순으로 재작성했고 6절 목차도 해당 인과를 유지합니다. |
| **H2 벡터 유사도** | **해소** | **해소** | 3D 세 방향 상태와 `q·k=‖q‖‖k‖cosθ`, dot/cosine 차이 접기를 추가했습니다. |
| **H3 QKV·행렬·토큰 흐름** | **해소** | **해소** | 숫자 격자 3상태, 토큰 weight 2상태, attention 행렬 4상태를 추가했습니다. |
| **H4 PE의 왜** | **해소** | **해소** | 단위원 쌍→다중 주파수→상대 이동 회전의 3상태와 상세 설명을 추가했습니다. |
| **H5 접기 계약** | **해소** | **해소** | `flow.details`가 schema/backend/frontend/shared contract에 정식 추가됐고 round-trip·malformed 테스트 및 프로덕션 빌드를 통과했습니다. |
| **H6 시각 설계·프레임** | **해소** | **부분 잔존** | 8.1 신규/재설계 소스는 `vizstyle`과 notes 설계를 갖추고 상태 크기가 일치합니다. 보존된 8.2 `multi-head-pattern-states.py`, 8.4 `residual-stability-states.py`는 아직 `vizstyle` 미사용입니다. |
| **H7 오개념/과장** | **해소** | **미해소(발행 차단)** | 8.1 scaling 설명은 정확합니다. 그러나 8.2의 “attention 하나=관계 하나”, “head 역할이 저절로 분화” 단정과 8.4의 residual 효과/`residual+layer norm` 효과 혼합은 남아 있습니다. |
| **H8 추적성** | **해소** | **부분 잔존** | notes·draft/planned 표시는 현재 범위를 정확히 반영합니다. MVP는 골든 Auto-Verify 단계가 비활성이라 정식 골든 `auto_check_result`가 합격 필수물이 아니며, 이번 재검수에서 구조·코드·미러를 재현했습니다. 다만 장 전체 인용 키 `Vaswani2017-attention*` 두 형태는 발행 전 정규화해야 합니다. |

**8.1 하드 게이트 합계: 0건.** 전체 장에는 H7이 발행 차단 결함으로 남고, H6·H8은 전체 장 마감 전 정리해야 합니다.

## 3. 구조·시각·코드·미러 검증 증거

| 검증 | 결과 | 재현 증거 |
|---|---:|---|
| 6절 구조/범위 표시 | PASS | section id 6개 고유; flow 블록 수 `34/16/1/17/1/11`; 8.3·8.5 `status:"planned"`; lesson `metadata.status:"draft"` |
| 서버 concept 최소 구조 게이트 | PASS | 실제 `concept.json`을 `validate_concept()`에 입력: violation 0 |
| 백엔드/`details` 계약 | PASS | 최종 백엔드 검증 **61 passed, 110 skipped**(DB 미연결 항목 skip); 이 중 reviewer가 직접 재현한 `details` round-trip·malformed·독립 validation은 **3 passed** |
| 프론트 타입/렌더 통합 | PASS | `tsc` 및 `npm run build` 통과; Next.js production compile·type check·10개 static page 생성 성공 |
| SSR 접기 렌더 | PASS | 실제 8.1 SSR 출력에서 네이티브 `details` 6개·`summary` 6개 확인 |
| KaTeX | PASS | formula 블록 9/9 `throwOnError:true` 렌더 성공 |
| 정적 코드 출력 | PASS | 전체 code 블록 4/4 실제 Python 실행 stdout와 `static_output` 바이트 일치; 이 중 새 8.1은 attention·PE 2/2 |
| 시각 index/파일 계약 | PASS | indexed visuals 8종/22상태, default/source/frame/alt/label 누락 0, GIF 0 |
| 8.1 시각 소스 | PASS | `attention-foundations.py`, 재설계 PE 소스 모두 `vizstyle` 사용; QKV·attention 수치는 소스의 실제 NumPy 계산 |
| 다중상태 크기 | PASS | 8.1 각 그룹 내부 동일 크기. 추가 발견된 PE `1009×631 / 1113×618 / 964×631` 불일치는 저작자 재렌더 후 **3개 모두 1280×720**로 수정 |
| PE 수정 육안 검수 | PASS | sin/cos 원좌표, 세 주파수, 동일 Δ 회전 프레임의 중앙 정렬·글자 가독성·수학 표기 확인 |
| 콘텐츠 JSON 미러 | PASS | workspace↔frontend의 concept/lesson/viz index/curriculum `cmp` 4/4 일치 |
| 프레임 public 미러 | PASS | index가 참조하는 22개 프레임 모두 존재, workspace↔frontend public mismatch 0 |
| diff 위생 | PASS | `git diff --check` 통과 |

초기 보고서의 “정식 `auto_check_result` 증거 없음”은 현재 MVP 계약에 맞춰 정정합니다. `quality-gates.md`는 골든 생성·Auto-Verify를 향후 AI 컴파일러 단계로 명시하며, 현재 math concept-only 콘텐츠는 구조 검증과 결정론 `static_output` 재현이 적용 범위입니다. 위 표는 이 MVP 범위를 실제 산출물에 다시 실행한 결과입니다.

## 4. 전체 장 발행 전 필수 후속

1. **8.3/8.5:본문 완성** — masking·causal autoregression과 attention→FFN→residual/LN→encoder/decoder 전체 흐름을 현재 8.1과 같은 시각·접기 품질로 저작합니다.
2. **8.2:오개념 완화** — “한 head는 관계 하나만 학습”, “head가 사람이 해석 가능한 역할로 저절로 분화”를 보편 사실이 아닌 가능성/관찰로 낮춥니다. 여러 표현 부분공간을 병렬 탐색할 기회를 준다는 정확한 설명으로 교체합니다.
3. **8.4:비교 인과 분리** — residual 단독과 layer norm 결합 효과를 구분하거나, 시각·코드·캡션을 모두 “두 장치 결합 예시”로 제한합니다. 현재 explanation의 “residual 효과만 떼어”는 코드와 모순입니다.
4. **8.6:낡은 절 참조 갱신** — “앞의 다섯 절에서 완성”, 옛 1~5절 설명, “1절의 임베딩” 참조를 새 6절 구조와 planned 상태에 맞게 다시 씁니다.
5. **전체 장 마감 게이트** — 기존 8.2/8.4 시각 소스를 `vizstyle`로 정렬하고, citation id를 하나로 통일한 뒤 전체 장을 다시 독립 검수합니다.

## 사람 검수 큐 첨부 요약

- **새 8.1은 96/100, 하드 게이트 0건으로 사람 검수 준비됨**입니다. RNN의 등장 배경부터 attention·QKV·PE까지 사용자 요청의 인과와 시각 설명을 충족합니다.
- `details` 6개, 8.1 시각 6종/18상태, code 2개는 계약·수학·미러 검증을 통과했습니다. PE 상태 크기 불일치는 재렌더로 1280×720에 통일했습니다.
- **8장 전체는 아직 draft**입니다. 8.3·8.5 미완성 및 8.2/8.4/8.6 잔존 결함 때문에 이번 PASS를 전체 장 발행 승인으로 확대하면 안 됩니다. 최종 발행은 NFR에 따라 사람 검수자가 승인해야 합니다.

---

# 3차 재검수 — design-v2 최종 이관

- **기준 브랜치**: `design-v2`
- **검수 방식**: 저작 에이전트와 분리된 content-reviewer 에이전트가 콘텐츠를 수정하지 않고 계약·수학·시각·미러를 독립 재검증했습니다.
- **대체 관계**: 아래 판정은 2차 보고서의 구형 `details`·`frames` 구현 증거를 대체합니다. 초기 기준선과 2차 이력은 비교 기록으로만 남깁니다.

## 최종 판정

| 대상 | 판정 | 점수/하드 게이트 |
|---|---|---|
| **8.1 단독** | **사람 검수 준비됨(PASS)** | **96/100 · 하드 게이트 0건** |
| **8장 전체** | **draft 유지 — 발행 준비 안 됨** | 8.3·8.5가 `planned`; 8.2·8.4·8.6의 기존 결함은 후속 범위 |

8.1의 학습 서사는 RNN 순차 구조와 병목 → attention 등장 → 3D query-key 벡터 유사도 → 토큰별 가중치 → Q·K·V 숫자 행렬 → scaled dot-product 네 단계 → positional encoding의 sin·cos 필요성으로 완결됩니다. 접기는 design-v2의 기존 `collapse` 계약을 사용하며, 시각자료는 DESIGN v3.1 자체완결 HTML로 이관했습니다.

## design-v2 독립 검증 증거

| 검증 | 결과 | 증거 |
|---|---:|---|
| 브랜치 | PASS | 실제 작업 브랜치 `design-v2` 확인 |
| 접기 계약 | PASS | `collapse` 6개; 모두 `title`·`blocks`·`default_open:false`; 중첩 0, `details` 잔존 0 |
| 시각 index | PASS | 8.1 신규 6종 모두 `type:"interactive"`, `asset`, `sandbox:"allow-scripts"` |
| 표현 경로 | PASS | Route A HTML/SVG 4종, Plotly3D 1종, Route C matplotlib→token SVG HTML 1종 |
| 상태 정합 | PASS | 버튼 수 `[3,3,2,3,4,3]`; 각 상태와 `body_md`의 `**[상태명]**` 문단 수·순서 일치 |
| 수학값 | PASS | `tools/viz/mathcheck.py` 6/6 통과; QKV·attention·PE는 표시값과 독립 정의 교차검증 |
| 자체완결성 | PASS | 활성 외부 요청 속성 0; 고정 fixture, `aria-pressed`, CSP·sandbox 확인 |
| 콘텐츠 계약 | PASS | 백엔드 `validate_concept()` violation 0; 전체 backend 회귀검사 99 passed, 185 skipped |
| 코드 출력 | PASS | 챕터 코드 4/4 실제 stdout와 `static_output` 정확히 일치 |
| 프론트 통합 | PASS | workspace↔frontend concept 바이트 일치, viz index 의미 일치, 6개 HTML이 `assets.ts`에 포함; `tsc`·production build 통과 |
| 실제 렌더 | PASS | 로컬 8.1 HTTP 200, iframe 6개·접기 6개; 시각 상태 버튼 수와 RNN 상태 전환 확인 |
| Plotly 3D 동작 | PASS | 소스가 공용 `plotly3d._ROTATE` 표준 루프를 사용하며 자동 360° 회전·우상단 ⏸/▶·드래그 뒤 2초 재개를 포함. 수정 후 `mathcheck` 1/1 재통과, HTML↔`assets.ts` 바이트 일치. 브라우저에서 제어 1개, ⏸→▶→⏸ 전환과 반대 방향 `aria-pressed=true`·`q·k=-1.00` 재현 |

## 남은 범위

이번 PASS는 사용자가 우선 요청한 8.1에 한정합니다. 8.3 masking·자기회귀와 8.5 트랜스포머 전체 블록은 의도적으로 `planned`이며, 8.2 multi-head 과장 표현, 8.4 residual/LN 인과 혼합, 8.6 옛 절 참조도 장 전체 마감에서 수정해야 합니다. 따라서 `lesson.metadata.status:"draft"`를 유지하며, 최종 발행은 사람 검수 뒤에만 가능합니다.

---

# 4차 재검수 — 8.1 공백 회귀 수정 + 8.2 개선

## 최종 판정

| 대상 | 판정 | 근거 |
|---|---:|---|
| 8.1 3D 벡터 시각자료 | **PASS** | WebGL/Plotly를 제거하고 실제 3차원 좌표를 고정 원근으로 투영한 SVG로 교체했습니다. 브라우저에서 SVG 1개, 축·격자·q/k 화살표·각도 호, 상태별 cosine `1.00/0.00/-1.00`을 확인했습니다. |
| 8.2 multi-head attention | **PASS** | 저작↔독립 검수 3라운드. 투영→head축→attention 경로, 0기반 번호, 상태 라벨 4·2·2, code stdout, 독립 mathcheck, 보호 앵커를 통과했습니다. |
| 8장 전체 | **draft 유지** | 8.3·8.5 planned 및 8.4·8.6 후속 범위는 그대로입니다. |

8.1의 최초 Plotly 구현은 실제 학습 iframe에서 버튼과 readout만 보이고 WebGL 장면이 공백으로 남았습니다. 이 개념에는 자유 회전보다 같은 방향·직각·반대 방향의 유한 비교가 중요하므로, 연속 조작 없는 Route A SVG로 전환했습니다. 따라서 앞 3차 보고서의 “Plotly 3D 동작 PASS” 증거는 이 항목으로 대체합니다.

8.2는 입력 $X$에 head별 학습 투영을 적용해 Q·K·V를 만든 뒤 `(heads,seq,d_head)`로 배치하고, head별 attention 출력들을 Concat+$W^O$로 합치는 경로를 본문·시각·NumPy 코드에서 동일하게 표현합니다. 손계산 fixture의 $Q=K=V$ 단순화와 실제 모델의 서로 다른 $W^Q/W^K/W^V$를 명확히 구분했습니다. 대표 공식과 모든 배치 자료는 `head_0,…,head_{h-1}` 표기를 사용합니다.

8.2 주 흐름은 약 13.3분이며, 시각자료는 파이프라인 4상태·패턴 비교 2상태·수학↔코드 2상태의 세 종류입니다. 해석 가능한 head 역할은 보장된 사실이 아니라 가능한 관찰 사례로만 제한했습니다.

---

# 5차 재검수 — 8장 전체 개선 완료

## 최종 판정

| 절 | 판정 | 분량 | 배치 visual | code |
|---|---:|---:|---:|---:|
| 8.1 attention 등장·QKV·PE | PASS | 기존 통과본 보호 | 6 | 2 |
| 8.2 multi-head attention | PASS | 약 13분 | 3 | 1 |
| 8.3 masking·자기회귀 | PASS | 약 13분 | 3 | 1 |
| 8.4 residual·layer norm | PASS | 약 14분 | 3 | 1 |
| 8.5 Transformer block | PASS | 약 13분 | 3 | 1 |
| 8.6 LLM·ViT·추천·그래프 | PASS | 약 11분 | 4 | 0 |

8.3~8.6은 각각 저작 에이전트 제출 → 독립 검수자 판정 → 리더 병합 순서로 진행했습니다. 8.5와 8.6은 화면↔본문 충돌을 한 차례씩 FAIL한 뒤 최소 범위 수정과 재검수 PASS를 거쳤습니다. 8.1·8.2 통과본은 보호했습니다.

## 독립 검수 핵심 증거

- 8.3: padding/causal 목적·축 분리, 미래 6칸 weight=0, 모든 행 합=1, teacher forcing shift와 causal 유지, 자기회귀 순차 추론 정합.
- 8.4: residual 직접항을 완전 보장으로 과장하지 않음, LN token-feature 축·$\gamma,\beta$ 완전식, 결합 안정성 fixture 비분리성, pre/post-LN 식 정합.
- 8.5: pre-LN decoder의 두 residual 기준·shape, attention token mixing과 FFN tokenwise 변환, encoder/decoder/cross-attention 연결 정합. family SVG 라벨 인자 오류 수정 후 의미 라벨 10/10 복원.
- 8.6: 공통 골격과 네 도메인 차이, graph adjacency/additive score, 설명 fixture 한계 정합. 추천 시간 정보가 별도 token처럼 보이던 화면을 `item embedding + time/order` 결합 표현으로 수정.

## 장 전체 게이트

| 검증 | 결과 |
|---|---:|
| `validate_concept()` | violation 0 |
| DESIGN v3.1 HTML `mathcheck` | 23/23 PASS |
| NumPy 정적 코드 | 6/6 stdout exact |
| visual index | id 중복 0, 배치 visual 모두 index·section bound 일치 |
| `git diff --check` | PASS |

콘텐츠 본문과 시각자료는 사람 검수 준비 상태입니다. 플랫폼 라이프사이클 규칙에 따라 발행 승인은 사람이 수행하므로 lesson metadata는 `draft`로 유지합니다.

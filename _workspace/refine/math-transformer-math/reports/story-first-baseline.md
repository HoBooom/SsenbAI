# 수학 8장 `math.transformer-math` story-first 기준선 검증

## 판정: FAIL

- **진단 점수: 74/100** — 수식·shape·수치 정확성은 높지만, 중학생 수준의 첫 학습자가 “attention이 왜 필요한가”를 먼저 이해한 뒤 토큰→벡터→행렬로 내려가는 서사는 성립하지 않습니다.
- 절별 점수: §1 **58**, §2 **72**, §3 **73**, §4 **79**, §5 **90**, §6 **77**.
- 게이트는 아래 학습 차단 결함 5건 때문에 FAIL입니다. 과거의 정확성·반응형 PASS는 새 story-first 목표의 PASS 근거로 재사용하지 않았습니다.

### 참고 자료에서 가져온 비교 축

- 의뢰에서 지정한 혁펜하임 [attention/self-attention 영상](https://www.youtube.com/watch?v=8E6-emm_QVg)의 비교 축은 “먼 정보가 하나의 고정 표현에서 희미해지는 문제 → 시점마다 관련 입력을 다르게 참고하는 이유”입니다.
- 3Blue1Brown DL6의 [공식 텍스트 강의](https://www.3blue1brown.com/lessons/attention/)는 행렬곱 전에 같은 단어가 문맥에 따라 달라지는 문제를 놓고, 한 문장의 token별 Q·K 관계를 점 크기가 다른 격자로 관찰하게 합니다. 지정된 [한국어 영상](https://www.youtube.com/watch?v=_Z3rXeJahMs)과 같은 교육 축입니다.
- 3Blue1Brown DL5의 [공식 텍스트 강의](https://www.3blue1brown.com/lessons/gpt/)는 token→embedding→행렬을 지난 표현→unembedding→softmax를 하나의 데이터 흐름으로 추적합니다. 지정된 [한국어 영상](https://www.youtube.com/watch?v=g38aoGttLhI)과 같은 비교 축입니다.
- 이 자료들의 문면·자산을 복제했는지는 판정 대상이 아닙니다. **문제 장면이 수학보다 먼저 보이는가, 같은 token이 표현 변환을 지나가는가, 관계의 크기를 눈으로 가를 수 있는가**만 비교했습니다.

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- 이번 검증은 새 story-first 목표에 대한 canonical 기준선입니다. canonical 6개 section과 staging 6개 JSON은 **6/6 exact match**라 개선 diff는 없습니다.
- 현재 노출 visual은 **22개**, 상태 정의는 **64개**, 절별 배치는 `4/3/4/3/3/5`입니다. 22개 HTML의 상태·문면을 전수 읽고 22개 default state를 실제 Chrome 770px에서 다시 렌더했습니다.
- `mathcheck.py`는 **22/22 PASS**입니다. 이것은 수학 표기·자산 계약 증거이며, 이야기 순서와 초심자 이해의 증거는 아닙니다.

## 접힘 통독 검사

- collapse는 6절 모두 0개라 접기를 열지 않는 경로가 전체 경로입니다.
- 이 경로는 `embedding/position → QKV → attention → multi-head → residual/LN → block`의 기술 순서를 빠짐없이 지나갑니다.
- 그러나 §1에서 먼저 만나는 문제는 “글자를 숫자로 바꾸기”와 “순서를 넣기”입니다. **멀리 떨어진 token의 정보가 왜 다른 token 표현으로 들어와야 하는가**는 설명되지 않은 채 embedding lookup, 의미 좌표, PE 덧셈, sin/cos 공식을 모두 통과합니다. 첫 구체 관계 예문은 §2의 “그것→우산”이고, 관계 크기를 가진 token 표는 §3 이후입니다. 따라서 접힘 통독만으로 새 학습 목표에 도달하지 못합니다.

## 하류 인용 보존 확인

- 삭제 diff가 없으므로 기존 `X→Q/K/V→score→weights·V→heads→residual/LN→block` 문장 앵커는 모두 살아 있습니다.
- 문장 앵커는 살아 있지만 **구체 대상의 동일성**은 보존되지 않습니다. `나는 사과를 먹었습니다` → `the cat the` → `민지/우산/그것` → 익명 token 1·2 → `it/slept` 대 `cat/ate/it` → 6-token `cat ate fish then it slept`로 바뀝니다. 뒤 절이 앞 절의 용어는 인용하지만, 앞 절 token이 다음 행렬의 어느 행인지 인용하지 못합니다.

## 노출 시각자료 22개 전수 — story-first 역할 검사

| 절 / visual | 실제 역할 | story-first 판단 |
|---|---|---|
| §1 `embedding-lookup-states` | `the cat the`→id→row→3×4 | 첫 화면이 자연 문장이 아닌 반복 구절이고 token 관계가 없어, attention 필요보다 주소 규칙이 먼저 남습니다. |
| §1 `position-added-input-states` | 같은 `the`에 서로 다른 PE | 위치 필요성은 보이지만 누가 누구를 참고해야 하는지는 보이지 않습니다. |
| §1 `embedding-position-vector-states` | `cat/dog/the/banana` 의미공간, PE 덧셈 | 유사도 축은 생겼지만 문장 밖 낱말 군집이며, 빨간 “설명용 2D/실제 4D 이상” 경고가 첫 관찰보다 더 강합니다. |
| §1 `positional-encoding-frequency-states` | 빠른/느린 sin 파형 | PE 공식은 잘 보이지만 attention의 동기보다 네 번째 machinery visual로 먼저 옵니다. |
| §2 `qkv-projection-states` | 익명 `x=[1,2]`의 세 방향 | Q/K/V 방향은 보이나 직전 “그것→우산”과 끊겨 역할의 문장 의미가 숫자에 붙지 않습니다. |
| §2 `qkv-matmul-grid` | X·W의 한 칸 검산 | 행×열 계산은 가장 명확하지만 행 이름이 token 1·2라 문장 token 전환을 추적할 수 없습니다. |
| §2 `fused-qkv-states` | 세 갈래와 fused projection | 병렬 fan-out은 정확합니다. 여전히 concrete token 없이 구현 형태를 설명합니다. |
| §3 `attention-three-steps-states` | 2×3 score→softmax→V | 첫 attention 수치표가 self-attention이 아닌 별도 cross-attention이고, 0과 0.707은 같은 흰 셀 안 숫자로만 보여 관계 크기를 눈으로 가르지 못합니다. |
| §3 `attention-token-vector-matrix-states` | `it` Query→세 Key→방향→score row | 첫 상태가 `Query it → Key cat → Key ate → Key it` 직렬 사슬로 보여, 한 Query가 각 Key를 독립 비교한다는 관계와 충돌합니다. 중앙·하단의 “증거 아님” 문구가 관찰을 두 번 끊습니다. |
| §3 `attention-scaling-states` | scaling 전후 막대 | 크기 변화는 즉시 보이고 scaling 오개념을 잘 막습니다. 별도 6-key fixture라 문장 story는 다시 끊깁니다. |
| §3 `causal-mask-states` | 4×4 score→−∞→0 | 순서는 정확하나 축이 t1~t4라 앞 token 의미와 연결되지 않습니다. |
| §4 `multi-head-roles-states` | 6×6 token heatmap 세 head | 이 장에서 처음으로 token×token 관계 크기가 색으로 즉시 보입니다. 다만 이미 11개 visual과 핵심 수식을 지난 뒤이며 제목·부제·stage·본문이 가상 예·실측 아님·보장 아님을 반복합니다. |
| §4 `head-split-concat-states` | projected QKV→reshape→attention→concat | tensor 구조는 정확하지만 token 문면이 없어 관계 이야기에서 shape 이야기로 다시 분리됩니다. |
| §4 `head-loop-vs-parallel-states` | 수학 나열 대 GPU 병렬 | 구현 표기 비교에는 유효하나 초심자의 attention 인과에는 새 관찰을 주지 않습니다. |
| §5 `residual-stability-states` | 같은 F에서 +h만 통제 | 통제와 보장 범위가 명확하며 독립 주제의 근거로 기능합니다. |
| §5 `residual-path-states` | 벡터 더하기와 I+J_F | 작은 숫자→구조→미분 연결이 좋고 방어 문구도 실제 과잉 일반화를 막는 역할을 합니다. |
| §5 `layer-norm-steps-states` | `[2,4,6]`의 세 단계 | 한 token 내부 축과 affine 전후를 정확히 구분합니다. |
| §6 `transformer-block-pipeline-states` | 전체 block 포함 관계 | 장의 기술 조립은 정확하지만 처음의 concrete sentence 결과가 이 block을 통과하는 모습은 아닙니다. |
| §6 `llm-causal-attention-states` | 6-token strip·mask·`it→cat` | 요구된 장거리 token 관계가 비로소 완전한 문장 규모로 보이지만 19번째 visual입니다. `0.82`의 비실측·비증명 경계가 본문과 visual에서 중복됩니다. |
| §6 `vit-patch-states` | patch→token→position→attention | 응용 변환은 자립합니다. 설명용 weight와 비증명 문장이 또 반복됩니다. |
| §6 `recsys-sequence-states` | item→vector token→weights | 입력 변환은 자립하나 숫자를 본 직후 “취향/이유 검증값 아님”이 다시 서사를 닫습니다. |
| §6 `graph-neighbor-attention-states` | edge 범위→weight→V 집계 | 관계 범위와 가중합이 가장 직접적으로 관찰되며 별도 응용으로 자립합니다. |

- 첫 **7개 visual**은 embedding·position·QKV machinery이고 token-to-token attention 관계가 없습니다.
- 첫 full token×token **크기 heatmap**은 12번째 `multi-head-roles-states`입니다. 장거리 `it→cat`을 한 문장 안에서 온전히 보는 visual은 19번째입니다.

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓** — 재발: §3은 한 Query가 세 Key를 비교한다고 말하지만 `attention-token-vector-matrix-states` 첫 화면은 Key끼리 이어진 직렬 화살표입니다.
2. **목록·판본 어긋남** — token story가 한국어 문장·영어 반복 구절·익명 token·cross-attention·6-token 문장으로 갈려 같은 계산 대상의 판본이 없습니다.
3. **인용 문자열이 화면에 없음** — 상태 라벨·shape·숫자 인용 자체의 누락은 찾지 못했습니다.
4. **결론 변수 미노출** — §3 첫 score table은 관계 크기를 색·면적 등으로 노출하지 않아 숫자를 읽기 전에는 강약 결론을 가를 수 없습니다.
5. **공백·잘림·overflow** — 이번 story gate를 새로 차단할 default-state 잘림은 찾지 못했습니다.
6. **색 충돌** — 같은 개념을 반대로 읽게 하는 색 충돌은 찾지 못했습니다.
7. **무출처 빈도·최상급** — 이번 변경 없는 canonical에서 새 차단 결함으로 올릴 항목은 없습니다.
8. **순서 없는 것에 순서 주장** — §3 token 관계 화면이 독립 비교를 직렬 순서처럼 나타냅니다.
9. **자산 간 상호작용** — 22개 자산의 쌍 231개에서 가장 큰 충돌은 “관계의 이유를 먼저 보여 준다”는 역할이 어느 §1 자산에도 없고, 실제 관계 heatmap이 §4·§6에 늦게 몰린 배치입니다.
10. **‘반영했다’와 실제** — 과거 64상태·정확성 PASS는 재현 가능한 구조 주장으로는 맞지만, 새 story-first 목표를 검사한 보고가 아니므로 그 PASS를 승계하지 않았습니다.

## 아쉬운 점

### [심각도: 치명] §1이 attention의 문제보다 해법의 부품을 먼저 가르칩니다

- **위치**: §1 flow 0~28, 특히 visual 4개 전체
- **무엇이 아쉬운가**: 첫 절은 token id, embedding row, 의미 좌표, positional encoding, sin/cos 주파수를 모두 설명하지만, 구체 문장에서 한 token이 멀리 있는 다른 token의 정보를 받아야 하는 장면은 없습니다. §1의 문장 대비는 어순 문제를 보여 줄 뿐, attention이 필요한 token-to-token 정보 전달 문제를 보여 주지 않습니다.
- **왜 문제인가**: 초심자는 attention이 해결하는 결핍을 모른 채 주소·좌표·사인파를 외워야 합니다. 이후 Q/K/V가 등장해도 “이 부품이 앞 장면의 무엇을 해결하는가”라는 기억 고리가 없어서 수학이 목적 없는 절차로 저장됩니다.

### [심각도: 치명] concrete sentence가 token→vector→matrix 변환을 통과하지 못합니다

- **위치**: §1 flow 2~12 → §2 flow 2~14 → §3 flow 4~9 → §4 flow 3
- **무엇이 아쉬운가**: 토큰화 산문의 `나는 사과를 먹었습니다`, 첫 visual의 `the cat the`, QKV 도입의 `그것→우산`, 손계산의 익명 token 1·2, attention의 서로 다른 Query/Key 집합이 차례로 교체됩니다. 한 token 이름과 행 번호가 embedding row, Q/K/V row, score row를 가로질러 유지되는 구간이 없습니다.
- **왜 문제인가**: 학습자는 벡터와 행렬이 문장을 계산하는 표현이라는 사실을 검산할 수 없습니다. 각 표를 따로 풀 수 있어도 “이 행은 아까 그 token이고, 이 칸이 그래서 커졌다”는 인과가 형성되지 않아 token·vector·matrix를 세 과목처럼 기억하게 됩니다.

### [심각도: 중대] 첫 attention 표가 self-attention의 필요와 관계 크기를 보여 주지 못합니다

- **위치**: §3 flow 3~9, `attention-three-steps-states`
- **무엇이 아쉬운가**: 첫 수치 visual은 Query 2개와 Key 3개가 다른 직사각 cross-attention fixture입니다. 같은 문장의 모든 token이 서로를 보는 self-attention 장면이 아니며, score 0과 0.707도 동일한 흰 셀 안 작은 숫자로만 표시됩니다. full token×token 색 강도는 §4에서야 등장합니다.
- **왜 문제인가**: 초심자는 “self”가 무엇인지 보기 전에 $n_q,n_k,d_k$와 cross-attention 예외를 동시에 받아들입니다. 숫자를 읽지 않고는 어떤 token 관계가 강한지 판단할 수 없어, attention을 ‘관련 token이 눈에 띄는 과정’이 아니라 행렬 shape 계산으로 처음 학습합니다.

### [심각도: 중대] token 관계 visual이 독립 비교를 직렬 사슬로 보이게 합니다

- **위치**: §3 `attention-token-vector-matrix-states`의 `[① 텍스트 토큰 관계]`
- **무엇이 아쉬운가**: 실제 렌더는 `Query it → Key cat → Key ate → Key it`로 이어집니다. 산문은 같은 it Query가 cat·ate·it 각각과 비교된다고 설명합니다.
- **왜 문제인가**: learner는 `it`이 각 Key에 점수를 매기는 것이 아니라, 비교 결과가 cat에서 ate를 거쳐 it으로 전달되는 순차 과정으로 읽을 수 있습니다. 이 오독은 바로 다음 $QK^T$의 “한 행 = 한 Query 대 모든 Key” 의미를 무너뜨립니다.

### [심각도: 중대] 정확성 경계가 반복되어 예시의 신뢰를 스스로 약화합니다

- **위치**: §1 `embedding-position-vector-states`, §3 두 attention visual과 scaling visual, §4 도입·`multi-head-roles-states`·reshape code, §5 residual visual, §6 LLM·ViT·추천 visual
- **무엇이 아쉬운가**: canonical에는 `fixture` 14회, `설명용` 6회, `증명` 4회, `보장` 7회가 등장합니다. 특히 의미공간 visual은 빨간 경고를 plot 안에 두고, token 관계 visual은 중앙과 footer에서 “증거 아님”을 반복하며, multi-head visual은 제목·부제·stage·본문에서 같은 경계를 겹쳐 말합니다. §6의 `it→cat 0.82`도 본문과 visual이 비실측·비증명을 연속 반복합니다.
- **왜 문제인가**: 범위 한정은 오개념을 막지만, 개념이 자리 잡기 전 같은 예시를 여러 번 철회하면 학습자는 무엇을 믿고 관찰해야 하는지 잃습니다. “이 수치는 어떤 계산을 보여 준다”보다 “이 예시는 실제가 아니다”가 더 강하게 남아, 사례가 수학을 납득시키는 근거가 아니라 임의로 꾸민 장식처럼 느껴집니다.

## 남은 관찰 (PASS 사유 아님)

- §1의 tokenization 정의는 “최소 글자 조각”이라고 단정합니다. 실제 tokenizer의 단위는 글자보다 넓거나 특수 byte 조각일 수도 있지만, 이 기준선에서는 story gate를 추가로 막는 독립 결함으로 올리지 않았습니다.
- §4 후반의 GPU 병렬·head pruning, §5의 Jacobian·pre/post-LN은 정확하지만 중학생 수준의 첫 통독에는 높은 밀도입니다. 앞의 attention 인과가 닫히지 않아 부담이 커지는 것이며, 이 항목 자체를 별도 FAIL 사유로 삼지는 않았습니다.
- 22개 default state의 반응형 외형과 `mathcheck`는 안정적입니다. 이는 이 보고서의 FAIL 원인과 독립입니다.

## 자가신고 0건에 대한 판단

- 이번 새 기준선에 대응하는 신규 저자 자기 보고는 없습니다.
- notes와 최종 QA의 `22 visual / 64 states / mathcheck PASS / 정확성·반응형 PASS` 주장은 현재 구조와 일치합니다. 다만 그 보고는 “왜 attention이 필요한가를 먼저 납득하는가”와 방어 문구의 서사 효과를 검사하지 않았으므로 새 판정을 대신하지 않습니다.

## 잘 된 점 (되돌리지 말 것)

- §1의 id=주소, row lookup, embedding+PE 성분 덧셈, 의미공간과 실제 수치 fixture의 구분, sin/cos 기호 풀이를 보호합니다.
- §2의 행벡터 $XW$ convention, Q/K/V 역할 구분, `Q_{11}` 행×열 검산, fused fan-out의 병렬 구조를 보호합니다.
- §3의 `score→row-softmax→weights·V`, scaling의 비균등 보장 범위, mask→softmax 순서, 수치 exactness를 보호합니다.
- §4의 projected QKV→head reshape→head attention→concat/$W^O$와 실제 구현의 병렬 축 구분을 보호합니다.
- §5의 통제된 residual fixture, $I+J_F$의 보장 범위, LayerNorm 축·affine 전후, pre/post-LN 구분을 보호합니다. 이 절의 경계 문구는 반복 방어가 아니라 실제 수학적 오개념을 막는 역할을 합니다.
- §6의 embedding 반복 범위, MHA가 scaled attention을 포함하는 관계, MHA·FFN 두 sublayer와 두 residual/norm 경계, 도메인별 token·가시 범위 차이를 보호합니다.
- 22개 자산의 상태 버튼, 한국어 라벨, 수치·shape 계약, 모바일에서 확립한 non-overflow 보호선은 되돌리지 말아야 합니다.

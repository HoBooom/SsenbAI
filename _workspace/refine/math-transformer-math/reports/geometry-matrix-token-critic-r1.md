# 수학 8장 `math.transformer-math` geometry·matrix·token 개선 독립 검증 r1

## 판정: FAIL

- **진단 점수: 91/100** — 기준선 FAIL 4건의 구조적 원인은 대부분 해소됐지만, 새 attention 벡터 브리지의 관찰 결론이 자체 수치와 맞지 않고 좁은 화면에서 핵심 축·숫자를 읽을 수 없는 결함이 확인됐습니다.
- 과거 PASS를 이번 판정에 재사용하지 않았습니다. canonical→staging 블록 diff, current index/source/HTML, 22개·64상태의 실제 렌더를 다시 확인했습니다.
- FAIL 근거는 아래 `아쉬운 점` 3건입니다. 해결 방법은 제시하지 않습니다.

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- canonical 6절과 staging을 블록 단위로 대조했습니다. flow 수는 `28/31/32/32/33/35`에서 `29/31/33/32/33/35`로 바뀌었습니다.
- §1에는 `embedding-position-vector-states`, §3에는 `attention-token-vector-matrix-states`가 각각 1개 추가됐습니다. §2·§3·§4·§6의 기존 visual `body_md`와 해당 HTML/source가 fixture·shape·다음 전달·포함 관계를 더 명시하는 방향으로 바뀌었습니다.
- §5 staging은 canonical과 exact match입니다. residual 동일 `F_l(h)` 통제, `I+J_F`의 비보장, LayerNorm affine 전후, pre/post-LN 문면은 변경되지 않았습니다.
- 기준선 FAIL 4건의 해소 상태는 다음과 같습니다.

| 기준선 FAIL | 직접 확인한 현재 상태 | 판정 |
|---|---|---|
| 절간 fixture·shape 전달 단절 | 서로 다른 fixture를 억지로 동일시하지 않고 `입력/출력/다음 전달/fixture`를 화면과 staging에 명시했습니다. `3×4 → 별도 2×2 → 별도 2×3 → head 3×4` 전환 이유도 드러납니다. | 구조적 해소 |
| §1·§3 벡터공간 관찰 근거 부재 | 설명용 의미공간, 실제 PE 첫 두 성분 덧셈, 동일 `it`의 token→Q/K→score row를 추가했습니다. | 자산 존재는 해소, §3 관찰 결론은 아래 결함 재발 |
| fused QKV 직렬 오독 | 실제 770px 화면이 `X`에서 Q/K/V로 동시에 갈라지는 fan-out이며 fused 상태는 한 matmul 뒤 마지막 축 chunk입니다. | 해소 |
| 숫자 overflow·상태 높이 점프 | 바깥 overflow와 상태별 높이 점프는 해소됐지만, `head-split-concat` 소수 셀의 세로 overflow와 Path C의 실제 축 글자 축소가 남았습니다. | 부분 해소, 아래 결함 재발 |

## 접힘 통독 검사

- 6절 모두 collapse 0개여서 접힌 내용을 열지 않는 경로가 전체 주 흐름입니다.
- 텍스트 경로는 `token id → embedding row → +position → X → Q/K/V → QK^T → mask → row-softmax → weights·V → heads → concat/W_O → residual/LN → block`에 도달합니다.
- fixture가 바뀌는 이유와 shape, 다음 전달도 주 흐름에 남아 있습니다. 신규 브리지 2개는 기존 설명의 단순 반복이 아니라 기준선에서 빠졌던 벡터 관찰 근거를 맡으므로, 추가 자체가 초심자 흐름을 막는 중복이라고 보지는 않았습니다.
- 다만 실제 298/360px 경로에서는 축·벡터 라벨과 head 숫자판을 판독할 수 없어, 화면까지 포함한 접힘 통독은 학습 목표에 도달하지 못합니다.

## 하류 인용 보존 확인

- canonical에서 사라진 핵심 정의·수치·보장 경계는 없습니다. 변경은 visual 추가와 visual 설명 교체가 중심입니다.
- §1의 `X:(3,4)`는 §2 QKV로, §2 Q/K는 score·V는 weighted sum으로, §3 context는 head별 attention으로, §4 `Concat:(3,4)→W_O`는 §5 residual로, §5의 MHA/FFN 경계는 §6 block으로 의미상 회수됩니다.
- token id=주소, `PE(0)/PE(2)`, 행벡터 `XW`, `0.707/0.401/6.017`, projected QKV→reshape, residual/LN 보호 앵커가 staging 주 흐름에 남아 있습니다.
- 뒤 절이 삭제된 문장을 허위 인용하는 경우는 찾지 못했습니다.

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓** — 재발. §3 자산은 `K_cat`과 `K_ate`의 방향이 다르지만 두 scaled score가 모두 `0.707`인데, 화면은 "같은 방향일수록 큼"을 관찰 결론으로 둡니다.
2. **목록·판본 어긋남** — Q/K/V·attention 3단계·MHA 4단계의 수·순서는 본문/source/HTML에서 일치했습니다.
3. **인용 문자열이 화면에 없음** — 22개 HTML의 64개 상태가 실제 버튼으로 존재했습니다. literal `visual.body_md` 전수 스크립트 대조는 중단 지시로 미완료입니다.
4. **결론 변수 미노출** — fixture·shape·mask·affine·반복 범위는 소스상 노출됐습니다. 다만 모바일에서는 물리적 글자 크기 때문에 관찰 변수가 사실상 읽히지 않는 상태이며 유형 5에 반영했습니다.
5. **공백·잘림·내부 overflow** — 재발. 바깥 overflow·상태 높이 점프는 0이지만, Path C 실제 글자 축소와 `head-split-concat` 소수 셀의 세로 overflow가 확인됐습니다.
6. **같은 문자열의 색 충돌** — 결론 극성을 뒤집는 색 충돌은 찾지 못했습니다.
7. **무출처 빈도·최상급** — 이번 diff가 새로 만든 학습 훼손 단정은 찾지 못했습니다.
8. **순서 없는 것에 순서 주장** — fused는 fan-out, mask→softmax와 projection→reshape→attention→concat은 실제 의존 순서로 표시됩니다.
9. **자산 간 상호작용** — 22개, **231쌍**을 fixture·token 문면·shape·색·선공개 관점으로 대조했습니다. 서로 다른 fixture는 화면에서 이름을 달리했고, `it→cat 0.83/0.82`도 각각 설명용임을 한정합니다. 차단 결함은 단일 §3 브리지 내부의 방향↔점수 불일치입니다.
10. **“반영했다”와 실제** — 저자의 `min 10px`, `내부 cell overflow 0` 주장은 실제 렌더와 불일치했습니다. 저자 보고에 reading-time 표도 없습니다.

## 실제 렌더·자동 검사 증거

- 로컬 Chrome에서 interactive **22개 / 64상태**를 298·360·770px에서 전부 클릭했습니다.
- 전 상태에서 문서 바깥 가로 overflow 0, 파일별 상태 높이 변화 0px, 상태를 선택한 뒤 298→360→770 resize 시 화면 signature와 `aria-pressed` 불일치 0건이었습니다.
- body 실제 높이 범위는 298px **458.9–713.7px**, 360px **474.9–706.7px**, 770px **393.1–669.1px**였습니다. 720px 상한 초과와 큰 고정 빈 캔버스는 찾지 못했습니다.
- localhost 관련 console warning/error는 0건이었습니다.
- `backend/.venv/bin/python tools/viz/mathcheck.py .../*.html`: **22/22 PASS**. 시스템 Python은 `sympy` 부재로 0/22였고, 의존성이 있는 프로젝트 환경에서 재실행한 최종값입니다.
- staging JSON 6개와 index JSON parse는 확인했습니다. current index는 **23개 = interactive 22 + hidden frames 1**입니다.
- staging을 canonical 메타에 메모리 병합한 `validate_concept`, source 2회 재생성 SHA, code 5개 실행=`static_output`, state label↔`visual.body_md` literal 전수 비교는 중단 지시 전에 독립 재실행하지 못했습니다. 이 항목들은 PASS 근거로 사용하지 않습니다.

## 노출 시각자료 22개 전수 — 목적·판단

| 절 / visual (상태) | 목적 | 직접 확인한 판단 |
|---|---|---|
| §1 `embedding-lookup-states` (3) | id→embedding row→행렬 | 주소·같은 id·`X:(3,4)` 판독 가능, 높이 점프 0 |
| §1 `position-added-input-states` (2) | embedding+PE→X | `1.409/-0.616` 셀 overflow 해소, 실제 4D 수치 일치 |
| §1 `embedding-position-vector-states` (3) | 의미공간·PE 벡터 덧셈 | 설명용 2D와 실제 첫 두 성분을 정직하게 분리했으나 298/360px 축·토큰 라벨이 물리적으로 작음 |
| §1 `positional-encoding-frequency-states` (3) | 차원별 변화 속도 | 상태 라벨·파장 6.3/199 일치, 좁은 화면 실제 축 글자 작음 |
| §2 `qkv-projection-states` (3) | 같은 `xW`의 Q/K/V 방향 | 본문 `Q=[3,2],K=[2,1],V=[2,2]`와 정확히 일치하고 공간 변형으로 과장하지 않음. 좁은 화면 축·값 작음 |
| §2 `qkv-matmul-grid` (3) | 행×열 내적 검산 | `Q11=1×1+2×1=3`, Q/K/V 전체 격자와 코드 일치 |
| §2 `fused-qkv-states` (2) | 세 투영↔한 fused 곱 | X fan-out과 fused→chunk 포함 관계가 직렬 오독 없이 보임 |
| §3 `attention-three-steps-states` (3) | score→row-softmax→weights·V | token 축과 `(2,3)→(2,3)→(2,2)`, `0.707/0.401/6.017` 일치 |
| §3 `attention-token-vector-matrix-states` (3) | token→Q/K 방향→score row | 같은 `it` fixture는 이어지지만 방향 결론과 `cat/ate` 동일 점수가 충돌하고 모바일 라벨도 작음 |
| §3 `attention-scaling-states` (2) | scaling·포화 완화 | 90.1%→29.1%, 순위 유지·균등 비보장 일치. 좁은 화면 축 글자 작음 |
| §3 `causal-mask-states` (3) | mask→`-∞`→softmax 0 | mask가 softmax 전에 들어가고 미래 weight 0, 행 합 1 판독 가능 |
| §4 `multi-head-roles-states` (3) | head별 가능한 패턴 | 실제 측정·고정 역할·인과 증거가 아님을 명시 |
| §4 `head-split-concat-states` (4) | projected QKV→reshape→attention→concat/W_O | 포함 순서는 정확하나 298/360px 소수 cell이 여러 줄로 갈라지고 세로 잘림 |
| §4 `head-loop-vs-parallel-states` (2) | 수식 나열↔batched tensor | 직렬 실행과 표기상 나열을 구분 |
| §5 `residual-stability-states` (2) | 동일 F에서 +h만 통제 | layer norm 혼입 없이 residual 항만 비교, 실제 모델 보장으로 과장하지 않음 |
| §5 `residual-path-states` (3) | 순전파 더하기·`I+J_F` | `[2,1]+[0.3,-0.2]`, identity 존재·비보장 경계 유지 |
| §5 `layer-norm-steps-states` (3) | 토큰 내부 축·affine 전후 | `[2,4,6]→[-2,0,2]→[-1.225,0,1.225]`, `γx̂+β` 경계 유지 |
| §6 `transformer-block-pipeline-states` (4) | 실제 block 포함·반복 범위 | embedding은 ×N 밖, MHA 안 QKV/heads/concat, MHA·FFN 두 residual/norm 경계 판독 가능 |
| §6 `llm-causal-attention-states` (3) | causal token 관계 | 0.82는 고정 설명 fixture이며 의미 이해 증거가 아님을 명시 |
| §6 `vit-patch-states` (4) | patch→sequence→position→attention | shape·2D 출처·설명용 weight 한계가 보임 |
| §6 `recsys-sequence-states` (3) | item history→Value 혼합 | weight 합 1, 실제 취향·추천 이유 증거가 아님을 명시 |
| §6 `graph-neighbor-attention-states` (3) | edge mask→이웃 Value 집계 | A/C/D만 가시, B 제외, weight 합 1 판독 가능 |

## 아쉬운 점

### [심각도: 중대] Q·K 방향 설명이 같은 화면의 score와 맞지 않습니다

- **위치**: §3 `attention-token-vector-matrix-states`의 **[② Q·K 방향과 내적]**, **[③ QKᵀ의 it 행]**
- **무엇이 아쉬운가**: 화면은 `Q_it=[1,0]`, `K_cat=[1,0]`, `K_ate=[1,1]`, `K_it=[0,1]`을 놓고 "같은 방향일수록 큼"을 결론으로 제시합니다. 그러나 `cat`은 Q와 같은 방향이고 `ate`는 45도인데 두 내적은 모두 1, scaled score도 모두 `0.707`입니다. 길이가 다른 Key의 크기 효과가 함께 바뀌어 방향 차이가 점수 차이를 만들지 않습니다.
- **왜 문제인가**: 이 자산은 기준선에서 빠졌던 "방향이 내적 점수의 원인"을 눈으로 잇는 핵심 브리지입니다. 학습자는 더 잘 정렬된 `cat`과 비스듬한 `ate`가 왜 같은 점수인지 설명받지 못해, 방향과 내적의 관계를 잘못 일반화하거나 화면을 신뢰하지 못하게 됩니다.

### [심각도: 중대] 좁은 화면에서 벡터·축의 실제 글자 크기가 판독 하한 아래입니다

- **위치**: `embedding-position-vector-states`, `qkv-projection-states`, `attention-token-vector-matrix-states`를 포함한 Path C 6개 HTML의 298/360px 실제 렌더
- **무엇이 아쉬운가**: SVG 내부 `font-size` 선언은 10px이지만 viewBox가 축소된 뒤 실제 `getBoundingClientRect()` 글자 높이는 298px에서 **5.5–7px**, 360px에서 **7.5–8.5px**였습니다(770px는 17–20px). 새 §1 의미공간의 token/축, §2 `x/Q/K/V` 값, §3 `Q_it/K_cat/K_ate/K_it`와 score 설명이 이 크기로 표시됩니다. 저자 보고의 "최소 글자 10px"은 실제 화면 크기와 일치하지 않습니다.
- **왜 문제인가**: 새 자산이 맡은 학습 목표는 축·화살표·벡터 이름을 서로 대조하는 것입니다. 좁은 화면에서는 바로 그 근거가 읽히지 않아 §1·§3의 기준선 결함이 실제 학습 경로에서 다시 살아납니다.

### [심각도: 중대] head attention·concat 숫자가 여러 줄로 갈라지고 셀에서 잘립니다

- **위치**: `head-split-concat-states`의 **[③ head별 scaled attention]**, **[④ concat → W_O]** 298/360px 렌더
- **무엇이 아쉬운가**: 298px의 head weight 9셀은 `scrollHeight 28 > clientHeight 25`, concat의 소수 9셀은 `38 > 25`였습니다. `0.401`, `0.797`, `1.401` 같은 값이 두세 줄로 갈라지고 하단이 잘립니다. 360px concat에서도 소수 9셀이 `28 > 23`이었습니다. 가로 overflow가 0인 이유는 숫자가 셀 안에서 강제 줄바꿈되기 때문입니다.
- **왜 문제인가**: 이 화면은 head별 `(3,2)` 출력이 concat `(3,4)`로 복원된다는 값을 추적하게 하는 근거입니다. 소수 하나의 자릿수가 여러 행에 흩어지면 숫자 tile을 행렬의 한 성분으로 읽을 수 없어 projection→attention→concat의 연속 계산을 검산하지 못합니다.

## 분량·남은 관찰 (PASS 사유 아님)

- 저자 보고에는 reading-time 표가 없습니다. 리더가 별도로 산출해 전달한 staging 추정치는 §1 **17.81**, §2 **14.83**, §3 **16.66**, §4 **15.24**, §5 **15.83**, §6 **15.53분**, 평균 약 **15.98분**입니다.
- §1·§3의 증가는 빠졌던 벡터 관찰 근거를 추가한 결과이며, 신규 브리지 자체를 중복 설명 때문에 학습을 막는 결함으로 올리지는 않았습니다. 다만 6절 중 5절과 전체 평균이 15분 상단을 넘는 상태는 분량 목표 수용 여부에 대한 리더 판단 대상입니다.
- source 2회 생성 byte-identical, 통합 validator, code 실행 exact, body label literal 전수 비교는 독립 확인이 미완료입니다.

## 자가신고 8건에 대한 판단

1. **기준선 fixture 단절 해소** — 사실. 전환 이유·shape·다음 전달이 화면과 staging에 존재합니다.
2. **§1·§3 관찰 근거 보강** — 자산 존재와 fixture 한정은 사실이나, §3 방향 결론의 내부 수치 충돌과 좁은 화면 판독 실패를 누락했습니다.
3. **fused fan-out·MHA 포함 관계 해소** — 사실. 실제 화면에서 직렬 오독을 찾지 못했습니다.
4. **모바일 overflow 0·최소 글자 10px** — 사실과 다릅니다. 바깥 overflow는 0이나 내부 세로 overflow와 5.5–8.5px 실제 SVG 글자가 있습니다.
5. **22개·64상태·index 23개** — 직접 확인과 일치합니다.
6. **mathcheck 22/22** — 프로젝트 Python 환경에서 재현됐습니다.
7. **source 두 번 생성 byte-identical** — 독립 재실행 미완료라 판단을 유보합니다.
8. **분량 보고** — 보고서에 해당 표가 없어 자기 보고가 완결되지 않았습니다.

## 잘 된 점 (되돌리지 말 것)

- 서로 다른 fixture를 억지로 하나로 합치지 않고, 바뀌는 이유·입력 shape·출력 shape·다음 전달을 화면에 올린 구조는 되돌리지 말아야 합니다.
- `embedding-position-vector-states`가 설명용 의미공간과 실제 PE 첫 두 성분을 분리하고, 실제 모델 측정·의미 이해·인과 증거로 과장하지 않은 문면은 보호해야 합니다.
- §2 QKV vector plot의 `xW` 수치와 본문 손계산 일치, 행벡터 오른쪽 곱 규약, 공간 전체 변형을 대신하지 않는다는 한정, `qkv-matmul-grid`의 행×열 검산은 보호해야 합니다.
- fused QKV의 X fan-out, projected QKV→head reshape→head별 attention→concat/`W_O`, 수식 나열과 batched tensor 구현의 구분은 되돌리지 말아야 합니다.
- §6에서 embedding을 반복 block 밖에 두고, MHA 안에 QKV·scaled attention·concat/`W_O`를 포함하며, MHA/FFN 두 residual·norm 경계와 block ×N 범위를 구분한 전체 구조는 보호해야 합니다.
- §5의 동일 `F_l(h)` 통제, `I+J_F` 비보장, LayerNorm affine 전후, pre/post-LN 경계와 staging/canonical exact match는 되돌리지 말아야 합니다.
- 외부 가로 overflow 0, 파일별 상태 높이 점프 0, resize 후 선택 상태·`aria-pressed` 일치, console error 0은 보호해야 합니다.

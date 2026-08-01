# 수학 8장 `transformer-math` 코드·시각자료 후속 독립 검증 — Round 1

## 판정: PASS

- **최종 진단 점수: 96/100**
- **절별 게이트: PASS 6개 / FAIL 0개**
- 기준선에서 학습을 막았던 §2의 피연산자 부재, §3의 축 부재, §4의 토큰 좌표 부재, §6의 실제 관계 부재가 개선본에서는 해소됐습니다.
- 5개 code의 핵심 수학 조작에는 짧은 주석이 들어갔고, 실제 실행 결과는 `static_output`과 **5/5 정확히 일치**했습니다.
- 8장의 판단 대상은 행렬곱, Query×Key 축, 패치 격자, item 축, node-edge 이웃이므로 3D를 쓰지 않은 선택이 적절합니다. 3D 관련 구현 흔적도 없습니다.
- 노출 visual 20개·58상태, index/ref/bound, 스키마, mathcheck, 생성 결정론을 독립 재현했습니다.
- localhost 360px·태블릿·데스크톱 실제 렌더는 canonical/frontend sync 전이므로 이번 staging 판정과 분리한 미검증 통합 항목입니다.

## 절별 점수와 게이트

| 절 | 점수 | 게이트 | 독립 판단 |
|---|---:|:---:|---|
| §1 embedding·위치 | **93** | PASS | lookup 표에서 row 0~4, d0~d3, 선택 row 2·4가 직접 보이며 code의 분모·sin/cos 교대 주석도 수식 읽기를 돕습니다. |
| §2 Q·K·V | **98** | PASS | 같은 $X$와 실제 $W_Q,W_K,W_V$, 결과 $Q,K,V$가 한 상태 안에서 이어지고, $Q_{11}=1\times1+2\times1=3$을 행×열로 검산할 수 있습니다. |
| §3 scaled attention | **98** | PASS | q1/q2 행과 k1~k3 열, t1~t4 Query×Key 축이 실제 표에 있으며 0.707→0.401→6.017과 mask→softmax 순서가 보존됐습니다. |
| §4 multi-head | **97** | PASS | 6개 토큰 `cat·ate·fish·then·it·slept`의 6×6 표에서 `it→cat=0.83`, `ate→fish=0.85`, `slept→it=0.76`을 직접 찾을 수 있습니다. |
| §5 residual·LN | **96** | PASS | Round 2 PASS 본문·세 visual·동일 $F(h)$ 통제 비교는 그대로이며, code에는 feature 축 통계와 epsilon 역할만 보강됐습니다. |
| §6 LLM·ViT·추천·그래프 | **96** | PASS | LLM 6×6 causal 범위, ViT 4×4 patch 관계, item 이름×weight, E의 이웃 A/C/D와 비이웃 B가 각각 실제 화면 데이터에 존재합니다. |

## 기준선 대비 diff 요약

- §1은 code 주석과 embedding lookup의 행·열 좌표 및 선택 행 강조만 달라졌습니다.
- §2는 code 주석, `qkv-projection-states`의 실제 가중치, `qkv-matmul-grid`의 1→3상태 X/W/result 추적, 해당 visual 해설이 달라졌습니다.
- §3은 code 주석과 두 attention 표의 Query·Key 축 라벨 및 미래 칸 강조가 달라졌습니다.
- §4는 code 주석과 `multi-head-roles-states`의 무라벨 3×3을 라벨 있는 6×6 관계표로 바꿨습니다.
- §5는 code 주석 외 flow 차이가 없습니다. canonical과 staging의 다른 30개 flow 블록은 객체 단위로 동일합니다.
- §6은 LLM·ViT·추천 관계표가 구체화됐고 graph node-edge visual 1개가 추가됐습니다. 이를 설명하는 graph 본문만 함께 조정됐습니다.
- section id·title, 보호 fixture, 5개 `static_output`·language, §1→§6 서사 순서는 보존됐습니다.

## 접힘 통독 검사

- 6개 절 모두 collapse 0개라 접힘 내용을 열지 않는 경로가 곧 전체 학습 경로입니다.
- embedding+위치 → Q/K/V → scaled attention → multi-head → residual/LN → Transformer block과 네 응용으로 이어지는 흐름은 독립적으로 완결됩니다.
- 이번 개선으로 본문이 “화면에서 보라”고 지시하는 행·열·대상·weight가 실제 visual에 존재합니다. 기준선처럼 학습자가 산문의 값을 머릿속에서 다시 좌표로 배치할 필요가 없습니다.

## 하류 인용·보호 앵커

- §1의 token id=주소, embedding+position, $d=4$ PE fixture가 유지됩니다.
- §2의 행벡터 convention $Q=XW_Q$, $K=XW_K$, $V=XW_V$, Q/K=점수·V=내용, fused equivalence가 유지됩니다.
- §3의 직사각 2×3 shape, 행별 softmax, `0.707/0.401/6.017`, causal mask를 softmax 전에 적용하는 순서가 유지됩니다.
- §4의 projected QKV→reshape→head별 attention→concat→$W^O$가 유지됩니다. 6-token 표는 특정 실제 head의 고정 역할을 증명하지 않는 fixture라는 한계도 남아 있습니다.
- §5의 $y=x+F(x)$, $I+J_F$의 도움과 비보장 범위, `[2,4,6]→[-2,0,2]→[-1.225,0,1.225]`, affine, pre/post-LN이 유지됩니다.
- §6의 embedding은 block 밖 1회, MHA가 scaled attention을 포함, MHA·FFN 두 sublayer와 두 residual/norm 경계, 토큰 수 $n$에 대한 $n^2$ 비용이 유지됩니다.

## 코드 영역 검증

| 절 | 핵심 주석 | 실제 실행 = `static_output` | 출력 표현 판단 |
|---|---:|:---:|---|
| §1 PE | 2 | PASS | 위치 벡터 숫자 출력과 인접 주파수 곡선의 역할 분담이 적절합니다. |
| §2 QKV | 2 | PASS | Q/K/V 숫자 출력과 X/W/result 행렬판이 같은 fixture로 연결됩니다. |
| §3 attention | 3 | PASS | 점수·weight·output 숫자 출력과 축 있는 세 단계 행렬판이 연결됩니다. |
| §4 reshape | 3 | PASS | shape와 복원 여부는 평문 출력이 가장 직접적이며 별도 그래프가 필요하지 않습니다. |
| §5 LayerNorm | 2 | PASS | 평균·분산·정규화 숫자 출력과 단계 visual이 같은 fixture를 사용합니다. |

- 주석 12개는 변수명을 되풀이하거나 모든 줄을 번역하지 않습니다. §1의 주파수 분모와 sin/cos 쌍, §2의 동일 입력·행벡터 오른쪽 곱, §3의 scaling·안정화·Value 가중합, §4의 projection 뒤 reshape, §5의 feature 축·epsilon처럼 수학과 NumPy 사이의 실제 판단 지점만 짚습니다.
- 5개 code는 난수·파일 I/O·네트워크가 없고 실행 exit code는 모두 0입니다.
- `static_output` 비교는 마지막 terminal newline만 정규화했으며 나머지는 문자 단위로 5/5 동일했습니다.
- concept flow code에 임의 `outputs[]`가 추가되지 않았습니다.

## 시각자료 목적·수치·상태 검증

### §2 QKV

- `qkv-projection-states`의 세 상태 모두 입력 $x=[1,2]$, 해당 2×2 가중치, 결과 벡터를 같은 패널 흐름에서 제시합니다.
- 독립 계산 결과는 $xW_Q=[3,2]$, $xW_K=[2,1]$, $xW_V=[2,2]$로 화면과 일치합니다.
- `qkv-matmul-grid`는 세 상태 모두 같은 $X=[[1,2],[0,1]]$을 고정하고 $W_Q/W_K/W_V$와 2×2 결과를 함께 표시합니다. Q 첫 칸의 선택 행·선택 열·결과 칸도 같은 상태에서 강조됩니다.
- 따라서 “같은 입력에서 결과가 달라진 원인은 서로 다른 학습 가중치”라는 판단을 화면만으로 검산할 수 있습니다.

### §3 scaled attention

- `attention-three-steps-states`는 모든 상태에서 행을 q1/q2, 열을 k1~k3로 유지하고 마지막 output만 Value feature v1/v2로 정확히 바꿉니다.
- score 0.707, row softmax 0.401, output 6.017은 code·본문·HTML에서 일치합니다.
- `causal-mask-states`는 마스크 전, $-\infty$, softmax 후 0의 세 상태 모두 t1~t4 행·열을 표시합니다. t2 query와 미래 t4 key의 위치, 대각선 위 미래 영역을 직접 식별할 수 있습니다.

### §4 multi-head

- 세 상태가 동일한 `cat·ate·fish·then·it·slept` 행·열을 사용합니다.
- head B의 `(it,cat)=0.83`, head C의 `(ate,fish)=0.85`, `(slept,it)=0.76`은 각각 실제 6×6 교차점과 강조 좌표가 일치합니다.
- 해당 행의 weight 합은 모두 1이며, 본문과 visual 모두 이를 가능한 설명용 패턴으로 한정합니다.
- projection 뒤 reshape, head별 attention, concat과 $W^O$는 다른 두 visual에서 순서와 shape를 보존합니다.

### §6 네 응용

- LLM은 여섯 토큰을 동일 행·열로 둔 6×6 causal 표를 사용하며 모든 미래 칸은 0입니다. it 행·cat 열 0.82와 미래 slept 열 0도 실제로 보입니다.
- ViT는 patch 0~15의 4×4 위치를 먼저 보여 주고, attention 상태에서는 query patch 15가 보는 patch 0·1·4·5를 같은 4×4 공간의 해당 네 칸으로 강조합니다.
- 추천은 `drama·sf-1·comedy·sf-2·sf-3` 열과 `0.04·0.18·0.06·0.30·0.42`를 한 행에서 대응시키며 합은 1입니다.
- 그래프는 E와 A/B/C/D의 node-edge 구조를 실제로 그립니다. E-A/E-C/E-D는 이웃, B는 비이웃이며 0.25/0.50/0.25의 edge weight와 Value 가중합도 같은 연결 위에서 유지됩니다.

### 표현 차원 판단

- 8장의 핵심 판단은 공간의 깊이나 곡면이 아니라 **어느 행이 어느 열을 보고, 어떤 대상을 얼마만큼 섞는가**입니다.
- embedding/QKV는 숫자 격자, attention은 2D Query×Key 행렬, ViT는 2D patch 격자, 추천은 item 축, graph는 node-edge 도식이 필요한 변수를 가장 직접적으로 노출합니다.
- Plotly, WebGL, canvas, `rotate3d`, perspective, `requestAnimationFrame` 흔적은 없습니다. 이 장에 3D를 넣지 않은 것은 정보 축을 보호한 선택입니다.

## 자동·구조 검증

- staging 6절을 canonical 메타에 메모리 병합한 `validate_concept`: **위반 0**
- `mathcheck.py`: **20/20 PASS**
- index: **21개 = interactive 20 + hidden frames 1**
- staging visible ref: **20개·unique 20개**, missing 0, orphan interactive 0, hidden ref 0
- `bound_section` mismatch 0, missing asset 0
- 상태 버튼: **20개 visual·58상태**, 버튼 id와 상태 id 불일치 0, default state 누락 0
- CSP: interactive 20개 모두 `allow-scripts`, 외부 network 차단, `max_height_px:720`
- `Math.random`, `Date.now`, `requestAnimationFrame`, slider/input 0
- 전용 source 3개와 공통 generator를 다시 실행한 뒤 **20 HTML+index SHA-256 차이 0**

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓** — 해소. §2의 X·W·결과, §3의 축, §4·§6의 대상 관계가 화면 데이터에 있습니다.
2. **목록 판본 어긋남** — 해소. §4와 §6 LLM은 동일한 여섯 토큰 판본을 씁니다.
3. **인용 문자열이 화면에 없음** — 해소. q/k, t1~t4, 여섯 token, patch id, item 이름, graph node가 존재합니다.
4. **결론을 가르는 변수가 화면에 없음** — 해소. projection 가중치, 미래 mask, 대상별 weight, edge 가시 범위가 보입니다.
5. **고정 높이·좁은 폭 잘림** — source/CSS 구조상 새 고정 폭 회귀는 찾지 못했습니다. 실제 viewport 판정은 sync 뒤 통합 검증으로 분리합니다.
6. **같은 문자열·개념의 색 충돌** — 새 충돌 없음. primary는 현재 선택·강조 대상, faint는 비대상 구조로 일관됩니다.
7. **무출처 빈도·최상급 단정** — 새 단정 없음. head와 도메인 weight는 설명용 fixture이며 실제 모델 이해의 증거가 아니라는 한계가 유지됩니다.
8. **순서 없는 것에 순서 주장** — 재발 없음. projection→reshape, mask→softmax, neighbor 범위→weight→Value 합은 실제 계산 의존 순서입니다.
9. **자산 간 상호작용** — §2 code↔두 행렬판, §4 head 표↔§6 LLM 표, §6 네 도메인의 공통 attention과 서로 다른 가시 범위가 같은 fixture·축으로 이어집니다.
10. **“반영했다”와 실제** — 주석 12개, code/static 5/5, 20/58, mathcheck 20/20, schema 0, 결정론, 3D 없음 주장을 독립 재현했습니다. localhost actual viewport 미수행 신고도 사실과 일치합니다.

## 아쉬운 점

- 없음. 이번 범위에서 학습을 실제로 방해하는 결함은 발견하지 못했습니다.

## 남은 관찰 (PASS 사유 아님)

- localhost에 staging을 반영한 뒤 360px·태블릿·데스크톱에서 20개 visual·58상태의 실제 클릭, 잘림, 레이아웃 점프, console error를 확인해야 합니다. 이는 현재 source 품질 PASS와 별개인 통합 잔여입니다.
- §1 약 16.1분, §5 약 15.2분은 목표 10~15분의 상단을 조금 넘지만 보호 개념을 반복하거나 흐름을 끊는 수준은 아닙니다.
- ViT attention의 화면 숫자는 소수 둘째 자리 표시를 합하면 1.01입니다. 이 상태의 학습 목표는 patch 15가 참고하는 공간 위치이며 합=1을 화면 주장의 근거로 사용하지 않아 차단 결함으로 보지 않았습니다.
- §3 softmax 일반식의 분모 상한 `n`과 앞 문단의 `n_q,n_k` 표기 차이는 기존 비차단 관찰로 남습니다.

## 저자 자가신고 대조

1. **주석 2/2/3/3/2** — 일치. inline 주석을 포함해 총 12개입니다.
2. **code/static 5/5·language 보호** — 일치.
3. **§2 X/W/result 추적** — 세 상태의 실제 matrix와 독립 곱셈에서 일치.
4. **§3 q/k·t축** — HTML config와 모든 상태에서 일치.
5. **§4 6-token 관계** — 세 지정 교차점과 weight 합에서 일치.
6. **§5 PASS 보호** — code 주석 외 flow가 canonical과 동일하고 세 visual·source의 동일 F 통제 비교가 유지됩니다.
7. **§6 실제 관계와 graph 추가** — LLM·ViT·추천·graph 네 자산에서 일치.
8. **20 visible·58상태·index 21** — 일치.
9. **mathcheck·결정론·schema** — 20/20, byte diff 0, violation 0으로 재현.
10. **3D 없음·viewport 미검증** — 둘 다 일치.

## 잘 된 점 (되돌리지 말 것)

- §2에서 같은 X를 고정하고 실제 W와 결과를 동시에 보여 주며 한 칸의 행×열 내적까지 검산하게 한 점.
- §3에서 query 행·key 열·Value feature 열을 명시하고 causal mask의 적용 전후를 같은 t1~t4 좌표로 유지한 점.
- §4에서 추상적인 3×3 숫자를 여섯 토큰의 실제 Query×Key 관계로 바꾸되 특정 head 역할의 보장으로 과장하지 않은 점.
- §5 Round 2의 동일 $F(h)=0.1Wh$ 통제 비교, identity 항의 한계, affine 전후와 pre/post-LN 보호.
- §6에서 네 도메인의 차이를 LLM 시간 mask, ViT patch 공간, 추천 item 기록, graph edge 가시 범위로 실제 구조화한 점.
- code 주석을 줄 번역이 아니라 수학↔NumPy 판단 지점에만 둔 점.
- 이 장에서 불필요한 3D를 배제하고 숫자 격자·행렬·patch·node-edge 표현을 선택한 점.
- hidden legacy 자산과 index 계약을 보존하면서 신규 graph visual만 명시적으로 등록한 점.

# 수학 8장 transformer-math 코드·시각자료 후속 개선 저자 보고 — Round 1

## 결과

- §1→§6을 순서대로 다시 읽고, 5개 code 블록에 핵심 수학 조작을 짚는 짧은 # 주석을 보강했습니다. 주석 표식은 **2/2/3/3/2 = 총 12개**이며, §4의 기존 2개는 보존하고 projection 이후 reshape라는 경계 주석 1개만 더했습니다.
- code의 static_output·language는 직전 canonical과 **5/5 동일**합니다. 실제 실행 출력도 terminal의 마지막 개행만 정규화하면 static_output과 **5/5 문자 일치**합니다.
- concept code에 임의 outputs[]를 추가하지 않았습니다. shape는 평문 출력으로, 행렬·히트맵·관계 그래프는 같은 fixture를 쓰는 인접 visual로 연결했습니다.
- 기존 visual 9개의 학습 장면을 개선하고 §6 graph node-edge visual 1개를 신규 배치했습니다. 공유 renderer 확장 때문에 직접 생성형 HTML 17개는 모두 재생성됐지만, 나머지 8개의 fixture·상태·학습 의미는 변경하지 않았습니다.
- 8장에는 3D를 추가하지 않았습니다. embedding/QKV는 숫자 격자, attention은 라벨 있는 Query×Key 행렬, ViT는 patch 격자, 추천은 item 축, graph는 node-edge 구조를 사용했습니다.
- canonical concept.json, frontend, notes.md, notebook, 다른 장은 수정하지 않았습니다.

## 섹션별 변경

| 절 | code 주석 | 본문·시각자료 변경 | 관찰 뒤 학습자가 내릴 판단 |
|---|---:|---|---|
| §1 embedding·위치 | 2 | PE의 차원 쌍별 분모와 sin/cos 교대에 주석을 넣었습니다. embedding-lookup-states 표에 row 0…4, d0…d3, 선택된 row 2·4 강조를 추가했습니다. | token id는 숫자 크기가 아니라 행 주소이며, 같은 id는 같은 행을 꺼냅니다. |
| §2 Q·K·V | 2 | 같은 X를 서로 다른 W에 투영한다는 주석과 행벡터 X @ W 주석을 넣었습니다. qkv-projection-states에 실제 W를 추가했고, qkv-matmul-grid를 Q/K/V 3상태의 X → W → 결과 숫자 격자로 교체했습니다. | $Q_{11}=3$은 X 첫 행과 $W_Q$ 첫 열의 내적이며, 같은 X에서 결과가 달라진 원인은 서로 다른 가중치입니다. |
| §3 scaled attention | 3 | scaling, max subtraction, Value 가중합에 주석을 넣었습니다. attention-three-steps-states에 q/k/v 축을, causal-mask-states에 t1~t4 Query×Key 축과 미래 칸 강조를 추가했습니다. | 2×3 점수표는 query 2개·key 3개의 직사각 attention이고, causal mask는 softmax 전에 미래 칸을 제외합니다. |
| §4 multi-head | 3 | 기존 shape 주석 2개를 보호하고, reshape 입력은 실제 모델의 projected Q·K·V라는 주석을 추가했습니다. multi-head-roles-states를 여섯 토큰 cat·ate·fish·then·it·slept의 6×6 Query×Key 표로 바꿨습니다. | it→cat=0.83, ate→fish=0.85, slept→it=0.76의 행·열 위치를 직접 찾을 수 있지만, 이는 설명용 fixture이지 head 역할의 보장이 아닙니다. |
| §5 residual·LN | 2 | 토큰 내부 feature 축의 평균·분산과 epsilon 역할에만 주석을 추가했습니다. 본문과 세 visual은 변경하지 않았습니다. | affine 전 $\hat{x}$와 affine 후 LN을 구분하며, residual의 identity 항은 gradient 보장으로 확대되지 않습니다. |
| §6 LLM·ViT·추천·그래프 | code 없음 | LLM 6×6 causal 표, ViT 4×4 patch weight 격자, 추천 item 이름×weight 표를 만들었습니다. graph-neighbor-attention-states를 신규 추가하고 그래프 본문의 반복 산문을 줄였습니다. | LLM은 시간, ViT는 patch 공간, 추천은 item 기록, graph는 edge가 source→target 가시 범위를 정하며 모두 Value 가중합으로 닫힙니다. |

## 보호 계약 확인

- §1 보호 fixture: d=4, PE(0)=[0,1,0,1], PE(2)=[0.909,-0.416,0.02,1] 유지.
- §2 보호 fixture: X, $W_Q$, $W_K$, $W_V$, $Q=XW_Q$, $K=XW_K$, $V=XW_V$ 행벡터 규약 유지. qkv-matmul-grid만 교육적 결함 근거에 따라 1상태→3상태로 늘렸습니다.
- §3 보호 fixture: 2×3, 0.707/0.401/6.017, 행별 softmax, mask→softmax 순서 유지.
- §4 보호 순서: projected QKV→head reshape→head별 attention→concat→$W^O$ 유지. 특정 head가 실제 학습에서 문법 역할을 보장한다는 주장은 추가하지 않았습니다.
- §5 Round 2 PASS의 동일 $F_\ell(h)=0.1W_\ell h$ residual 비교, $I+J_F$ 한계, LN 축·affine, pre/post-LN 경계를 변경하지 않았습니다.
- §6 보호 구조: embedding은 block 밖 1회, 각 block은 MHA와 FFN 두 sublayer 및 각각의 residual+norm 경계를 갖는 설명을 유지했습니다.

## visual 설계 — 목적·표현·관찰·판단

| visual | 경로·상태 | 화면에서 관찰하는 것 | 관찰 뒤 판단 |
|---|---|---|---|
| embedding-lookup-states | A 숫자 격자 · 3 | row 번호와 선택된 row 2·4 | id는 주소입니다. |
| qkv-projection-states | A 숫자 격자 · 3 | 같은 x, 다른 W, 다른 결과 | 역할 차이의 원인은 학습 가중치입니다. |
| qkv-matmul-grid | A 숫자 격자 · **3(기존 1)** | X 행·W 열·결과 한 칸 | 행×열 내적을 직접 검산합니다. |
| attention-three-steps-states | A 숫자 격자 · 3 | q1/q2 행, k1~k3 열, Value 출력 축 | softmax 축과 shape를 구분합니다. |
| causal-mask-states | A token×token · 3 | t2 행과 미래 t4 열, 대각선 위 칸 | 미래는 softmax 전에 차단됩니다. |
| multi-head-roles-states | A token×token · 3 | 여섯 토큰의 지정 교차점 | 서로 다른 패턴은 가능하지만 고정 역할의 증거는 아닙니다. |
| llm-causal-attention-states | A token×token · 3 | 6×6 미래 0과 it 행·cat 열 0.82 | causal 범위 안의 source→target weight입니다. |
| vit-patch-states | A patch 격자 · 4 | query patch 15가 보는 patch 0·1·4·5 | 한 attention 행이 공간적으로 떨어진 patch도 연결할 수 있습니다. |
| recsys-sequence-states | A item 축 격자 · 3 | item 이름과 0.04…0.42의 열 대응 | next query가 어느 과거 item Value를 섞는지 읽습니다. |
| graph-neighbor-attention-states | A node-edge SVG · 3 | E의 이웃 A/C/D, 비이웃 B, edge weight | 그래프의 mask는 시간축이 아니라 edge 구조에서 옵니다. |

§1의 “학습되는 의미 공간”을 위한 별도 visual은 추가하지 않았습니다. 앞 장 벡터 공간을 다시 그리면 고차원 embedding의 실제 좌표를 2D/3D가 그대로 재현한다는 오해를 만들고 §1의 이미 높은 고정비도 늘어납니다. 현재 난점인 주소→행 선택은 lookup visual 안에서 직접 해소했습니다.

## 분량

추정식: 주 흐름 본문자수/600 + visible visual×1.0 + code×2.5. code source·static output은 본문 문자수에서 제외하며 collapse는 전 절 0개입니다. before는 현재 canonical, after는 staging을 같은 스크립트로 다시 측정했습니다.

| 절 | before 문자 / visual / code / 분 | after 문자 / visual / code / 분 | 판단 |
|---|---:|---:|---|
| §1 | 6,357 / 3 / 1 / 16.1 | 6,357 / 3 / 1 / 16.1 | 본문 보호, code 주석만 추가 |
| §2 | 5,605 / 3 / 1 / 14.8 | 5,588 / 3 / 1 / 14.8 | visual 상태 해설을 더 짧고 정확하게 교체 |
| §3 | 5,440 / 3 / 1 / 14.6 | 5,440 / 3 / 1 / 14.6 | 본문 보호, 축 라벨과 code 주석만 추가 |
| §4 | 5,712 / 3 / 1 / 15.0 | 5,712 / 3 / 1 / 15.0 | 본문 보호, 6×6 표와 code 주석만 추가 |
| §5 | 5,795 / 3 / 1 / 15.2 | 5,795 / 3 / 1 / 15.2 | 기존 PASS 보호 |
| §6 | 5,928 / 4 / 0 / 13.9 | 5,985 / 5 / 0 / 15.0 | graph visual 추가분을 반복 산문 축약으로 상쇄 |

평균은 before 약 14.9분, after 약 15.1분입니다. §1·§5가 상단을 조금 넘지만 보호 항목을 덜어내지 않았고, 신규 graph visual을 포함한 전체 평균은 목표 경계 수준입니다.

## index·파일 불변식

- before: index 20 = interactive 19 + hidden frames 1, visible 19, 상태 53.
- after: index **21 = interactive 20 + hidden frames 1**, visible **20**, 상태 **58**.
- 신규 항목은 graph-neighbor-attention-states 1개뿐입니다. hidden multi-head-pattern-states와 legacy frame/source backup은 삭제하지 않았습니다.
- visible ref unique 20, orphan ref 0, bound_section mismatch 0, missing asset 0.
- 모든 interactive 항목은 기존 allow-scripts·외부망 차단 CSP·max_height_px:720 계약을 유지합니다.
- qkv-matmul-grid 1→3상태와 graph 3상태가 상태 수 +5의 전부입니다. 다른 자산의 상태 수·default state는 유지했습니다.

## 검증 증거

- python3 -m py_compile build-interactive-diagrams.py → PASS.
- staging 6절을 canonical 메타에 메모리 병합한 backend validate_concept → 위반 **0**.
- 5개 code 실제 실행 → 표시 텍스트 static_output과 **5/5 일치**(terminal 마지막 개행만 정규화).
- UV_CACHE_DIR=/tmp/ssenbai-uv-cache uv run --with sympy python tools/viz/mathcheck.py visualizations/*.html → **20/20 PASS**.
- 생성 스크립트 재실행 전후 20 HTML+index SHA-256 출력 → **동일**.
- Math.random·Date.now·requestAnimationFrame·slider/input 0. 외부 network 참조 0(http://www.w3.org/2000/svg는 SVG namespace).
- 공통 renderer는 430px 이하에서 단일/폭 넓은 matrix를 1열 panel로 전환하고 cell 최소 폭을 22px로 낮춥니다. 모든 상태는 선택 상태만 DOM에 그리며 다음 상태 답을 미리 노출하지 않습니다.
- 실제 브라우저의 file:// 열기는 보안 정책으로 차단되어 저자 단계의 360px/desktop 스크린샷·click·console 전수는 수행하지 못했습니다. 우회 렌더를 하지 않았으며, frontend sync 뒤 localhost에서 20개·58상태를 확인해야 합니다.

## 수정 파일 범위

- staging: _workspace/refine/math-transformer-math/sections/01~06-*.json
- source: _workspace/content/math/transformer-math/visualizations/src/build-interactive-diagrams.py
- semantic scene 변경 HTML 9개:
  - embedding-lookup-states.html
  - qkv-projection-states.html
  - qkv-matmul-grid.html
  - attention-three-steps-states.html
  - causal-mask-states.html
  - multi-head-roles-states.html
  - llm-causal-attention-states.html
  - vit-patch-states.html
  - recsys-sequence-states.html
- 신규 HTML: graph-neighbor-attention-states.html
- shared renderer 재생성: 위 9개를 포함한 build-interactive-diagrams.py 소유 HTML 17개.
- index: 8장 graph-neighbor-attention-states 항목 추가 및 기존 8장 항목 보존.

## 결함 10유형 자가 점검

1. **본문↔그림 거짓**: §2 본문이 부르는 X·W·결과가 모두 화면에 있습니다.
2. **판본 어긋남**: §4와 §6은 같은 여섯 토큰 축을 사용합니다.
3. **인용 문자열 없음**: t1~t4, 여섯 token, patch id, item 이름이 실제 행·열에 있습니다.
4. **결론 변수 없음**: 가중치, 미래 mask, edge 가시 범위가 화면에 있습니다.
5. **좁은 폭**: wide/single panel 모바일 CSS를 추가했습니다. actual localhost 렌더는 자가신고 잔여입니다.
6. **색 충돌**: primary blue는 현재 선택·강조 대상, ink/faint는 구조·비대상으로 유지했습니다.
7. **과장 단정**: head/LLM/ViT/추천 weight를 실제 측정값이나 의미 이해의 증거로 확대하지 않았습니다.
8. **순서 주장**: mask→softmax, projection→reshape, neighbor mask→weight→Value 합의 의존 순서를 보존했습니다.
9. **자산 상호작용**: §4 head 표와 §6 LLM 표의 token 축, §2 code와 matmul grid fixture를 맞췄습니다.
10. **반영 확인**: source·HTML·index·staging을 재독해 count, claim, hash, schema를 검산했습니다.

## 저자 자가신고

- code 주석은 줄 번역이나 변수명 반복이 아니라 핵심 수학↔NumPy 결정에만 붙였습니다.
- §5 PASS 의미를 훼손하지 않았습니다.
- 3D를 추가하지 않았고, high-dimensional embedding을 3D 실제 좌표처럼 제시하지 않았습니다.
- localhost 360px/desktop actual render는 저자 보고의 미충족 항목입니다. 독립 검증자는 이 결과를 사실로 가정하지 말고 sync 후 직접 렌더해야 합니다.

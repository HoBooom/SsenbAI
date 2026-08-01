# notes — math.functions-and-differentiation (개념 전용 레슨)

- **개념 전용**: 수학 트랙 규칙(content-schema §3)에 따라 notebook.json 미저작, `binds_cells` 미사용. curriculum.json의 sub_topics 6개가 그대로 섹션 골격.
- **본문 설계**: [MVP] 단일 `body` = 비유 주도(자판기/빵 공장/기어비/안개 낀 산/믹싱 콘솔/책임 릴레이) + AI 연결/사용 맥락 + 기하학적 기억 포인트. master의 극한 정의·엄밀 유도·행렬미분 세부 규약은 학습자 화면에서 제외하고 citations/media 메타데이터만 보존.
- **손계산 앵커(flow 재저작 후 현행화, 2026-07-07)**: f(x,y)=x²y @(2,3)를 §3·§5가 공유 — ∇f=(12,4), §3 전방차분 h=1e-4→12.0003, §5 전방차분 h=1e-5→12.00003(오차 3.0e-5). §4(Jacobian/Hessian)는 별도 예제(f:R²→R², Hessian 곡률 3상태 convex/saddle/concave)를 쓰며 이 앵커를 재사용하지 않음 — QA(review-ch3-full.md) 대조로 확인.
- **점증성**: 선행 챕터(linear-algebra-numerics)의 벡터/행렬 곱/코시–슈바르츠/부동소수점 상쇄를 명시적으로 재사용. 6절 말미에 다음 챕터(최적화) 예고.
- **검수 포인트**: (1) chain rule 유도의 선형 근사 논증 엄밀성 수준(L1 대상 적정성), (2) matrix calculus 혼합 규약(분자 레이아웃 + gradient 열벡터) 서술의 혼동 여지, (3) gradient check 임계값(1e-7)·h 권장값의 실무 통용성.

## §1~§6 flow 재저작 (2026-07-07, 신규 math 표준 — 챕터 전체 6/6 완료)

레거시 단일 body_md(easy/master 없는 산문)를 전부 `body.flow` [시각→설명] 교차 블록으로 전환. 기존 레거시 interactive/animation viz(chain-rule-pipeline·gradient-field·tangent-slope) 3종은 flow에서 참조 해제(§8-15-1 warning, 학습자 화면 미노출).

### §1 model-is-a-function — flow 6블록
콘텐츠 축: ①자판기 비유, 함수=$f(x)$ ②층=컨베이어 벨트 ③**수학 $f(x)$ ↔ 코드 `model(x)`/`model.forward(x)`, 합성 $g(f(x))$ ↔ `nn.Sequential`** ④선형층만 vs ReLU 포함 비교 코드(선형 합성=선형 증명) ⑤활성화 함수 선택(ReLU/GELU/sigmoid), vanishing gradient. **frames `activation-necessity-states`**(3상태: linear/relu/compare) — 활성화 없으면 층을 쌓아도 직선 하나로 붕괴함을 시각화.

### §2 composite-functions-and-chain-rule — flow 7블록
콘텐츠 축: ①빵 공장 비유($y=f(g(x))$) ②신경망=거대 합성함수, gradient·backprop 예고 ③**수학은 손으로 $f'\times g'$ 곱셈, 코드는 autograd `loss.backward()`가 자동 수행** ④$g(x)=x^2$, $f(u)=u^3$ 합성 미분 실제 계산(벡터화, x=1에서 민감도 2·3·곱 6이 그림과 결속) ⑤PyTorch autograd 연결. **frames `chain-rule-relay-states`**(3상태: stage1/stage2/total) — 단계별 민감도 곱셈 릴레이(1→2→6)를 점 증폭으로 시각화.

### §3 partial-derivatives-and-gradient — flow 7블록
콘텐츠 축: ①안개 산 비유, 편미분=한 방향 기울기 ②믹싱 콘솔 손잡이, gradient=학습 나침반 ③**수학 $\nabla f$ ↔ 코드 `.grad`/`torch.autograd.grad()`** ④$f(x,y)=x^2y$ @(2,3) 편미분+전방차분 검산(챕터 공통 손계산 앵커 재사용, ∇f=(12,4)) ⑤경사하강법 예고. **frames `gradient-direction-states`**(3상태: east/north/gradient) — 동서·남북 편미분이 합쳐져 등고선에 수직인 gradient 화살표가 되는 과정.

### §4 jacobian-and-hessian — flow 8블록
콘텐츠 축: ①Jacobian=민감도 표(gradient는 1행뿐인 Jacobian), 2절 연쇄법칙이 행렬곱 $J_f J_g$로 확장 ②2차 최적화 개관 ③**수학 $J,H$ ↔ 코드 `torch.autograd.functional.jacobian`/`hessian`** ④f:R²→R² Jacobian 손편미분 구성(x=[2,1]) ⑤Hessian 100만×100만 크기 문제→1차 정보만 사용. **frames `hessian-curvature-states`**(3상태: convex/saddle/concave) — 곡률 부호가 골짜기·안장·봉우리를 가름(z=x²+y²/x²-y²/-(x²+y²)).

### §5 gradient-check — flow 7블록
콘텐츠 축: ①수치 미분=계산기 검산 비유 ②직접 짠 backprop 코드의 조용한 버그 잡기 ③**수학 극한 정의 $\lim_{h\to0}$ ↔ 코드는 유한 h(1e-5)=유한차분(finite difference), 극한→근사의 실용적 타협** ④f(x,y)=x²y @(2,3) 해석적 vs 수치 미분 대조(챕터 앵커 재사용, 오차 3e-5) ⑤`torch.autograd.gradcheck`. **frames `secant-to-tangent-states`**(3상태: h=1.5/0.6/0.15) — h가 작아질수록 할선이 접선에 수렴.

### §6 ai-link-backpropagation — flow 5블록 (종합 섹션)
콘텐츠 축 ①②(1~5절 절 번호 정확히 인용해 회수: 1절 함수·2절 연쇄법칙·3절 gradient·4절 Jacobian·5절 gradient check) 중심, ③생략(새 표기 없음, 각 절에서 이미 다룸), ④2층 스칼라 forward/backward 손 시연(y=w2·(w1·x), 2절 기어비 2×3=6과 결속) ⑤PyTorch autograd `loss.backward()`. **시각자료 미부착**(math-track §6 원칙). visual 0개 warning은 의도된 것.

### 검증
- static_output 7개 code 블록 전부 실제 python3 실행 결과와 바이트 일치 확인(챕터 공통 앵커 f(x,y)=x²y @(2,3)의 수치 사슬이 §3·§5·§6 전반에서 일관 재사용됨 — 12.0/[12,4]/12.0003/오차3e-5 등).
- 프론트 미러 동기화는 sync-viz-assets.py + concept.json 복사로 완료 예정.

## 가독성 리듬 표준 확산 적용 (2026-07-09, math-track §2b — 챕터1 파일럿 확정본)

챕터1(data-representation) 사용자 검수 2회로 확정한 가독성 리듬 표준(도입 훅 콜아웃 · `### 소제목` 독립 블록 분할 · `> **한 줄 정리**` 구간 정리 콜아웃 · 비유 원칙)을 이 챕터 6개 섹션 전체에 확산. **visual/formula/code 자산 17개는 바이트 지문(viz/caption/body_md · katex/note/plain/vars · code/explanation_md/static_output) 일치로 무변경 확인**, text(산문) 블록만 재작성. 소제목/콜아웃은 전부 독립 text 블록(산문 블록에 `###`/`>` 혼입 0건). 훅 라벨은 emphasis 스팬 고정.

| 섹션 | 블록수 | 소제목 | 정리 | 비유(섹션당 1) | 훅 |
|------|--------|--------|------|----------------|----|
| §1 model-is-a-function | 6→15 | 4 | 2 | 자판기(함수=규칙대로 나오는 기계) | O |
| §2 composite-…-chain-rule | 7→14 | 4 | 2 | 빵 공장(앞 기계 출력=뒤 기계 입력=합성) | O |
| §3 partial-…-gradient | 7→14 | 4 | 2 | 안개 낀 산(높이=출력, 동서·남북=두 입력) | O |
| §4 jacobian-and-hessian | 8→17 | 5 | 2 | 스키장(굽은 정도=곡률=코스 난이도) | O |
| §5 gradient-check | 7→14 | 4 | 2 | 시험 검산(계산기=수치 미분) | O |
| §6 ai-link-backpropagation | 5→11 | 4 | 1 | 빵 공장 검수대(불량 추적=책임 역방향 릴레이) | O |

- **비유 정리(다중→1개)**: 표준 이전 상태에 섞여 있던 이중 비유를 섹션당 1개로 압축하고 나머지는 정확한 서술로 대체. §1 밸브(활성화)→정확한 함수 서술("음수를 0으로 자르는 함수")로, §3 믹싱 콘솔·나침반→"파라미터 하나하나의 편미분을 모은 목록"/"방향을 정하는 기준"으로, §4 손잡이·계기판(Jacobian)→"입력 성분·출력 성분의 짝"으로. 각 비유는 정의 선행 + 1:1 대응 명시 + 수학 용어 착지 문장 부착.
- **종합 섹션(§6) 정리 콜아웃 1개**(남발 금지 규칙) — 마지막 "예측→채점→역전파→업데이트" 한 줄만.
- **분량 원칙**: 훅·소제목·콜아웃 추가분만큼 기존 중복 서술(예: §1·§2 말미 "기억할 한 문장" 산문)을 콜아웃으로 흡수해 전체 분량 유지.
- **자체 검증(python3)**: 자산 지문 17/17 일치(mismatch 0) · 훅 6/6 · `###`/`>` 혼입 0건 · `$` 균형 전 블록 짝수 · json roundtrip 안정. seed.py 미실행(오케스트레이터 일괄 실행 예정).

### 2026-07-09 시각자료 새 디자인 재생성 + §6 채움
기존 5개(activation-necessity·chain-rule-relay·gradient-direction·hessian-curvature·secant-to-tangent) 새 디자인 스펙(각진·고대비·프레임 내 한글 없음·수학정확)으로 재렌더, 상태 유지. 신규 1개: backprop-relay-states(§6 ai-link-backpropagation — 기존 viz 없던 섹션에 순전파/역전파/둘다 3상태). 소스 src/ch3-a.py·ch3-b.py. 레거시 HTML(tangent-slope·chain-rule-pipeline·gradient-field) 미배치. in-page 6섹션 렌더 검증 통과.

## 2026-07-16 섹션 구성 표준 재구성 — 설계 기록 (§4.0 설계-우선: 렌더 전 기록)

### 난점 스캔 (섹션 전체 — 신설 후보만, 기존 viz 커버 지점은 제외)

1. **§1 "함수 — 넣으면 규칙대로 나오는 기계"** — 챕터의 첫 직관 자리인데 시각 0개. "넣으면 규칙대로 나온다"는 문장만으로는 입력→규칙→출력의 방향성과 "같은 규칙에 무엇을 넣어도 일관되게 반응한다"는 감각이 잡히지 않음(자판기 비유가 글로만 존재).
2. **§2 "AI에서는 층이 곧 합성함수"** — "층을 쌓은 구조 = 합성함수"라는 1:1 대응이 텍스트로만 서술됨. 특히 수식 $y=f(g(h(x)))$는 안→밖(오른쪽에서 왼쪽) 순서인데 데이터 흐름은 왼→오라서, 표기 순서가 뒤집힌다는 지점에서 입문자가 막힘.
3. **§3 "편미분 — 한 방향으로만 살짝 움직여 보기"** — 기존 gradient-direction-states는 결과(등고선 위 화살표 합성)만 보여줌. "다른 변수를 고정하고 한 방향으로만 자른다(슬라이스)"는 편미분의 정의 동작 자체가 시각화되어 있지 않음 — ∂ 기호의 뜻이 여기서 막힘.
4. **§4 "Jacobian — 벡터→벡터 함수의 민감도 표"** — "모든 입출력 짝의 민감도를 표로 정리한다"가 텍스트로만 서술. 민감도 4개(2입력×2출력)가 왜 행렬이라는 격자에 그 위치로 들어가는지(행=출력, 열=입력)가 그림 없이는 추상적.
5. **§5·§6** — secant-to-tangent(h 수렴)·backprop-relay(역방향 릴레이)가 각 소제목의 난점을 이미 정확히 커버. 신설 불요(사전 스캔 동의).

### 표현 선택 + 근거 (§4.1 매핑)

| viz | 표현 | 도구 | 근거 |
|---|---|---|---|
| function-machine (1상태) | 입력 사각형 → 규칙 상자($f(x)=2x+1$) → 출력 사각형, 실측 예시 2줄(3→7, 5→11) | matplotlib(vizstyle) | 계산 구조(데이터 흐름 다이어그램) — 기하 불요. 실제 계산값으로 "규칙의 일관성"을 보임 |
| layers-as-composition (1상태) | 3층 스택(x→h→g→f→y) + 아래 $y=f(g(h(x)))$ 수식, 층↔글자 점선 연결(교차) | matplotlib(vizstyle) | 아키텍처↔표기 대응 다이어그램. 연결선의 교차 자체가 "표기는 안→밖, 흐름은 왼→오" 난점의 답 |
| partial-slice-3d (2상태: x-slice/y-slice) | 곡면 $f=x^2+y^2$ + 절단 평면 + 단면 곡선 + 접선. §3 공통 지점 (1.5, 1.0)에서 실제 기울기 3.0/2.0 | matplotlib 3D | "고정하고 자른다"는 동작은 2D 등고선으로 표현 불가 — 곡면 절단이 정의 그 자체. 상태 버튼으로 x/y 방향 비교(비교가 학습 포인트) |
| jacobian-sensitivity-table (2상태: links/matrix) | ① $x_0,x_1$→$y_0,y_1$ 4개 민감도 연결선(실제 값 4·1·3·6) ② 같은 값이 2×2 격자에 행=출력·열=입력으로 정리 | matplotlib(vizstyle) | 계산 구조(숫자 격자) — §4.1 "행렬은 공간 변형이 아니라 계산 구조로". 값은 본문 code 블록의 $f(x)=[x_0^2+x_1,\ 3x_0x_1]$ @ $x=(2,1)$과 동일(J=[[4,1],[3,6]]) — 그림→코드 수치 결속 |

### 스토리보드 + 배치 위치

- **function-machine**: 단일 프레임. 왼쪽 입력(3, 5) → 중앙 규칙 상자 → 오른쪽 출력(7, 11), 레인 2개 수평 화살표. 없애는 오해: "함수 = 어려운 수식"이 아니라 "일관된 변환 규칙". 배치: §1 자판기 산문 블록 바로 뒤.
- **layers-as-composition**: 단일 프레임. 위 = 층 스택(왼→오 화살표), 아래 = 합성 수식, 층별 색(h=INK·g=ORANGE·f=PRIMARY)과 점선 연결(교차). 없애는 오해: "수식의 f가 첫 층"(실제로는 마지막 층). 배치: §2 "AI에서는 층이 곧 합성함수" 첫 문단(층 100개 서술) 뒤 — 문단 분할해 [시각→설명] 유지.
- **partial-slice-3d**: 상태 1 = 평면 $y=1.0$으로 절단, 단면 곡선 $z=x^2+1$ 강조 + 점 (1.5, 3.25)의 접선(기울기 3.0). 상태 2 = 평면 $x=1.5$, 단면 $z=2.25+y^2$, 접선 기울기 2.0. 두 상태 공통 캔버스(동일 limits·시점). 없애는 오해: "편미분은 뭔가 다른 종류의 미분" → "다른 변수를 고정해 1변수 미분으로 만든 것". 배치: §3 편미분 정의 문단 뒤(gradient-direction은 gradient 묶기 문단 뒤로 유지 — 기존 text 블록을 두 문단으로 분할해 시각 벽 방지).
- **jacobian-sensitivity-table**: 상태 1 = 노드-연결선 다이어그램(출력별 색: $y_0$행 PRIMARY, $y_1$행 ORANGE), 각 선에 실제 편미분 값. 상태 2 = 같은 값·같은 색이 2×2 격자로 착지(행 라벨 $y_0,y_1$·열 라벨 $x_0,x_1$). 없애는 오해: "Jacobian은 새로운 연산" → "민감도들을 주소(행=출력, 열=입력)에 맞춰 정리한 표일 뿐". 배치: §4 민감도 표 산문 블록 뒤.

### 2026-07-16 후속 — 3.1 network-as-functions 신설 (설계 기록, §4.0)

**난점**: "신경망 내부가 함수"·"층으로 쌓아야 비선형"이 3.1에서 글과 붕괴 코드로만 존재 — 부품 하나가 함수 상자라는 심상, 그리고 "부품 하나로는 직선 경계뿐"이라는 한계가 시각화되어 있지 않음. 레퍼런스("함수 상자로 그린 신경망" 계열)를 vizstyle 스펙(각진 형태·화이트 캔버스·프레임 내 한글 없음·PRIMARY/ORANGE 2색, 핑크 등 레퍼런스 색 배제)으로 이식.

**표현 선택**: 계산 구조 다이어그램(입력 ORANGE_FILL 박스 → w 라벨 간선 → PRIMARY_FILL 함수 박스+내부 INK 곡선 아이콘 → 출력 패널) — §4.1 "아키텍처=박스 스택" 매핑. 상태 4개(비교·전환이 학습 포인트).

**상태 설계 근거(수치 정직성 — 전부 실제 계산·고정 시드)**:
1. `function-box` — 부품=함수 뼈대만(패널 없음, 중앙 배치). 없애는 오해: "뉴런은 함수와 다른 무엇".
2. `linear` — 회귀 데이터(seed 0, y=0.8x+0.3+N(0,0.16²)) + `np.polyfit` 실측 직선. 선형 부품의 능력 = 직선 긋기.
3. `sigmoid` — V자 2클래스 데이터(seed 2, 규칙 x2>|x1|-0.1)에 단일 sigmoid 뉴런(로지스틱 회귀, GD 400스텝 실제 학습)의 확률 음영+p=0.5 경계. **단일 sigmoid의 결정 경계는 수학적으로 직선** — 레퍼런스처럼 곡선으로 그리면 거짓이므로 소프트 음영이 있는 직선으로 정직하게(파란 점 일부가 경계를 넘는 실패가 다음 상태와의 대비).
4. `network` — 손으로 정한 고정 가중치 MLP(W=[[1,0],[-1,0],[0,1]], b=[0,0,1.5], v=[-4,-4,4], c=-5.6 → 경계 x2=|x1|-0.1)를 grid에서 numpy 실제 평가 — 조각별 직선(V자) 경계가 같은 데이터를 깔끔히 가름. assert로 경계 위/아래 부호 검증.

**배치**: "### 층을 잇고, 활성화로 거른다" 소제목 바로 뒤([시각→설명] — 시각 먼저), 기존 text 첫 문장을 "위 그림에서 본 것처럼…"으로 최소 수정. 이후 formula→활성화 질문 text→activation-necessity visual 순서 유지 — visual 연속 없음(중간에 text/formula 2블록).

**검증**: 4상태 공통 캔버스 1113×607 동일(초기 imshow aspect="auto"가 equal aspect를 깨 631px로 벌어진 것을 교정), 렌더 4장 육안 검수(y라벨-화살표 겹침 1회 수정 재렌더), sync 28파일, seed roundtrip deep-diff=0, s/1 200.

### 2026-07-16 §1 activation-necessity-states 2차 — 수식 in-frame + 진짜 3층(사용자 지시)
- 프레임 상단에 해당 상태의 **수식을 크게 배치**: linear = 3층 스택식 y=W3(W2(W1x+b1)+b2)+b3 → "= 0.86x+2.20 (ONE straight line)" 붕괴 병기 / relu = ReLU 2겹 삽입식 / compare = 두 수식 색 대응(파랑=붕괴식+정리값, 주황=ReLU식) + "same weights - the only difference is ReLU".
- 모델을 실제 **선형층 3개**(1→3→3→1)로 확장 — 구 프레임은 2층이었고 소스-프레임 프로버넌스도 불일치 상태였음(구 src는 다른 문구). 가중치는 수치 탐색으로 선정(붕괴 기울기 0.86 — 수평 회피, ReLU 꺾임 다수, 두 곡선 최대 차 1.6), 붕괴 항등 np.allclose assert. 꺾임점은 2계 차분으로 자동 검출해 표시.
- 3상태 공통 캔버스(950×559), vizstyle 팔레트, 프레임 내 한글 0. visual body_md 재저작(수식 in-frame 안내·새 수치·1층/2층 ReLU 꺾임 중첩), 코드 도입에 "그림은 3층, 코드는 손으로 따라갈 2층 예제(원리는 층수 무관)" 정합 문장 추가 — 코드 블록(2층·static_output)은 손추적 원칙대로 유지. index alt 3종 갱신, sync·seed(roundtrip=0)·픽스처·s/1 200.

### 2026-07-16 §1 "인공지능이 주로 쓰는 함수들" 신설 — ai-common-functions 4상태(사용자 지시)
- "함수 기계"와 "신경망과 함수" 사이에 소제목 신설, **`### 실무: 어떤 활성화를 고르나`(섹션 말미)를 흡수·제거** — 쓰임새/이유 설명이 함수 소개 시점으로 앞당겨짐.
- viz `ai-common-functions`(상태 버튼 ReLU→sigmoid→softmax→GELU — 공간 절약): **수식은 프레임 안에**(ReLU=max(0,x)·σ=1/(1+e^-x)·softmax 정의식·GELU=x·Φ(x)), 곡선/막대는 실계산(softmax는 로짓 [2,1,0.1]→확률 [0.66,0.24,0.10] 합1 assert, GELU는 math.erf로 Φ 계산 — 음수 구간 잠김까지 정확). GELU 프레임엔 ReLU 점선 대조. 하단 영문 용도 태그, 4상태 동일 픽셀 캔버스(풀블리드).
- body_md는 수식 서술 없이 **언제/왜만**: ReLU=은닉 기본(싸고 gradient 생존)·sigmoid 은닉 남용=vanishing gradient(흡수분)·sigmoid=이진 확률 출력·softmax=다중 클래스 합1(챗봇 다음 단어)·GELU=매끈한 ReLU(트랜스포머 기본).
- 사용자 UI 편집분("### 신경망과 함수" 개명·Point 콜아웃) 보존. sync·seed(roundtrip=0)·픽스처·프레임 4종 200·s/1 200.

### 2026-07-16 §2 도입 수학 우선 재저작 + 릴레이 프레임 표기 정합(사용자 지시: 빵 비유 과잉·중구난방)
- §2 도입 산문에서 빵 공장 비유 제거 — 합성 정의(g 안쪽·f 바깥·중간값 u)→구체 수치(g=2x, f=3u → y=6x)→Δx→Δu→Δy 배율 릴레이(3×2×Δx=6Δx가 기울기 6과 일치 검산)의 수학 우선 전개로 교체. visual body_md(기계/밀가루→x·g·u·f·y, 점 1→2→6)·formula vars(기계→함수, du/dx·dy/du 그림 대응)·§3 "빵 공장과 똑같은" 참조도 동반 교정.
- **chain-rule-relay-states 재렌더 — 표기 정합**: 커밋 프레임(ch3-a.py산(産))은 x→f→y→g→z로 본문·공식(f(g(x)))과 반대였고 body_md가 말하던 "점 개수" 요소도 없었음 → 전용 스크립트 재작성(x→[g]→u→[f]→y, du/dx=2·dy/du=3, Δ 단위 점 1→2→6, total에 dy/dx=(dy/du)×(du/dx) 곱셈식). 3상태 공통 캔버스(1320×616), 프레임 내 한글 0. ch3-a.py의 act()·chain() 중복 렌더러 제거(전용 스크립트 단일화 주석).
- 3.6 도입 "첫 절부터 우리를 따라온 빵 공장" 매달린 참조 → 자체 도입("2절 합성함수 릴레이의 실물판")으로 교정 — 3.6의 비유는 서사 섹션 1개 원칙 내 유지. sync·seed(roundtrip=0)·픽스처·s/2 200.
- (추가) §2 코드 블록 주석·해설도 빵 비유 제거: 주석 "두 기계/밀가루→반죽/빵" → "안쪽 g: x→u / 바깥 f: u→y"(그림의 du/dx·dy/du 대응 명기), explanation_md는 릴레이 그림의 2×3=6과 결속 + "그림은 상수 배율의 최단순 사례, 일반 함수는 위치마다 민감도가 달라 f'를 u=g(x) 지점에서 잰다" 연결 신설. static_output 실행 재검증(exec 일치 OK).

## 2026-07-16 신설 — 3.2 derivative-and-tangent "미분" 섹션 (설계 기록, §4.0 렌더 전 기록)

**섹션 신설 배경(사용자 지시)**: 3.1(모델=함수)에서 곧바로 연쇄법칙으로 넘어가 미분 자체(순간 변화율·접선)의 정의와 기하 직관이 챕터에 없음. 코드 0개 섹션(새 표준 — 수치 확인은 후속 절·3.5가 담당), 비유 주도 금지 — 평균 변화율→극한 수열(실계산)→기하(2D 접선→3D 접평면)→AI(손실 곡면의 미분 0 바닥).

**난점 스캔**:
1. "순간 변화율" — 평균 변화율 수열(3, 2.1, 2.01, …→2)은 숫자로 충분(시각 불요).
2. "미분 = 접선의 기울기, 위치마다 다름" — 텍스트만으로는 '함수 전체의 성질'로 오해 → 같은 곡선의 세 지점 접선 비교 필요. 기울기 0 = 평평한 바닥이 AI 연결의 복선.
3. "3D에서 미분 = 접평면(국소 선형 근사)" — '확대할수록 평면처럼 보인다'는 국소성이 글로는 안 잡힘 → 전체 뷰/확대 뷰 2상태 비교. 3.4(partial-slice-3d, 절단=편미분)와 역할 분리 — 여기는 근사만.
4. "손실 곡면에서 미분 0 = 학습이 멈추는 바닥" — 접평면의 기울어짐(내리막 존재) vs 수평(바닥) 대비. ch2 loss-landscape(지그재그 경로)와 달리 접평면이 주인공. gradient 벡터·경사하강 경로는 후속 절 예고로만.

**표현 선택 + 실계산 값**:
| viz | 표현·도구 | 실계산 |
|---|---|---|
| derivative-tangent-2d (3상태) | 곡선 $f(x)=x^2-1$ + 세 지점 접선, matplotlib 2D | $f'(x)=2x$: $x=-1.5/0/+1.5$ → 기울기 $-3/0/+3$ (해석적), $x=0$ 접선은 실제 최소점 $y=-1$에 수평 |
| tangent-plane-3d (2상태) | 굽은 곡면 $f=\sin(1.2x)\cos(1.2y)$ + $P=(0.6,0.4)$ 접평면, 전체 뷰/확대 뷰, matplotlib 3D | $f_x,f_y$ 해석적, 확대 창($P\pm0.25$)의 max $|f-L|$은 grid 실측값을 프레임에 표기 |
| derivative-zero-minimum (2상태) | 손실 그릇 $L=0.6x^2+0.4y^2$ + 경사 지점 $(1.1,0.8)$의 기운 접평면 vs 최소점 $(0,0)$의 수평 접평면, matplotlib 3D | 접평면 계수 해석적($L_x=1.2x, L_y=0.8y$), 두 상태 공통 limits·시점 |

**스토리보드·배치**: [훅] → 소제목1(평균→극한, formula) → 소제목2(2D 접선) 뒤 viz① → 정리1 → 소제목3(3D 접평면) 뒤 viz② → 소제목4(AI 연결) 뒤 viz③ → 정리2 → 다음 절 예고. 배선: concept.sections[1] 삽입 + curriculum.json sub_topics[1] 삽입 + 3.1 말미 예고 문장 갱신 + 구 연쇄법칙 절 도입의 미분 첫-소개 표현을 "앞 절" 참조로 경미 수정.

### 2026-07-16 실행 기록 — 3.2 derivative-and-tangent 신설 완료

- **섹션**: sections[1] 삽입, 19블록·코드 0개(새 표준의 코드 없는 섹션 — 수치 확인은 후속 절·gradient check 소관). 골격 = 훅 → 순간 변화율(평균→극한 수열 3→2.1→2.01→2.001→2, 실계산) + 극한 정의 formula → 기하 2D(접선) + viz① → 정리1 → 3D(접평면·국소 선형 근사) + viz② → AI 연결(미분 0 = 바닥) + viz③ → 정리2 → 다음 절 예고. 비유 없음(수학 우선), 소제목 4·정리 2·훅 1.
- **viz 3종(7프레임)**: derivative-tangent-2d(3상태 neg/pos/zero — f=x²−1, f'=2x 해석적 −3/+3/0, zero 상태 = 실제 최소점 수평 접선), tangent-plane-3d(2상태 full/zoom — f=sin(1.2x)cos(1.2y), P=(0.6,0.4), 확대 창 실측 max|f−L|=0.0878을 프레임 표기), derivative-zero-minimum(2상태 slope/minimum — L=0.6x²+0.4y², 접평면 계수 해석적, 공통 limits·시점). 렌더 후 육안 검수 3회 보정: 2D 라벨-곡선 겹침(top-center 이동)·3D 접점 대비·zero-minimum 상단 라벨 잘림/패치 축소.
- **배선**: curriculum.json(소스+frontend 복사본) sub_topics[1] 삽입, curriculum-data.ts 챕터3 subs 배열 2번째 삽입, 3.1 말미 예고 문장 "미분 → 그다음 연쇄법칙"으로 갱신, 구 연쇄법칙 절 도입 2곳을 "앞 절에서 배운/세운" 참조로 경미 수정(사용자 병행 편집본 기준 — 빵공장 비유 제거·ai-common-functions viz 추가 등 사용자 개정 확인 후 신선본 위에서 작업).
- **검증**: 구조 점검(새 섹션 시각 벽 0·소제목 독립·$ 균형·bound_section·버튼명-라벨 일치) 통과 — 기존 섹션의 라벨 참조 스타일 플래그는 사용자 저작분(미수정). sync 39파일, seed roundtrip deep-diff=0, s/1~s/7 전부 200, /curriculum 200.
- (개정) §2 미분 섹션 전면 재저작(사용자 초안 반영) — 제목 "미분 — 조금 밀었을 때 얼마나 변할까?"(curriculum 3곳 동기화), "조금 밀었을 때 얼마나 반응하나"를 관통 표현으로: 훅(학습의 출발점)→평균 변화율 수치 수열(리스트체)→h="미는 폭" formula vars 재저작→할선→접선(2D viz body_md에 위치별 −3/+3/0 서술 이관+"위치마다 달라지는 값" 강조)→접평면("가까이 보면 평면")→손실 지형(곡선/곡면/지형 사다리, 기울면 내리막 잔존/수평이면 바닥 후보)→마무리(핵심 질문 재확인+연쇄법칙·역전파 예고). 콜아웃은 정리 2개 유지(초안의 인용 남발은 산문 볼드로 흡수), 문장 밀도 완화.

## 2026-07-17 §3.3~§3.7 직관·AI 연결 개선

사용자 요청에 따라 3.3~3.7 본문을 부분 재저작. 새 시각자료는 만들지 않고 기존 frames를 유지하면서, 각 섹션에서 수학적 대상 → 기하 직관 → AI 코드/실무 대응이 더 직접 연결되도록 수정했다.

- **3.3 연쇄법칙**: 합성함수 설명을 $x \to u \to y$ 변화 릴레이 중심으로 압축하고, $f'(g(x))$는 안쪽 결과 지점에서 재는 민감도라는 점을 코드 도입부에 명확히 추가.
- **3.4 편미분·gradient**: 비유 의존도를 낮추고, 다변수 손실에서 "한 파라미터만 움직여 보는 민감도" → 곡면 절단 → gradient 방향 → optimizer 한 걸음 순서로 재정렬.
- **3.5 Jacobian·Hessian**: Jacobian을 단순 표가 아니라 $\Delta y \approx J\Delta x$인 국소 선형 지도까지 확장. 코드 블록에 `J @ dx`와 실제 변화량 비교를 추가. Hessian은 곡률 의미와 실무 근사 사용을 더 명확히 설명.
- **3.6 gradient check**: 유한차분 설명을 중앙차분 중심으로 개선하고, static code도 중앙차분으로 교체. backprop은 학습 엔진, gradient check는 검산기라는 역할 분리 강조.
- **3.7 backpropagation**: 빵 공장 비유를 계산 그래프 설명으로 대체. 코드 예시는 출력 자체 대신 실제 제곱오차 손실 $L=\frac12(y-target)^2$에서 역전파가 시작되도록 교체.

검증 예정: code 블록 static_output 실제 실행 일치, JSON 구조, flow 참조, frontend mirror 동기화, seed roundtrip, tsc.

## 2026-07-17 §3.4~§3.7 구분선 리듬 복구

사용자 지적 반영. 직전 3.3~3.7 부분 재저작에서 flow 배열을 재구성하면서 소제목 사이의 전용 separator 블록(`<br>---<br>`)을 보존 대상에 포함하지 않아 3.4 이후 쉬는 구간이 사라졌다. 3.4~3.7의 주요 `###` 구간 앞에 separator를 복구하고, 같은 재구성 과정에서 남은 수식 문자열 오타(`\approx pprox`, `h \to o 0`, `x \to o u`)를 교정했다. 시각자료·코드 내용은 유지, 코드 static_output은 재검증 대상.

## 2026-07-17 §3.3 MLP 합성함수 시각자료 추가

사용자 지적 반영. 기존 `layers-as-composition`은 층 이름과 수식 괄호 대응을 보여 주지만, 실제 AI의 MLP가 선형층·활성화·출력 함수로 이어진 합성함수라는 점은 약했다. 새 frames viz `mlp-as-composition`을 추가해 ① MLP 순전파 구조($x \to L_1 \to \phi \to L_2 \to \sigma \to y$) ② 각 층을 $f_1..f_4$ 함수 상자로 보는 관점 ③ $F(x)=f_4(f_3(f_2(f_1(x))))$ 합성식으로 접히는 과정을 3상태로 보여 준다.

설계: 데이터 흐름·아키텍처 표현이므로 matplotlib/vizstyle 사용. 프레임 안 한글 없음, 각진 박스, 고대비 선, 상태 3개. flow에는 기존 추상 대응 그림 뒤에 MLP 구체 예시 visual을 배치해 [추상 대응 → 실제 MLP → 학습/역전파 연결] 순서로 정리했다.

## 2026-07-17 §3.4 "한 방향씩 → 화살표" 흐름 단순화 재저작

사용자 제시 초안 반영. 기존 본문이 정확하나 편미분·gradient·등고선·optimizer·autograd가 촘촘히 붙어 초보자에게 호흡이 가쁘다는 지적에 따라, "한 번에 한 방향씩 물어보고, 그 답들을 모아 화살표를 만든다"는 단일 서사로 재구성했다(19→21블록).

- **골격(소제목 5)**: 훅 → `### 편미분 — 한 번에 한 방향씩 물어보기`(질문 나누기 → ∂ 정의 → 곡면 절단, partial-slice-3d) → `### gradient — 답들을 모아 화살표 만들기`(∇f=(3, 2) 구체 예 — gradient-direction-states의 수치와 결속, 한 줄 정리, formula) → `### 산을 신경망으로 바꾸면`(높이=손실 대응, ∇L 민감도 목록, w←w−η∇L, 학습 4단계 반복) → `### 코드로 확인하기` → `### 정리와 다음 걸음: 경사 하강법`.
- **밀도 완화 핵심**: (1) optimizer 업데이트 규칙·학습 루프를 AI 연결 소제목으로 격리, (2) 코드 앞 autograd 장문 도입을 "코드 뒤 짧은 한 문단"으로 이동(손계산 → .grad 순서), (3) gradient 도입에 ∂f/∂x=3, ∂f/∂y=2 → ∇f=(3, 2) 구체 수치 예 추가.
- **유지**: partial-slice-3d·gradient-direction-states 시각자료(내용 무변경), ∇f formula 블록, numpy code 블록. code static_output 실제 실행 일치 재검증 완료(f=12.0 / grad=[12. 4.] / approx=12.0003).
- 섹션 구성 표준(2026-07-16)과의 차이: 사용자 초안에 따라 AI 연결(산을 신경망으로)이 코드 소제목 앞에 온다(최신 사용자 결정 우선). 표기 대응(∇L ↔ parameter.grad)은 코드 구간에서 처리.
- 사전 심사(2026-07-17, review-functions-and-differentiation-s34-rewrite.md): 조건부 통과 → D1(학습 4단계 리스트 ~습니다체 통일)·D2(업데이트 규칙을 "파라미터 전체를 한꺼번에"로 정밀화)·D3(소제목 "산을"→"곡면을 신경망으로 바꾸면") 반영 완료. frontend 미러는 §3.4만 동기화(§3.2~3.3은 두 사본이 독립 분기 상태라 미러 쪽 미변경 — 정리 필요).
- §3.3 분기 해소(2026-07-17): 사용자가 렌더 스크린샷 2장(3.2 미분·3.3 연쇄법칙)으로 정본 상태를 확정 — 워크스페이스 판(구분선 리듬 + layers-as-composition 미배치, MLP 그림 직행)이 정본. frontend 미러 §3.3을 워크스페이스 판으로 동기화해 두 사본 전체 일치 확인. (3.2는 이미 두 사본 동일 — 스크린샷과 일치.)
- §3.4 미반영 원인 해소(2026-07-17): 실행 중 프론트가 `NEXT_PUBLIC_DATA_SOURCE=api` 모드로 backend DB(JSONB)를 읽고 있어 파일(_workspace·frontend 미러) 수정만으로는 화면에 반영되지 않았음. `cd backend && .venv/bin/python scripts/seed.py` 재시드(멱등, roundtrip deep-diff=0)로 DB 반영, GET /lessons/math.functions-and-differentiation/concept 응답에서 새 21블록·소제목 5종 확인. 파일 편집 후에는 재시드가 필요하고, 편집기 저장은 반대로 DB→_workspace dual-write로 흐른다.

## 2026-07-18 §3.5·§3.6·§3.7 개선본 이관 (ssenbai_학습자료)

사용자 개선 마크다운(3.5.md·3.6.md·3.7.md)을 conversion-spec(2026-07-18 리더 배포)대로 sections[4..6] flow로 전면 재저작. sections[0..3]은 무변경. 기존 index.json 엔트리는 보존(새 flow가 참조하지 않는 hessian-curvature-states·jacobian-sensitivity-table·secant-to-tangent-states·backprop-relay-states는 자동 미노출).

### 섹션별 콘텐츠 축 (①~⑤)
- **§3.5 jacobian-and-hessian (38블록·소제목 8·viz 3·code 1·정리 2)**: ①gradient→Jacobian→Hessian 확장 서사 ②훅(역전파의 Jacobian 곱·곡률 옵티마이저)+HVP/K-FAC/Shampoo 실무 ③1-기반 수학 첨자 $J_{12}$ ↔ 0-기반 `J[0,1]` 차이를 본문에서 명시(md 원문 유지) ④f:R²→R² Jacobian 손채움 + `J @ dx` 1차 근사 코드 ⑤"전체 Hessian을 만들지 않는다" 실무 소제목.
- **§3.6 gradient-check (33블록·소제목 8·viz 3·code 1·정리 2)**: ①수치 미분=검산 절차 ②훅(커스텀 레이어 backward 검증)+검산 시 랜덤성/dropout 끄기 실무 ③극한(수학의 언어) ↔ 유한 h(코드의 언어) 소제목이 축③ 그 자체 ④f(x,y)=x²y 전방차분 검산 코드 ⑤"학습기가 아니라 검산기" 역할 분리.
- **§3.7 ai-link-backpropagation (38블록·소제목 9·viz 4·code 1·정리 2)**: ①역전파=민감도의 역방향 릴레이 ②훅(LLM 포함 전 모델 학습)+`loss.backward()`/`optimizer.step()` 실무 ③생략(새 표기 없음 — 수식↔코드 대응은 code 블록 explanation이 담당) ④h=w1x, y=w2h 손 역전파 코드 ⑤학습 루프 4박자.
- 학습목표: 3.6·3.7 md는 산문형이라 스펙 형식(`**학습목표**\n\n- ...`)에 맞춰 문장 단위 리스트로 변환(내용 무손실). 3.5는 md 리스트 그대로.

### viz 설계 기록 (§4.0: 난점→표현→상태) — 10개 전부 신규 렌더
| viz | 난점 | 표현 선택 | 상태 |
|---|---|---|---|
| jacobian-fill-states | 행/열 역할 뒤바꿈 혼동 | 2×2 기호 격자 + "행 훑기" 화살표(계산 구조, §4.1) | y0행/y1행/완성 3 |
| jacobian-chain-shapes-states | J_fJ_g 곱 순서·shape 암기 | 체인 x(4)→z(3)→y(2) + 격자 3개, 안쪽 p=3 주황 괄호 | step-g/step-f/combined 3 |
| hessian-surfaces-states | 곡률 부호↔공간 모양 | 3D 곡면(공통 카메라·축) + x/y 단면 곡선 + 실제 고유값 ±2 | bowl/dome/saddle 3 |
| secant-h-shrink-states | "조금 밀어 본다"→기울기 비교 연결 | f=x², x=1, 할선(2+h) vs 접선(2.00) — 기울기 해석적 3.00/2.20/2.05 | h=1.0/0.2/0.05 3 |
| fd-error-ushape-states | "h는 작을수록 좋다" 오해 | float64 실측 로그-로그 U곡선(전방차분, x=2) — 최저 h=1e-8·오차 2.4e-8 실측 | big-h/small-h/full 3 |
| gradcheck-vs-backprop | gradient check=학습 알고리즘 오해 | 좌: f(x)·f(x+h) 검사 루프 / 우: 층 스택+역방향 1회 화살표 | 정적 1 |
| forward-backward-flow-states | 값 흐름 vs gradient 흐름 방향 혼동 | 체인+파라미터 박스, 파랑 정방향/주황 역방향+∂L/∂w 하강 | forward/backward 2 |
| backprop-graph-steps-states | 연쇄법칙 항↔그래프 화살표 대응 | 계산 그래프(x=1,w1=2,w2=3 — 본문·코드와 동일 수치) 단계별 태그 | 4 |
| backprop-one-pass-states | "파라미터마다 따로 민다" 오해 | 세로 층 스택 + 좌측 저장값 h_i + 우측 ∂L/∂w_i 동시 점등 | 3 |
| training-loop-cycle | 앞 절 개념의 루프 내 위치 정리 | 4상자 시계방향 순환 + 키워드(function/loss/chain rule/gradient descent) | 정적 1 |

- **기존 viz 미재사용 사유**: hessian-curvature-states — 커밋 프레임이 2D 단면 곡선(고유값 미표시)으로 md 메모(3D 곡면+eigenvalue signs)와 불일치(index alt는 3D를 서술 — 프로버넌스 불일치 발견). secant-to-tangent-states — 커밋 프레임 h=1.2/0.6/0.15로 index(h=1.5)와도, md 메모(h=1.0/0.2/0.05)와도 불일치 + 구 디자인. backprop-relay-states — 파라미터 노드 없음(md 메모는 w2·w1로 내려가는 gradient 요구), 소스가 레거시 ch3-b.py. jacobian-sensitivity-table — md 메모는 기호 ∂y_i/∂x_j를 하나씩 채우는 3프레임(구체값 2프레임과 다름). "애매하면 새로 만든다" 원칙 적용, 4종 모두 index에 보존.
- **렌더 검수**: 27프레임 전부 Read로 육안 확인. 수정 이력 — jacobian-fill(제목·열라벨 겹침, 훑기 화살표가 수식 관통 → 셀 하단으로), jacobian-chain(상하 여백·p=3 rows 라벨 겹침·J_fJ_g 커닝), fd-error(제목/부제 겹침·best here 주석 위치), gradcheck(loss 박스가 부제 침범 → 스택 하향, f(x−h)→f(x)로 교체 — md가 전방차분만 도입하므로 중앙차분 요소 제거), backprop-graph(값 텍스트와 grad 태그 겹침 → 값을 노드 안으로), 상태 간 프레임 크기 불일치 2건(jacobian-fill·backprop-one-pass → 고정 캔버스 1280×720 저장으로 교정, backprop-one-pass 우측 곱셈 주석은 하단 캡션으로 이동). 프레임 내 한글 0건 확인.

### code static_output 재검증
- §3.5 `J @ dx`(f(x)=[5. 6.] / J shape=(2, 2) / [[4. 1.],[3. 6.]] / [ 0.02 -0.09] / [ 0.0201 -0.0906]) — 실행 일치 PASS
- §3.6 전방차분(formula [12.  4.] / numeric [12.00003  4.     ] / max diff 3.0000081094883058e-05) — 실행 일치 PASS
- §3.7 손 역전파(forward h=2.0, y=6.0 / backward grad_w1=3.0, grad_w2=2.0) — 실행 일치 PASS
- 검증 스크립트로 3블록 모두 문자 단위 대조(자동), md의 "정적 출력"과도 전부 동일(불일치 0건).

### md 원문과 달리한 점
- 훅을 첫 블록으로 이동(3.5 md는 학습목표가 훅보다 앞 — 스펙 §2.1·2 순서 우선), 3.6·3.7 학습목표 산문→리스트 변환.
- 대표 공식 이동: 3.5 J·H 정의, 3.6 전방차분 근사식, 3.7 ∂y/∂w1 연쇄식 → formula 블록(text에서 display 제거). 극한 정의·합성 shape 검산 등 나머지 display는 text 유지.
- 3.6 md의 "이 절을 마치면 ... 설명할 수 있습니다" 산문 목표를 4개 불릿으로 분해. 3.5 viz①은 md 메모의 "하나씩 채워지는 과정"을 셀 4프레임이 아닌 행 단위 3프레임으로 구성(메모의 3프레임 제약 + 행=gradient 메시지 강화).
- fd-error 곡선의 실측 최저점(h=1e-8)이 본문 권장 범위(1e-4~1e-6)와 다른 값이라, visual body_md에서 "이 예제의 최저점"과 "실무 통용 범위"를 구분해 정직하게 서술.
- citations는 기존 값 유지(3.5 Petersen2012·Pearlmutter1994·Nocedal2006, 3.6 Nocedal2006, 3.7 Rumelhart1986-backprop·Baydin2018 — 새 본문 내용과 어긋남 없음).

## 2026-07-19 학습목표 블록 폐지 + 훅 TL;DR 도입 (전 챕터 1~11)

사용자 결정. (1) 3.5~11장에 있던 `**학습목표**` 블록 51개를 전량 제거하고, (2) 전 챕터 67개 섹션의 훅 첫 블록 맨 위에 `> **TL;DR** — {결론 1~2문장}` 줄을 추가했다. TL;DR은 예고형("무엇을 배웁니다")이 아니라 결론형("이것은 결국 ~이다")으로, 각 절 마무리 단락의 결론과 일관되게 저작한다. 표준은 math-track.md §2b에 반영(훅 순서 TL;DR → 왜 배우나요 → AI 어디에, 학습목표 블록 폐지 명시).

**편집기 동시 편집 충돌(중요 기록)**: 작업 중 이 레슨 파일이 두 차례 되돌아갔다. 원인은 실행 중인 앱의 콘텐츠 편집기 세션 — 편집기 저장이 DB→`_workspace` dual-write를 수행하는데, 그 탭이 들고 있던 클라이언트 상태가 파일 수정 이전 판이라 작업분을 덮어썼다(DB `lessons.updated_by`에 사용자 UUID + 시드 이후 시각으로 확인). 최종 처리는 덮어쓰기가 아니라 **병합**: 편집기 판에만 있던 사용자 수동 편집 2건(§3.5 소제목 "작은 함수의 네 편미분 채우기" → "Jacobian 예시를 통해 이해하기", 같은 절 numpy code 블록 삭제)을 보존한 위에 TL;DR 추가·학습목표 제거만 적용했다. 파일 저작과 편집기 세션을 동시에 열지 말 것.

## 2026-07-19 "스스로 확인하기" 섹션 폐지

사용자 결정. 개선본 이관 때 md에서 따라온 `### 스스로 확인하기`(자가 점검 질문 목록)를 전 섹션에서 제거했다. 소제목 블록 + 질문 목록 블록 + 앞선 구분선을 함께 지워 구분선 중복 없이 [본문 → 흔한 오해 → 마무리] 리듬을 유지한다. 개념 본문은 읽기 흐름 중심으로 두고, 확인 문항은 별도 assessment(문항 뱅크) 소관으로 분리한다는 방침.

## 2026-07-31 챕터 3 개선·3D 공간 기준 보강

- 7개 절을 선채점해 활성화 함수 색·사용처 과장과 기본 GD 식의 optimizer 일반화를 교정하고, 나머지 PASS 본문은 보존했습니다.
- 노출 시각자료 21개를 자체완결 HTML로 이관했습니다. 2D 좌표·오차 플롯은 matplotlib→토큰 SVG, 계산 흐름은 직접 저작, 실제 공간 개념 4개는 3D 경로를 사용했습니다.
- 사용자 결정에 따라 3D 자료에 고정 좌표축·1단위 눈금·wire mesh·바닥 등고선·높이/절단/접평면 기준을 넣고 상태 간 카메라·축 범위를 고정했습니다. Chrome 180상태 검증과 `critic-round2.md`에서 최종 PASS했습니다.
- 제품 경로 재검증에서 Plotly의 `eval(atob(...))` 실행이 레슨 iframe CSP에 차단되어 3D 영역이 비는 회귀를 발견했습니다. CSP를 완화하지 않고 4개 자산을 matplotlib mplot3d→토큰 SVG로 교체했으며, 동일한 공간 기준과 2/2/2/3 이산 상태를 유지했습니다. 재시드 뒤 `localhost:3001`과 360px에서 실제 렌더·무가로넘침을 확인했고, Plotly/eval/atob는 0건입니다.
- 후속 독립 검증 R3~R5에서 접평면 자료의 전체→국소 상태 의미와 접근성 문구를 다시 게이팅했습니다. 전체 상태에는 회색 곡면과 파란 접평면을 함께 보이고, 확대 상태는 같은 카메라 방향에서 접점 주변 국소 축으로 실제 확대합니다. 화면낭독용 설명도 이 축 전환과 일치시키고 `critic-round5.md`에서 최종 PASS했습니다.

## 2026-07-31 true-3D 360° 보기 추가

- `tangent-plane-3d`, `derivative-zero-minimum`, `partial-slice-3d`, `hessian-surfaces-states`에 우상단 재생·정지 버튼을 추가했습니다. 선택한 상태만 8초 동안 360° 한 바퀴 회전하고 자동으로 정지하며, 상태 전환은 회전을 취소하고 해당 정적 판단 화면으로 돌아갑니다.
- 자동재생은 없고 명시적 재생은 `prefers-reduced-motion`에서도 작동합니다. 정적 matplotlib SVG의 좌표축·격자·곡면·접평면·절단면·단면 및 2/2/2/3 상태는 그대로 보존했습니다.
- 360px와 desktop에서 네 자산의 회전·정지·자동 종료·overflow·결정론·mathcheck를 독립 재검증했고 `critic-round7.md`가 PASS했습니다.

## 2026-07-31 true-3D 단일 장면·통합 제어 최종 개정

- `tangent-plane-3d`, `derivative-zero-minimum`, `partial-slice-3d`, `hessian-surfaces-states`의 정적 matplotlib 화면과 별도 회전 장면을 교체하던 구조를 폐기했습니다. 최초 화면부터 재생·일시정지·종료까지 같은 `#rotation-stage` SVG와 같은 축·viewBox·노드 집합을 유지하고 좌표만 다시 투영합니다.
- 제어는 우상단의 단일 `▶/Ⅱ` Play/Pause 토글과 인접한 `↻` Reset 두 버튼으로 통일했습니다. 20초 유한 360° 회전, 현재 각도 pause, 이어서 resume, reset·상태 변경·자연 종료 시 최초 각도와 정지 상태 복귀를 공통 계약으로 적용했습니다.
- 바닥 격자·등고선·좌표축·1단위 눈금·곡면 wire mesh와 접평면·절단면·곡률 단면은 재생 중에도 같은 장면에 남습니다. 이미지·프레임·축·높이를 바꾸는 경로는 없습니다.
- 독립 검증 R8에서 제품 iframe `772×640` 대비 문서 높이 701px로 story/note가 밀리는 결함을 발견했습니다. SVG 비율은 유지한 채 표시 폭 상한과 하단 여백만 조정해, R9에서 772×640·360×640 전 9상태의 정지·회전·reset 모두 overflow 0과 설명 완전 노출로 PASS했습니다.

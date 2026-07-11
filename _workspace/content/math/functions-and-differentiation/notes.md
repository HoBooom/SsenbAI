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

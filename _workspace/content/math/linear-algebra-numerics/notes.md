# 저작 노트 — math.linear-algebra-numerics (개념 전용 레슨)

- **개념 전용 레슨**(content-schema §3): 수학 트랙이므로 notebook.json·블록 셀·binds_cells를 저작하지 않음 — concept.json 단독 완결. 섹션 6개는 curriculum.json의 sub_topics를 골격 그대로 승격(id 케밥, title 동일 순서).
- **본문 설계**: [MVP] 단일 `body` = 비유 주도(여러 저울 계량=행렬곱, 그림자=rank, 도장 찍기=broadcasting, 트럭 저울 위의 동전=흡수, 가위 두 날=condition number) + AI 연결/사용 맥락 + 기하학적 기억 포인트. master의 전공·석사 깊이 유도는 학습자 화면에서 제외하고 citations/media 메타데이터만 보존.
- **수치 예제 재계산 검증 완료**(생성 스크립트 verify()에서 순수 파이썬으로 전부 재계산·assert): AB=[[19,22],[43,50]]·BA 비가환·전치 항등식, 2×2 역행렬 [[1,-1],[-1,2]], rank-1 충돌 예제 B(1,0)=B(0,0.5)=(1,2), 3×3 det=0, broadcasting 두 표, LSE(1000,1001,1002)=1002.4076·softmax(0.0900,0.2447,0.6652), κ₂≈4.0×10⁴·실측 증폭 ≈2.8×10⁴(상한 이내), 해 점프 (1,1)→(0,2).
- **검수 포인트**: (1) KaTeX 렌더 확인 — pmatrix·underbrace·overline 포함, (2) 5·6섹션의 AI 연결 서술(preconditioning 해석, im2col, bf16/fp16 비트 구성)이 L1 독자에게 과하지 않은지 톤 확인, (3) citations 키(Strang2016/Higham2002/Hu2022/Harris2020/Goldberg1991/Micikevicius2018/Trefethen1997/Vaswani2017)는 전역 서지 레지스트리 확정 시 키 정합 필요.
- 분량: 단일 `body.body_md` 기준으로 섹션별 약 1.5k~2.0k자. 기존 easy/master 토글은 제거.

## 정리 카드 + 예시 코드 (2026-07-06 추가, §3.1)
- 6개 섹션 중 **5개**(matmul-transpose·rank-inverse·broadcasting·floating-point-stability·condition-number)에 `summary`(한줄정리+대표공식+본문 등장 기호만) + `code_illustration`(numpy 읽기 전용) 추가. 정직하게 공식/소규모 numpy로 환원되는 개념이라 붙임.
- **ai-tensor-gpu는 의도적으로 미부착**: 'AI 연결' 종합/개관 섹션이라 한 줄 공식·소규모 코드로 억지 환원 불가(§2c 저작 판단 — 억지 코드화 금지). summary도 생략.
- `summary.media`는 기존 viz 재사용만: matmul-stepper/broadcasting-viz/condition-number. rank·floating-point는 대응 viz가 없어 media 생략(신규 viz 미제작 — 억지 금지). 신규 .html 없음 → assets.ts/index.json 무변경.
- **static_output 검증**: 5개 code 모두 numpy 2.2.6으로 실제 실행, 저장된 문자열과 stdout **바이트 동일** 확인(round-trip exec). 배열 포맷·부동소수 표기(0.30000000000000004, 1002.4076059644444, cond=40002.000074915224, sum=0.9999999999999999)까지 실제 출력 그대로. floating-point 셀은 inf/RuntimeWarning 라인을 stdout에 남기지 않도록 exp 오버플로는 주석으로만 설명하고 안정화 결과만 print.
- additive only: 기존 depth/media/title/id 무변경, content_version=1·status=in_review 유지(발행 아님). 프론트 미러 바이트 동일 복사 완료.

## §2~§6 flow 재저작 (2026-07-07, 신규 math 표준 — §1 matmul-transpose에 이어 챕터 전체 완료)

레거시 정리 카드(summary+narrative+code_illustration, §3.1)·단일 body_md를 전부 `body.flow` [시각→설명] 교차 블록으로 이관. 5개 섹션 모두 flow 전환 완료(챕터 6/6).

### §2 rank-inverse — flow 8블록 [대체됨: 2026-07-16 최신 기록 참조]
콘텐츠 축: ①그림자/믹서기·종이접기 비유 ②LoRA(Hu2022) 저랭크 근사+표현 붕괴 경고 ③**수학 $A^{-1}$ ↔ 코드 `np.linalg.inv` 존재하나 실무는 `np.linalg.solve`**(수치 안정성) ④rank/rank-deficient 재현 코드 ⑤선형계·LoRA·표현 진단. **frames `rank-collapse-states`**(2상태: full-rank/rank-deficient) — B=[[1,2],[2,4]]가 서로 다른 두 입력을 같은 출력(1,2)로 뭉개는 것을 시각화. narrative의 how_md(2×2 역행렬 유도)는 리서치 깊이로 배제.

### §3 broadcasting — flow 7블록
콘텐츠 축: ①도장 찍기 비유 ②bias 더하기·정규화 ③**핵심: 고전 선형대수엔 broadcasting 개념 자체가 없음 — numpy 등 배열 언어의 코드 편의 문법**(수학은 모양 같을 때만 덧셈 정의) ④X+v 성공 vs shape 불일치 ValueError ⑤bias/정규화 실무 코드. **frames `broadcast-stamp-states`**(3상태: vector/stamp/result) — 작은 벡터가 큰 배열에 복제되는 과정.

### §4 floating-point-stability — flow 9블록
콘텐츠 축: ①이진 유한 표현 근사 ②softmax/CE/attention의 exp·log ③**수학 ℝ 무한정밀·엄밀 등호 vs 코드 float64 근사 — `==` 대신 `np.isclose`** ④0.1+0.2/큰수+작은수/상쇄(전부 안전, 실행) ⑤LSE 안정화+log1p(안정 경로만 실행, math-track §2 "위험은 서술>시연" 준수 — e^1000 오버플로는 서술만). **frames `precision-loss-states`**(2상태: dense-small/sparse-large) — 눈금 간격이 수 크기에 비례해 벌어지는 것을 시각화.

### §5 condition-number — flow 7블록
콘텐츠 축: ①가위 두 날 비유, 4절 부동소수점 오차와 연결 ②학습률·손실 지형·정규화/BN 예고 ③**수학 $\kappa(A)$ ↔ 코드 `np.linalg.cond(A)`** ④거의 평행한 연립방정식 우변 0.0001 변화 → 해 (1,1)→(0,2) 점프 재현(cond≈40002) ⑤Ridge/L2·weight decay. **frames `condition-number-sensitivity`**(3상태: original/perturbed/overlay) — 직선은 거의 안 움직이는데 교점만 크게 튀는 것을 좌측 실제축척+우측 확대창으로 대비.

### §6 ai-tensor-gpu — flow 6블록 (종합 섹션)
콘텐츠 축 ①②(챕터 통합 조망+GPU 병렬성) 중심, ③생략(새 표기 없음), ④Y=σ(XW₁)W₂ 코드 시연(x@W1→ReLU→@W2, 순수 곱셈 연쇄가 아닌 비선형 포함 정직 시연), ⑤배치처리·mixed-precision. **시각자료 미부착**(math-track §6 원칙 — 이 섹션이 그 선례). visual 0개 warning은 의도된 것.

### 레거시 정리
- 기존 3개 HTML viz(matmul-stepper·broadcasting-viz·condition-number)는 flow에서 참조 해제 — index.json에 유예 보존(§8-15-1 warning 대상, 학습자 화면 미노출).
- static_output 8개 code 블록 전부 실제 python3 실행 결과와 바이트 일치 확인.
- 프론트 미러(`frontend/src/content/math/linear-algebra-numerics/`) 동기화는 sync-viz-assets.py + concept.json 복사로 완료 예정.

## 가독성 리듬 표준 확산 적용 (2026-07-09, math-track §2b)

챕터1(data-representation) 파일럿에서 확정한 가독성 리듬 표준(도입 훅 콜아웃·`### 소제목` 독립 블록 분할·`> **한 줄 정리**` 콜아웃·비유 1개 원칙·볼드 무색화)을 6개 섹션 전체에 확산. **visual/formula/code 자산 블록은 전 필드 바이트 보존**(스크립트가 원본 dict를 참조 재사용 → before/after 지문 6/6 일치 검증), text(산문) 블록만 재구성.

- **§1 matmul-transpose** (9→17블록): 훅 O, 소제목 5(행렬곱/왜 엔진/전치/표기/실무), 정리 2, 비유 1(저울 — 1:1 대응·착지 명시로 압축). 전치 도입의 '성적표 돌려보기'는 직접 예시로 재서술(비유 아님). 실무 소제목 중복 볼드 리드 제거.
- **§2 rank-inverse** (8→16블록): 훅 O, 소제목 5(되돌리기/역행렬/AI·LoRA/표기/실무), 정리 2, 비유 1(그림자 — 물체=입력공간·그림자=출력·두께=정보 1:1). 기존 이중 비유 정리: 믹서기·종이접기 삭제, '변환 취소 버튼' → 직접 정의($AA^{-1}=I$)로 대체. **[대체됨: 2026-07-16 최신 기록 참조]**
- **§3 broadcasting** (7→15블록): 훅 O, 소제목 4(더해지는 이유/코드만의 규칙/끝축 규칙/딥러닝 활용), 정리 2, 비유 1(도장 — 도장=작은배열·각 행=큰배열 각 행 1:1). block3(수학엔 없음+규칙)을 두 소제목 단위로 분할.
- **§4 floating-point-stability** (9→17블록): 훅 O, 소제목 5(근사값/큰수 옆 작은수/등호 vs ==/AI 함정/계산순서), 정리 2, 비유 0(과학적 표기법·눈금자는 정의형 설명). visual body_md의 '트럭 저울' 비유는 자산 보존분(불변).
- **§5 condition-number** (7→14블록): 훅 O, 소제목 4(오차 증폭/부동소수점 연결/표기/정규화 실무), 정리 2, 비유 1(가위 두 날 — 두 날=두 직선·벌어진 각=교차각 1:1, 압축). 실무 블록의 가위 콜백은 동일 비유 재참조.
- **§6 ai-tensor-gpu** (6→12블록, 종합 섹션): 훅 O, 소제목 4(행렬곱 기계/왜 GPU/조각 정리/한 문장), 정리 1(종합 섹션 남발 금지 준수), 비유 1(CPU·GPU 일꾼 — 키워드 '비유' 미사용). 마무리 엔진 recap은 1행 mnemonic으로 유지.

자체 검증(python3): 블록 타입 시퀀스·훅 6/6·소제목 2~5·정리 2 내외(마지막 1)·산문 블록 내 `###`/`>` 혼입 0건·비유 키워드 ≤1 전부 통과. 자산 지문 before/after 6/6 EXACT. seed.py 미실행(오케스트레이터 일괄).

## 시각화 (2026-07-05 추가)
- `matmul-stepper`(interactive): C 셀을 한 칸씩 열며 A 행·B 열 하이라이트 + 내적 전개식(1×7+2×9+3×11=58) 표시. 행렬곱을 JS로 실계산, 마지막 스텝에서 "안쪽 3 소거, 바깥 (2,2) 잔존" 멘트로 shape 규칙 연결.
- `broadcasting-viz`(plot, 정적 3단계): (3,1)+(1,4) — 원래 모양 → 점선 유령 셀로 가상 복사 → (3,4) 결과. 본문 "도장 찍기" 비유와 정합, 결과값은 broadcastAdd로 실계산.
- `condition-number`(interactive): 단위원 위 120개 점을 A에 실제 통과시켜 타원을 그림. κ=σmax/σmin은 AᵀA 고유값으로 실계산, 특이 시 κ=∞ 표기. 본문 "가위 두 날" 비유(열이 평행해지면 κ 폭발)를 슬라이더로 재현 가능.

## §1 matmul-transpose — flow 신규 표준 재저작 (2026-07-07, math-track.md §2·§3·§6)
- **대상 한정**: sections[0](matmul-transpose)만 [시각→설명] `body.flow`로 전면 재저작. 나머지 5개 섹션은 무변경(빌드 스크립트가 로드 직후 sections 딥카피 → 교체 후 `before[i]==after[i]` (i≥1) assert 통과, json round-trip은 문자열 내용 보존). ※ `git diff HEAD`가 전체 섹션을 변경으로 표시하는 것은 HEAD가 구 `depth`(easy/master) 스키마 시점의 stale 커밋이기 때문(작업 시작 시점 워킹트리는 이미 summary/narrative 리워크 상태로 uncommitted). 올바른 기준선(작업 시작 워킹트리) 대비로는 sections[0]만 변경.
- **flow 9블록 구성**(타입 순서): text(도입·저울 비유) → visual(matmul-structure-frames) → formula(C_ij=Σ) → text(AI 연결: 선형층 XW·attention QK^T) → text(전치 도입·성립조건·(AB)^T 예고) → formula((AB)^T=B^T A^T) → text(③ 표기 차이) → code(numpy 시연) → text(⑤ 실무). [시각→설명] 리듬: text-visual-formula로 도입, 이후 개념 전개. text 연속은 4·5블록(AI연결→전치) 한 곳뿐이며 각 1~2문단으로 글 벽 회피.
- **콘텐츠 축 적용 현황**: ①개념=블록1(저울 비유)+블록2(구조 시각). ②AI연결=블록4(선형층 XW+b·배치)+블록5(attention K^T). ③수학 vs 코드 표기=블록7 전담(× / ⋅ ↔ `@`, `*`는 성분곱 함정, ^T ↔ `.T`, 1-기반 $C_{11}$ ↔ 0-기반 `C[0,0]`). ④코드 시연=블록8(A@B, (A@B).T, B.T@A.T). ⑤실무=블록9(배치 처리·임베딩 조회·shape 맞추기). **생략 축 없음** — 전치라는 2번째 개념까지 포함해 5축 모두 자연 배치.
- **frames 상태 설계 의도**(matmul-structure-frames, 3상태): 결과 성분 하나 → 행 하나 → 전체로 **줌아웃하며 커지는 눈**을 재현. `one-cell`(행×열 내적 1×5+2×7=19, 가로·세로 안내 띠 교차점이 C[1,1]) → `one-row`(A 1행을 B 전체 열에 훑어 C 1행 (19,22)) → `full`(2행까지 훑어 C=[[19,22],[43,50]] 완성). 상태 전환 자체가 학습 포인트(내적→행 단위→전체 구조)라 다중 상태 정당. default_state=one-cell(가장 작은 단위부터). 미완성 C 칸은 `?`로 표시해 "아직 안 채워짐"을 시각화.
- **frames 렌더**: `src/matmul-structure-frames.py`(matplotlib, gd-lr-frames.py 팔레트·구조 준수 — CANVAS #fff/INK #1d1d1f/PRIMARY #0066cc/MUTED #86868b, 단일 블루). 실제 A=[[1,2],[3,4]]·B=[[5,6],[7,8]]·C=A@B 값으로 그림. **프레임 내 한글 0**(숫자·기호·영문만: $C_{11}$, row 1 of A, C=AB 등 mathtext). 3× .webp 렌더 확인(733×574, VP8), 육안 확인 완료. index.json에 type:"frames" 엔트리 등록(default_state·aspect_ratio 16:9·source·states[].{id,label,alt}). 기존 3개 html 엔트리(matmul-stepper 포함) 보존.
- **레거시 이관 매핑**(math-track.md §6 준수): `summary.one_liner`/`narrative.what_md`→블록1 도입 첫 문단. `summary.formulas[행렬곱]`→블록3 formula(katex·note·plain·vars 이관). `summary.formulas[곱의 전치]`→블록6 formula. `narrative.why_md`(어원)→직관 재료로 유지하되 리서치성이라 축약(선형변환 합성 유도·어원 상세는 §1 깊이 기준상 삭제). `narrative.when_md`→블록9 실무 축. `narrative.how_md`((AB)^T 성분 추적 증명)→**삭제**(리서치 깊이·증명 전개 배제, §1 기준). `code_illustration`→블록8 code(필드 동일, static_output 동일). `body.body_md`·`body.media`(matmul-stepper 참조)→제거. **matmul-stepper(interactive html)는 flow에서 참조 해제**(index.json 엔트리는 레거시 유예로 보존, bound_section 유지). summary/code_illustration 키 섹션에서 제거 → §8-13-1 flow-레거시 배타 게이트 통과.
- **static_output 실행 검증**: 블록8 code를 python3(numpy)로 실제 실행 → stdout이 저장 static_output과 **바이트 동일**(round-trip). 값: `[[19 22]\n [43 50]]` / `[[19 43]\n [22 50]]`(×2). (A@B).T == B.T@A.T 확인으로 (AB)^T=B^T A^T 규칙 시연.
- **자체 검증 결과**: (a) concept.json 파싱 OK(6섹션), (b) code 실행→static_output EXACT MATCH, (c) frames 3파일 실재·.webp(VP8), (d) sections[0]에 summary/code_illustration/body_md/media 잔존 없음(body keys={katex,citations,flow}), (e) sections 1~5 딥카피 동일성 assert 통과.

### 2026-07-09 시각자료 새 디자인 재생성 + §6 채움
기존 5개(matmul-structure·rank-collapse·broadcast-stamp·precision-loss·condition-number) 새 디자인 스펙(각진·정사각·고대비·프레임 내 한글 없음·수학정확)으로 재렌더, 상태 구조 유지. 신규 2개: transpose-flip(§1 전치, 2개째), matmul-engine-states(§6 ai-tensor-gpu — 기존 viz 없던 섹션에 "한 층=행렬곱 / GPU 병렬" 2상태). 소스 src/ch2-a.py·ch2-b.py. 레거시 HTML(matmul-stepper·broadcasting-viz·condition-number) 미배치. in-page 6섹션 렌더 검증 통과.

### 2026-07-16 §5 condition-number 시각자료 재설계(교차 장면 가시화)
- **문제**: 기존 프레임(ch2-b.py 간이 구현)은 기울기 1.0/1.12 두 직선의 교점이 (−5, −4.7)로 **캔버스 밖** — 교차·교점 이동이 화면에 전혀 안 보였고, 본문 수치(x+y=2 / x+1.0001y=2.0001→2.0002, 해 (1,1)→(0,2))와도 불일치. 캡션은 확대창·화살표 등 미구현 요소를 서술(렌더-설명 괴리). 사용자 지적으로 재설계.
- **설계(설계-우선)**: 기울기 차 1e-4는 어떤 등축척에서도 안 보임 → 2패널. 왼쪽=실제 축척(두 직선이 한 몸으로 겹침 + 교점 도트만 (1,1)→(0,2) 점프, overlay 화살표, perturbed는 이전 자리 유령 점). 오른쪽=확대창: 첫 직선과의 세로 편차 ×10⁴(선형 재척도라 수학정확, 교차 x 보존) — line 1은 수평선, line 2는 또렷한 사선이 되어 **실제 교차와 교차점 이동(x=1→x=0)이 보임**.
- **렌더**: `src/condition-number-sensitivity.py` 전면 재작성(vizstyle 팔레트·프레임 내 한글 0·3상태 공통 캔버스 고정). np.linalg.solve로 좌표 assert(가짜 데이터 아님), cond(A)=40002. ch2-b.py의 중복 cond() 제거(전용 스크립트가 유일 렌더러 — 프로버넌스 단일화).
- **캡션·설명**: visual 블록 body_md를 실제 렌더와 1:1로 재저작(패널 2개 안내·버튼 순서·유령 점·κ≈40,000), index.json alt 3종 갱신. concept.json 캡션 "실제 교차 장면은 오른쪽 확대창에서" 추가.
- **검증**: 프레임 3종 육안 확인, sync-viz-assets(공개 경로 200), seed 재실행(roundtrip deep-diff=0), 프론트 mock 픽스처 concept.json 동기화(스테일 — 사용자 UI 편집분 포함), tsc 통과, /lessons/math.linear-algebra-numerics/s/5 200.

### 2026-07-16 §5 condition-number 시각자료 2차 개편(3상태→2상태, 확대창 제거)
- **사용자 확정 구조**: ① `solution-jump` — 실제 좌표계 한 화면(세 직선이 한 줄로 겹침 + 원래 해 (1,1) 파란 점 + 변경 후 해 (0,2) 주황 점 + 화살표 — "직선은 거의 그대로인데 교점은 크게 이동"), ② `input-vs-output` — 같은 눈금 위 크기 비교(입력 변화 0.0001 = 보이지 않는 눈금 vs 해의 이동 √2≈1.41 = 화면 가로지르는 화살표, ×14,000 증폭 표기). 직전 개편의 세로 편차 ×10⁴ 확대창 패널은 제거(사용자 — 핵심 메시지에 불필요).
- **렌더**: 전용 스크립트 재작성, 두 상태 공통 캔버스 3:2(840×567 동일 — aspect equal 통일로 상태 전환 시 크기 고정). ×14,000 = |Δx|/|Δb| = 1.4142/0.0001 실측(κ=40,002는 상한으로 본문에서 구분 서술).
- **설명**: visual 블록 body_md 2버튼 구조로 재저작(겹침=조건수 큰 문제의 얼굴 → 크기 비교=증폭 배율 체감 → κ 연결), 캡션 갱신, index.json 2상태·라벨·alt·default_state·aspect_ratio 3:2 갱신.
- **검증**: 프레임 2종 육안·크기 동일 확인, sync(구 3상태 파일 public 정리 — 404 확인), seed(roundtrip deep-diff=0), mock 픽스처 동기화, API 2상태 응답·섹션 페이지 200.

### 2026-07-16 §5 재구성 — 수학 정의 소제목 신설 + 3D 손실 지형 viz + 코드 확인 분리
- **flow 재구성(19→27블록, 사용자 지시)**: ① "### 조건수의 수학적 정의 — 카파 κ" 신설, "부동소수점 오차와 만나면" **앞**에 배치 — 구 "수학 표기 vs 코드 표기" 블록의 수학 절반을 재저작(σmax/σmin 격차·뭉개진 방향과 그림 연결) + 정의 formula 신규(κ(A)=‖A‖‖A⁻¹‖=σmax/σmin, vars·note·plain) ② 상대오차 부등식 formula는 부동소수점 소제목 아래 유지 ③ AI 지그재그 단락(구 블록9 둘째 단락)을 "### AI 연결: 길쭉한 골짜기와 지그재그 하강"으로 독립 ④ 구 "수학 표기 vs 코드 표기"의 코드 절반은 "### 코드로 확인하기"로 분리 재저작(κ↔np.linalg.cond, solve 안내), 코드 블록 유지.
- **신규 3D viz `loss-landscape-conditioning`(2상태, matplotlib 3D)**: AI 단락 바로 아래 배치. `round-bowl`(h=(1,1)·κ=1·η=0.35 — 등고선 동심원, 경로 일직선으로 min 도달) vs `narrow-valley`(h=(0.08,2)·κ=25·η=0.95 — w2 계수 −0.9 부호 교대=지그재그 assert, 벽 사이 튕기며 min 미도달). 경로는 실제 GD 반복 계산(가짜 아님), 바닥 등고선으로 둥긂/길쭉함 대비, 공통 캔버스(bbox None, 1056×792 동일)·동일 시점(elev48/azim−60)·프레임 내 한글 0. 캡션·body_md 2버튼 구조로 저작.
- **검증**: 프레임 육안·public 200, index.json 등록(4:3·renderer matplotlib·source), seed(roundtrip deep-diff=0), mock 픽스처 동기화, API 27블록·viz 2종·소제목 6종 응답, 섹션 페이지 200, tsc 통과.

### 2026-07-16 §5 정의 구간 3D viz 추가 — 단위 공 → 타원체(condition-number-ellipsoid)
- "조건수의 수학적 정의" 소제목 아래(정의 산문과 κ 공식 사이)에 **2상태 3D viz** 삽입(사용자 요청 — 정의도 직관화). `balanced`(σ=(1.4,1.2,1.0), κ=1.4 — 회색 그물 단위 공이 파란 거의-공으로) vs `squashed`(σ=(2.5,1.2,0.1), κ=25 — 종잇장 원반, "almost crushed flat"). σmax 주황·σmin 검정 화살표+수치 라벨, 하단 범례(gray net=입력/blue=A 통과 후).
- **서사 연결**: κ=25는 같은 섹션 loss-landscape viz와 수치 일치, 눌린 방향=본문 '뭉개지는 방향', σmin→0이면 2.2 rank 붕괴로 회귀(body_md에 0.1로 나눠 10배 뻥튀기 산술 포함). 축 정렬 타원체(회전 없음 — 배율만 보이도록).
- **렌더**: matplotlib 3D, 풀블리드 axes+box_aspect zoom 1.35(여백 축소), 공통 캔버스(bbox None 1056×792)·동일 시점(elev20/azim−56)·프레임 내 한글 0.
- **검증**: 프레임 육안·public 200, index 등록, seed(roundtrip deep-diff=0), mock 픽스처 동기화, API 28블록·viz 3종(sensitivity→ellipsoid→loss-landscape 순) 응답, 섹션 페이지 200.

### 2026-07-16 §5 용어 통일 + §6 재저작·CPU/GPU viz 교체
- **§5 용어**: 본문·공식 기호표·viz index의 "조건수" 20+4곳 → "condition number" 통일(사용자 지시 "모두"). 첫 언급 용어 풀이 "condition number(조건수)" 2곳(훅·도입 — 사용자 저작 관례)만 유지.
- **§6 "챕터의 조각들이 제자리를 찾는다" 재저작(사용자 개선안)**: 구 1블록 → 도입 텍스트 + formula(Y=XW+b, note·plain) + 본문 텍스트(배치 처리→broadcasting→rank/LoRA→수치 안정성(fp16/bf16)→LSE·loss scaling, "실무 언어" 마무리). 사용자 딕테이션 보존, 핵심어 볼드·수식 $ 래핑·condition number 표기만 하네스 표준 적용.
- **§6 시각자료 교체**: matmul-engine-states → 신규 `cpu-vs-gpu-painting`(2상태) — 엔비디아 물감총 시연(Mythbusters) 재현: `cpu`(노즐 1개가 픽셀을 래스터 순서로 하나씩, 진행 칸 강조) vs `gpu`(모든 열 위 노즐 동시 발사, 12×10 스마일 픽셀아트 완성). 캡션·body_md 재저작(독립 계산=행렬곱 병렬성 연결). matmul-engine-states는 index 보존(미배치 풀 — 편집기에서 재배치 가능). 공통 캔버스 1056×792(bbox None), 프레임 내 한글 0.
- **검증**: 프레임 육안·크기 동일·public 200, seed(roundtrip deep-diff=0), mock 픽스처 동기화, 섹션 페이지(s/6) 200.

### 2026-07-16 §6 cpu-vs-gpu-painting 2차 — 가운데 정렬 + 스텝 진행형 5상태(사용자 지시)
- 2상태(cpu/gpu) → **5상태 스텝 진행형**: CPU ①7칸 → ②41칸 → ③87칸(버튼을 눌러도 여전히 미완성 — 순차의 한계 체감, 하단 n/120 카운터) / GPU ①총구 정렬(빈 캔버스, 픽셀마다 전담 코어) → ②한 방에 120/120 완성. default=cpu-1.
- **가운데 정렬**: xlim 좌우 대칭(±2.6)으로 격자 중앙 배치, 코어 라벨은 상단 중앙/노즐 옆으로 이동(우측 치우침 제거). 5상태 공통 캔버스 1056×792(bbox 미사용).
- body_md 버튼 순서 안내형 재저작, index 5상태·alt 갱신, 구 cpu/gpu.webp 삭제(public 404 확인). seed roundtrip=0, mock 픽스처 동기화, s/6 200.

### 2026-07-16 §6 cpu-vs-gpu-painting 3차 — 상태 2개 + 이미지 클릭 시퀀스(클릭당 1칸)
- 상태 버튼을 다시 **CPU/GPU 2개**로 줄이고, 진행은 **그림 자체 클릭**으로: CPU = cpu-000..120 **121프레임 시퀀스**(클릭당 정확히 한 칸, 120클릭이면 "finally done"), GPU = gpu-0(총구 정렬)→gpu-1(한 방에 완성) 2프레임. 총 123프레임 1.7MB, 공통 캔버스 1056×792.
- **viz.v1 additive `states[].sequence`** 신설: FrameViewer가 시퀀스 존재 시 이미지를 클릭 버튼화(전진·순환, "그림 클릭 = 다음 단계 · n/N" 칩, 다음 프레임 프리로드, 상태 전환 시 리셋), `frame`=sequence[0] 폴백. content-schema §6.1 additive 서술 + seed 게이트(§8-14 확장: 배열≥2·실재·확장자·sequence[0]==frame) + learner-web-frontend 스킬 동기화.
- body_md "버튼으로 CPU/GPU 선택 → 그림 직접 클릭" 안내로 재저작. tsc 통과, seed roundtrip=0, public 143파일 200, s/6 200. 구 5상태(step) 프레임 삭제.

### 2026-07-16 §6 cpu-vs-gpu-painting 4차 — 2줄 버튼(steps) 구조(사용자 지시: 이미지 클릭 힌트 미인지)
- 이미지 클릭 시퀀스(3차) 철회 → **컨트롤 2줄**: 윗줄 = 각 상태 열 위의 step 버튼(CPU: step 20·21·22 — 한 스텝에 정확히 한 칸 / GPU: 발사 전·발사!), 아랫줄 = CPU/GPU 상태 버튼. step 클릭 = 상태 전환+해당 프레임.
- **스키마 교체**: `states[].sequence`(경로 배열) → `states[].steps`([{id,label,frame,alt?}]) — content-schema §6.1·seed 게이트(§8-14 확장: 배열≥2·id/label·실재·steps[0].frame==frame)·types(VizFrameStep)·learner-web-frontend 스킬 동기화. steps 없는 기존 viz는 종전 단일 세그먼트 컨트롤 그대로(렌더 분기).
- 프레임 5장만 유지(cpu-020/021/022·gpu-0/1, 121장 시퀀스 삭제 — public 404 확인), 렌더 소스 CPU_STEPS=[20,21,22]. body_md "버튼으로 CPU/GPU 선택 → 위 step 버튼 차례로" 재저작. tsc 통과, seed roundtrip=0, API steps 응답, s/6 200.

### 2026-07-16 §2 rank·역행렬 서사 재구성
- **flow 재구성(21블록)**: rank의 독립 방향 정의 → 기존 Manim 3D 프레임의 깊이 소실·입력 겹침 → 되돌리는 기계의 조건 → 단위행렬 $I$와 역행렬 직관 → $B$의 입력 충돌 → $A^{-1}A=I$ 검산 → 행렬식의 넓이 붕괴 의미 → 마지막에 $2\times2$ 역행렬 공식 순서로 개정. 정방행렬에서만 full rank와 보통의 역행렬 존재가 동치임을 명시.
- **AI 연결**: 데이터·임베딩 행렬의 독립 방향, LoRA의 의도한 저랭크 변화량, 표현 붕괴의 의도하지 않은 유효 rank 저하를 구분하고, 낮은 rank는 맥락에 따라 효율 또는 경고라는 기준을 추가. 구 혼합 소제목은 사용자 결정에 따라 `### 코드로 생각하기`로 교체하고 `matrix_rank` → 입력 충돌 → 단위행렬 검산 → `solve` 흐름으로 정리.
- **시각자료 판단**: `rank-collapse-states` 3상태(object→shadow→collapse)를 유지. 학습 난점은 '차원 감소'보다 '서로 다른 입력이 같은 출력으로 겹쳐 복원이 불가능해지는 이유'이므로, 3D 깊이 $z$ 소실 장면을 중심 서사로 배치하고 caption·body_md를 장면과 1:1로 맞춤.
- **독립 검수 교정**: `matrix_rank`의 허용오차 기반 numerical rank와 특이값 분포로 별도 판단하는 effective rank를 구분. 3D 설명은 'rank가 3→2로 변함'이 아니라 '3차원 입력을 받는 바닥 투영의 rank가 2'로 교정. 행렬식은 부호 있는 넓이 배율(절댓값=넓이 배율, 부호=평면 방향 보존·반전), LoRA 변화량은 rank가 최대 $r$, 유효 rank 저하는 표현 붕괴의 신호 중 하나로 범위를 한정.
- **3D 프레임 재검수·재렌더**: 구 843×696 crop과 주황·금색 보조색을 폐기. Manim 소스를 최신 화이트·잉크 `#1d1d1f`·단일 블루 `#0066cc` 팔레트로 교정하고 A=blue/B=ink·S=blue로 구분, 라벨 겹침을 정리. 세 상태 union crop+동일 scale 후 1280×720 WebP로 중앙 패딩하는 재현 가능한 `--postprocess` 경로를 소스에 추가해 index의 `aspect_ratio:16:9`와 일치시킴.
- **검증**: concept.json JSON 파싱·flow 전용 구조·KaTeX 3공식·Python AST·코드 stdout↔static_output 바이트 일치, 3프레임 1280×720·source/index/public 미러 정합, 전체 seed 왕복 `deep-diff=0`, frontend `tsc --noEmit`, 로컬 섹션 페이지 200, 독립 content-reviewer 재심 **PASS**. 사람 최종 검수 준비 상태이며 status는 `in_review` 유지(발행 아님).

## 2026-07-31 챕터 2 개선·시각자료 v3.1 이관

- 6개 절을 선채점해 broadcasting 판본, 실제 부동소수점 소실, 조건수의 상대오차 척도, CPU/GPU 설명을 교정했습니다. 기존 rank 절 본문과 수치 fixture는 보호했습니다.
- 노출 시각자료 9개를 자체완결 HTML로 이관했습니다. 계산 구조는 직접 저작하고 조건수·기하 플롯은 matplotlib→토큰 SVG로 생성했습니다.
- 전치 해설 위치·rank 상태 선노출·조건수 높이·상태 점프를 재검증에서 해소했으며, 최종 `critic-round2.md` PASS입니다.

## 2026-07-31 2.4 +1 직관·rank 3D 회전 후속 개선

- `precision-loss-states`의 주 메시지를 촘촘/성긴 눈금 비교에서 **같은 `+1`의 서로 다른 저장 결과**로 바꿨습니다. 첫 상태는 `3 + 1 → 4`와 `10^16 + 1 → 10^16`을 입력→정확한 후보→float64 저장 순서로 직접 비교하고, ULP=2·ties-to-even은 두 번째 상태의 원인 설명으로 내렸습니다.
- `rank-collapse-states`에는 우상단 재생·정지와 현재 상태의 8초 유한 360° 회전을 추가했습니다. 자동재생은 없고 정지는 현재 각도를 유지하며, 명시적 재생은 `prefers-reduced-motion` 환경에서도 동작합니다.
- 360px 실제 제품 화면, 8초 자동 종료, 상태 전환, 결정론, mathcheck를 재검증했고 `visual-critic-precision-plus1-r2.md`와 `visual-critic-rank-rotation-r1.md`가 PASS했습니다.

## 2026-07-31 2.4 시각자료 숨김·rank 회전 제어 최종 개정

- 사용자 결정에 따라 §2.4의 `precision-loss-states` visual 블록을 본문 flow에서 제거했습니다. 자산과 index 항목은 삭제하지 않고 숨김 후보로 보존했습니다. 화면에는 `3 + 1 → 4`, `10^16 + 1 → 10^16`, ULP=2, 저장 가수 LSB에 따른 ties-to-even 원인을 텍스트로 완결했습니다.
- `rank-collapse-states`는 정지 화면과 재생 화면을 교체하던 구조를 폐기하고, 처음부터 보이는 하나의 SVG 장면의 좌표만 갱신하도록 재작성했습니다. 축·viewBox·장면 노드·높이는 회전 전후 동일합니다.
- 회전 제어는 우상단의 단일 `▶/Ⅱ` 토글과 인접한 `↻` 리셋, 정확히 두 버튼으로 통일했습니다. 회전은 현재 상태를 20초 동안 한 바퀴 돌고 원래 보기에서 정지하며, 일시정지는 현재 각도를 유지하고 이어재생은 그 각도에서 계속됩니다. 상태 전환과 리셋은 최초 각도·정지 상태로 돌아갑니다.
- 독립 검증 R6에서 §2.4의 ties-to-even 인과와 숨긴 그림 인용 잔재를 발견해 교정했고, R7에서 본문·rank 제어 모두 PASS했습니다. 제품 화면에서 §2.4 iframe 0개, rank의 동일 viewBox·동일 노드 수, pause/resume/reset을 다시 확인했습니다.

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

### §2 rank-inverse — flow 8블록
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
- **§2 rank-inverse** (8→16블록): 훅 O, 소제목 5(되돌리기/역행렬/AI·LoRA/표기/실무), 정리 2, 비유 1(그림자 — 물체=입력공간·그림자=출력·두께=정보 1:1). 기존 이중 비유 정리: 믹서기·종이접기 삭제, '변환 취소 버튼' → 직접 정의($AA^{-1}=I$)로 대체.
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

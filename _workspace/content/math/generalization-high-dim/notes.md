# 저작 노트 — math.generalization-high-dim (개념 전용 레슨, 신규)

- **개념 전용 레슨**(content-schema §3): notebook.json·binds_cells 미사용. 섹션 6개는 curriculum.json의 sub_topics를 그대로 승격(id 케밥, title 동일).
- **신규 저작**: 레거시 body_md 없이 처음부터 `body.flow` [시각→설명] 표준으로 저작(math-track.md).
- **수학 트랙 마지막 레슨(11/11)**: §6이 트랙 전체를 마무리하는 성격.

## 6/6 섹션 완료 (2026-07-07)

- **§1 overfitting(7블록)**: 훈련/검증 손실 곡선, "시험 범위만 외운 학생" 비유, 일반화 격차 $\text{gap}=L_{val}-L_{train}$. early stopping. **frames `overfitting-curves-states`**(3상태: curves/sweet-spot/overfit, 차수 1~9 다항식 fit).
- **§2 bias-variance-tradeoff(7블록)**: 오차 분해 $=\text{bias}^2+\text{variance}+\sigma^2$. overfitting=high variance, underfitting=high bias로 §1 재해석. E[·] 기댓값 ↔ 코드 리샘플 측정. **frames `bias-variance-fits-states`**(2상태: high-bias(degree1)/high-variance(degree9), sin(2πx) 리샘플 18벌).
- **§3 regularization-and-normalization(6블록)**: weight decay·dropout=variance 감소(최적화 챕터 재조명) vs batch/layer norm=학습 안정화(트랜스포머 챕터 재조명) — 목적 구분 명시. §2 리샘플 실험 확장(9차 고정, weight decay로 fit variance 0.032→0.004). **frames `regularization-variance-states`**(2상태: no-reg/with-reg).
- **§4 curse-of-dimensionality-and-concentration(8블록)**: 고차원에서 거리 대비 상실·집중 현상, 임베딩 512~4096차원 실무 연결(RAG·ANN). 집중부등식은 이름만(리서치 깊이 배제). **frames `high-dim-concentration-states`**(2상태: low-dim(d=3)/high-dim(d=1000) 코사인 유사도 히스토그램).
- **§5 scaling-law-intuition(9블록)**: 거듭제곱 법칙 $L\approx aN^{-\alpha}$, log-log 축에서 직선. GPT/Chinchilla 크기가 외삽으로 계산됨. `np.polyfit` 지수 복원. **frames `scaling-law-loglog-states`**(2상태: linear-axes/loglog-axes — 같은 데이터, 축 스케일만 다름).
- **§6 ai-link-evaluation-and-deployment(7블록, 종합·트랙 전체 대미)**: 1~5절을 배포 판단 5근거(검증곡선·모델크기·정칙화·임베딩차원·컴퓨팅예산)로 회수. 마지막 문단에서 수학 트랙 11챕터(1~2/3~4/5~6/7~8/9~10/11장) 전체를 관통하는 마무리 문구 배치. 시각자료 미부착(종합 섹션 원칙, §1 시각과 중복 회피).

모든 code 블록 static_output은 실제 python3 실행 결과와 바이트 일치 확인(고정 시드 결정론). 프론트 미러 동기화는 sync-viz-assets.py로 완료 예정.

## 가독성 리듬 표준 확산 적용 (2026-07-09, math-track §2b)

챕터1(data-representation) 사용자 검수 2회로 확정된 가독성 리듬 표준을 전체 6개 섹션에 확산. **visual/formula/code 블록은 바이트 보존**(자산 지문 6/6 MATCH, 코드로 검증), text(산문) 블록만 재구성. 섹션 최상위 필드(id·title·katex·citations) 무변경.

- 각 섹션 첫 블록 = 도입 훅 콜아웃(`왜 배우나요?`/`AI 어디에 쓰이나요?`, emphasis 스팬 라벨) — **6/6**.
- 본문을 `### 소제목` 독립 text 블록으로 분할(개념 중심), 핵심 단위 끝 `> **한 줄 정리**` 독립 콜아웃. 소제목/콜아웃-산문 블록 분리(산문 블록에 `###`/`>` 혼입 0건, 코드로 검증).
- 볼드 무색화(강조색은 훅 라벨의 emphasis 스팬만), 섹션별 도입부 bold 라벨("실무에서는…" 등)은 소제목으로 흡수해 중복 제거.
- 비유 원칙(2026-07-09): 섹션당 1개·정의 선행·1:1 대응 명시·수학 용어 착지.

| 섹션 | 블록수 | 소제목 | 정리 | 비유(1개 이하) | 훅 |
|---|---|---|---|---|---|
| §1 overfitting | 7→15 | 5 | 2 | '시험 범위만 외운 학생'(기출=훈련·새문제=검증 1:1) | O |
| §2 bias-variance-tradeoff | 7→16 | 5 | 2 | 없음('줄다리기'는 단어 수준 관용) | O |
| §3 regularization-and-normalization | 6→14 | 5 | 2 | '고무줄'(0으로 당기는 벌점항=고무줄, λ=당김세기) — '다림질' 은유는 제거하고 평서로 대체 | O |
| §4 curse-of-dimensionality | 8→16 | 5 | 2 | 없음 | O |
| §5 scaling-law-intuition | 9→17 | 5 | 2 | 없음 | O |
| §6 ai-link-eval-and-deployment(종합) | 7→14 | 5 | 1 | 없음 | O |

- §6는 종합 섹션이라 정리 콜아웃 1개(체크리스트)로 남발 억제, 트랙 전체 마무리 문단 유지.
- 콘텐츠 축(①~⑤)은 흐름 속 유지: 훅이 ①②를 압축, 각 섹션 '수학 vs 코드' 소제목이 ③, code 블록이 ④, '실무 —' 소제목이 ⑤.

## 2026-07-18 §1~§6 개선본 이관 (ssenbai_학습자료)

소스: `수학 for 인공지능/11_일반화와_고차원데이터/11.1.md~11.6.md` → sections[0..5] 전면 재저작(id·katex·citations 보존, title은 md `#`에서 절 번호 제거). 신규 flow는 [훅 → 학습목표 → 소제목 단위 전개(구분선 리듬) → 흔한 오해/스스로 확인하기/마무리] 구조.

### 섹션별 콘텐츠 축 ①~⑤

- §1 overfitting(31블록): ①②=훅+도입, ③="손으로 계산하는 작은 예시"(공식↔코드 gap 계산 대응), ④=gap 계산 code, ⑤="실제 AI 사용 장면 — early stopping".
- §2 bias-variance-tradeoff(32블록): ①②=훅+도입(과녁 비유 1개, 화살=예측·중심=참값 1:1 대응 후 수학 용어 착지), ③④="작은 숫자로 직접 나누어 보기" code(E[·]의 손계산↔`mean/var` 대응), ⑤=로그 진단 장면.
- §3 regularization-and-normalization(38블록): ①②=훅+두 장치 구분, ③④=weight decay 손계산 code(Ω↔`np.sum(w**2)`), ⑤="무엇을 조절해야 하나요". dropout·정규화 소제목은 md 그대로 코드 0개 전개(억지 코드화 없음).
- §4 curse-of-dimensionality(32블록): ①②=훅+희박성, ③="작은 코드로 확인하기"($\sum$↔`axis=1` 벡터화 대응 명시), ④=cosine_stats code, ⑤=RAG·ANN 장면.
- §5 scaling-law-intuition(38블록): ①②=훅+경험 법칙, ③="왜 log-log에서 직선"(수학의 로그 취하기↔`np.polyfit` 대응), ④=α 복원 code, ⑤=사전학습·파인튜닝·예산.
- §6 ai-link-evaluation-and-deployment(39블록, 종합): ①②=훅+다섯 질문 프레임, ③④=early stopping 복습 code(gap 공식↔`min(range,key)` 대응), ⑤=배포 체크리스트. 종합 섹션이지만 md 설계대로 시각 3개 유지.

### viz 설계 (난점 → 표현 선택 → 상태 구성)

- `train-val-epoch-states`(3상태, 신규): 난점=두 손실이 "언제부터" 갈라지는지 말로는 모호 → epoch 축 결정론 곡선(공식 기반, 난수 없음)에 구간 강조 3상태(학습 초반 음영/최적 지점 epoch 12·val 0.71/과적합 구간 음영+gap 화살표). 기존 `overfitting-curves-states`는 x축이 '다항식 차수'라 md 메모(epoch 3프레임)와 불일치 → 재사용 불가, 신규.
- `true-trend-vs-memorize`(1상태, 신규): 난점=규칙 학습 vs 잡음 암기의 차이 → 같은 12점 위 실제 추세(회색) vs 실제 polyfit 9차(파랑) 정적 대비. fit은 데이터 범위 안에서만 그려 외삽 폭주로 인한 클리핑 아티팩트 제거.
- `bias-variance-dartboard-states`(3상태, 신규): 난점=편향·분산이 서로 다른 축임 → 과녁+예측 구름(고정 시드, 세 상태 같은 12발 재사용)+평균 X 마커. 라벨-점 겹침은 리더 라인(annotate)으로 해소.
- `bias-variance-ushape-states`(2상태, 신규): 난점=두 항이 반대로 움직여 U자가 생기는 논리 → [두 곡선]→[합의 U자+sweet spot] 누적 2상태, 동일 limits.
- `reg-vs-norm-purpose`(1상태, 신규): 난점=이름 유사한 두 장치의 목적 혼동 → 좌(벌점 흐름 박스도)/우(막대 정규화 전후) 2패널 다이어그램, recenter box 2:1.
- `weight-decay-fit-states`(2상태, 신규): 난점=벌점이 "훈련을 포기하고 검증을 얻는 거래"임 → 같은 표본·같은 9차, λ=0/1.0 릿지 실적합 + train/val MSE 실측표(0.013/0.101 vs 0.070/0.078). md 메모의 "작은 표"를 프레임 우하단 수치로 구현.
- `layer-norm-activation-states`(3상태, 신규): 난점=정규화가 '무엇을' 고르게 하는지 → 8유닛 막대의 [넓게 퍼짐 std 4.83]→[평균 이동 mean 10.0]→[정규화 후 mean 0·std 1.00] 고정 배열 3상태. md 메모는 2.5D였으나 2D 막대가 값 비교에 더 명확해 2D 채택(표현 선택 근거: 분포·크기 비교는 막대가 정본, §4.1).
- `sparsity-1d-2d-3d-states`(3상태, 신규): 난점="차원 많음"≠"공간 못 채움" → 같은 12점(고정 시드)을 1D 6칸(6/6)/2D 36칸(9/36)/3D 216칸(11/216)에 배치, occupied 수 실계산. 3D는 mplot3d 와이어프레임(초기 수제 아이소메트릭 투영이 퇴화해 교체).
- `cosine-histogram-dims-states`(3상태, 신규): 난점=집중 현상을 분포 폭으로 이해 → d=3/50/1000 히스토그램. **본문 code 블록과 동일 실험(rng(42)·n=2000·d 순서)**이라 프레임 std가 코드 출력 0.573/0.141/0.031과 문자 일치. 기존 `high-dim-concentration-states`는 2상태(d=3/1000)로 md 메모(3상태)와 불일치 → 신규. y축은 상태별 자동(공통 y는 저차원 분포를 뭉갬 — 폭으로 비교, 기존 선례 답습).
- `close-scores-ranking`(1상태, 신규): 난점=점수 대비 약화의 실무 체감 → 본문 수치 0.43/0.41/0.39 그대로 막대 랭킹 + top1-top3=0.04 괄호.
- `scaling-law-loglog-states`(2상태, **재사용**): md 메모(같은 데이터를 선형 축 vs log-log 축 2프레임)와 기존 프레임이 상태·내용까지 일치함을 Read로 실물 확인(12점, α=0.15+2% 노이즈, 선형=평평/loglog=직선). 본문이 이 수치를 인용하도록 visual body_md를 실제 프레임에 결속.
- `loglog-slope-triangle`(1상태, 신규): 난점=지수 추정=직선 기울기라는 번역 → 코드 블록의 네 점(N=1e3~1e6, L=[1.60,1.15,0.83,0.60])을 log10 좌표에 찍고 polyfit 직선+run=1/rise=-0.142 삼각형(실측 slope -0.1420).
- `compute-budget-balance-states`(3상태, 신규): 난점=예산 배분이 시소임 → log-log (N,D) 평면, 예산선 N×D=12(B²) + 손실 모형 L=0.5+N^-0.3+D^-0.3 등고선, [데이터 쏠림 L=2.12]/[모델 쏠림 L=1.95]/[균형 L=1.88] 각 강조. md 메모의 조합 라벨 A/B/C는 본문 산문의 A/B(예산 비동일 비교)와 충돌해 data-heavy/model-heavy/balanced로 명명 변경(혼동 방지, 본문 산문은 md 그대로 유지).
- `deploy-checklist-board`(1상태, 신규): 난점=다섯 절이 하나의 판단 흐름임 → 5칸+deploy? 보드(11.1~11.5 참조 태그), recenter box 2:1.
- `loss-pattern-diagnosis-states`(2상태, 신규): 난점=로그 패턴→행동 연결 → 좌(결정론 곡선 미니 그래프)/우(진단+처방 박스) 2상태.
- `rag-eval-pipeline`(1상태, 신규): 난점=고차원 유사도 개념→배포 전 검색 평가 지표 연결 → 4단계 흐름도+recall@k/precision 점검 지점, recenter box 2:1.

### code static_output 재검증

6개 코드 블록 전부 `tools/viz/.venv/bin/python` 실행 출력과 문자 단위 일치(검증 스크립트로 재실행 확인): §1 `A gap = 0.06/B gap = 0.28`, §2 `bias^2=4.0·0.67/0.0·24.0`, §3 `penalty 25.0·0.35/2.0·0.16`, §4 `std 0.573/0.141/0.031`, §5 `0.142`, §6 `3 0.17`. md의 "예상 출력"과 전부 동일(수정 불요). 난수는 §4만 사용(rng(42) 고정, 결정론).

### md 원문과 달리한 점

- 훅을 첫 블록으로 이동(md는 학습목표가 먼저 — spec §6.5), 산문형 학습목표를 불릿 3개(§3은 2개)로 무손실 변환(spec §6.3).
- 대표 display 수식만 formula 블록으로 이동(§1 gap, §2 분해식, §3 L_total·정규화식, §4 cosine, §5 거듭제곱·로그직선식, §6 gap) — 해당 수식의 직후 "기호 풀이" 산문 중 vars와 완전 중복되는 나열부는 vars로 흡수하고 판단 문장만 유지. 나머지 display(Ω(w), L≈aN^-α)는 text 유지.
- 시각자료 설계 메모의 상태 수 이탈 2건: §3 normalization viz는 md대로 3상태 유지하되 2.5D→2D 막대(상기 근거), §4 히스토그램은 md대로 3상태 신규(기존 2상태 viz 미재사용). §5 budget viz 점 라벨 A/B/C→역할명(상기 근거).
- code 블록 `framework`는 §1·§6이 순수 파이썬이지만 스키마 기본값 표기 관행(numpy)을 따름 — 기존 §6 저작분과 동일 처리.
- 기존 index.json 엔트리 5개 보존(신규 flow 미참조 4개는 자동 미노출): overfitting-curves-states, bias-variance-fits-states, regularization-variance-states, high-dim-concentration-states.
- citations는 기존 값 유지 — 내용상 어긋남 없음(§3 Loshchilov2019-adamw는 새 본문에서 AdamW를 직접 다루지 않으나 weight decay 맥락으로 유지 가능, 검수 판단 여지만 기록).

## 2026-07-19 "스스로 확인하기" 섹션 폐지

사용자 결정. 개선본 이관 때 md에서 따라온 `### 스스로 확인하기`(자가 점검 질문 목록)를 전 섹션에서 제거했다. 소제목 블록 + 질문 목록 블록 + 앞선 구분선을 함께 지워 구분선 중복 없이 [본문 → 흔한 오해 → 마무리] 리듬을 유지한다. 개념 본문은 읽기 흐름 중심으로 두고, 확인 문항은 별도 assessment(문항 뱅크) 소관으로 분리한다는 방침.

## 2026-07-27 `overfitting-curves-states` v3.1 이관 (frames → 자체완결 HTML)

레거시 `type:"frames"`(webp 3장) 1건을 v3.1 자체완결 HTML로 이관했다. 나머지 frames 자산은 이번 범위 밖.

- **경로 선택 = C(matplotlib → 토큰화 SVG)** — visualization-standard §2. 학습곡선은 축·눈금·라벨 레이아웃이 본질이라 손좌표 SVG로 재발명하면 품질이 무너진다. `tools/viz/mplsvg.py`의 `write2d_mpl(states=[...])`로 3상태 버튼을 생성.
- **데이터·상태 보존** — 참 함수 `sin(1.6x)` + N(0, 0.30), 훈련/검증 각 18점, `default_rng(4)`, 차수 1~9 실적합. 상태 3개(`curves` / `sweet-spot` / `overfit`)와 검증 최소 차수 6이 v2와 동일.
- **표현상 변경 2건(데이터 불변)** — ① y축 로그 눈금: 차수 9의 검증 손실 1.85가 선형 축에서 나머지 구간(0.02~0.7)을 바닥에 뭉개 U자 저점(0.147 vs 이웃 0.207·0.202)이 화면 높이의 3%로 사라졌다. 로그 눈금에서 단조 감소·U자·gap이 모두 읽힌다. ② 색: v2의 train=회색/val=파랑 → DESIGN v3.1 §2 의미색 train=`--viz-primary`. 검증 곡선은 train과 대등한 대비 계열이라 `--viz-orange`(대비 범주)를 썼다 — `--viz-yellow`는 tokens.css가 '보조'로 정의해 주 계열 선에 부적합(백지 대비도 낮음). 강조(accent)는 sweet spot 링·gap 화살표 한 역할로만.
- **관찰 뒤의 결정** — "훈련 손실만 보고 학습을 더 밀어붙일지"를 판단한다: 훈련 손실은 끝까지 내려가므로 정지 신호가 될 수 없고, 저장할 모델은 검증 곡선 저점(차수 6)이며 그 오른쪽은 gap을 사는 거래다.
- **레이아웃 점프 방지** — 상태별 제목을 두지 않고(모든 라벨은 버튼·본문 몫) limits·직접 라벨 위치를 3상태 공통으로 고정 → 세 상태 `viewBox` 동일(`0 0 446.653125 238.440781`).
- **검증** — `mathcheck` exit 0(claims 3: best-degree 6 / best-val 0.147 / gap-at-9 1.83, `ref`는 정렬·zip 차분으로 정의 재유도). 소스 2회 실행 결과 `.html` 바이트 동일. 레거시 렌더러는 `src/overfitting-curves-states.v2-frames.py.bak`으로 보존(DESIGN v3.1 §9), `frames/overfitting-curves-states/*.webp`는 미참조 상태로 잔존.

## 2026-08-01 챕터 11 개선 staging + 노출 frames 16건 HTML 이관

- **본문 staging만 개선**: canonical `concept.json`은 유지하고 `_workspace/refine/math-generalization-high-dim/sections/` 6개에 복제했습니다. §11.4는 $[0,1]^d$의 부피가 항상 1임을 명시하고, 증가량을 축당 6분할의 칸 수 $6^d$로 바로잡았습니다. 최근접·최원점 거리는 절대 차이가 아니라 상대 차이 $(d_{max}-d_{min})/d_{min}$ 또는 비율 $d_{max}/d_{min}$의 대비라는 전제를 추가했습니다. §11.5는 수식의 기호·계산 순서·AI 의미를 주 흐름에 두고 두 번째 10배 계산만 접었습니다. §11.6은 처음부터 끝까지 다섯 질문으로 통일하고, 임베딩 검색은 검색 기반 서비스에만 적용되는 조건부 근거이며 다섯 근거 사이에 고정 순서가 없다고 명시했습니다. RAG 지표는 $recall@k=r/R$, $precision@k=r/k$로 교정하고 1위 품질은 hit@1·MRR로 분리했습니다.
- **난점 스캔**: ① 래스터 축소 때문에 360px에서 축·라벨이 읽히지 않음 ② §11.5의 두 축 상태가 서로 다른 intrinsic bbox로 점프함 ③ §11.4 희박성 그림이 부피 증가 오해를 강화할 수 있음 ④ §11.6 보드가 독립 근거를 순차 필수 파이프라인으로 보이게 함 ⑤ RAG 흐름도가 지표의 분모를 감춤.
- **표현 선택 + 근거**: 학습곡선·산점·막대·히스토그램·등고선 12건은 축·눈금 정렬이 본질이므로 경로 C `mplsvg`; 정칙화/정규화 비교·희박성 격자·배포 판단 보드·RAG 흐름 4건은 자유 배치 관계가 본질이므로 경로 A 직접 HTML을 선택했습니다. Python 생성기의 한국어 라벨은 `L(ko,en)`, 직접 HTML 라벨은 `data-en`으로 영어 원문을 보존했습니다.
- **스토리보드**: 기존 index id, 상태 수·id·순서를 그대로 유지합니다. 각 다상태 자료는 같은 fixture와 공통 viewBox에서 비교 대상만 바뀝니다. 특히 `scaling-law-loglog-states`는 같은 12개 점을 [선형 축]→[log-log 축]으로 바꾸고, `sparsity-1d-2d-3d-states`는 같은 12점을 [6]→[36]→[216]칸으로 펼치며, `deploy-checklist-board`는 다섯 카드를 직렬 연결하지 않고 하나의 deploy 판단으로 모읍니다.
- **관찰 뒤의 결정**: 학습자는 검증 손실 최저점에서 모델을 저장할지, 편향/분산 중 어느 원인을 먼저 손댈지, 정칙화/정규화 중 어느 목적의 장치를 쓸지, 고차원 검색에서 후보 재랭킹과 단계별 지표가 필요한지, 고정 예산에서 모델·데이터를 어떻게 균형 잡을지 판단합니다. §11.4에서는 부피가 아니라 고정 해상도의 칸 수를 비교하고, §11.6에서는 검색이 없는 모델에 embedding search를 강제하지 않습니다.
- **보존과 등록**: `frames/**` 16세트와 기존 `src/{viz_id}.py` 16개를 그대로 보존했습니다. 새 공통 생성 소스 `src/build-visible-html.py`가 같은 fixture를 읽어 HTML 16개를 만듭니다. index 전체 20항목은 유지되며 노출 16건만 `interactive` 참조로 전환했습니다. 숨김 레거시 frames 3건과 기존 숨김 interactive 1건은 내용 변경 없이 정합만 확인했습니다.
- **검증**: 생성 소스 재실행 SHA-256 16/16 바이트 일치, `mathcheck` 전체 HTML 17/17, 360px 브라우저 렌더 16/16 가로 overflow 0·body 무스크롤·콘솔 오류 0. `scaling-law-loglog-states` 전환 전후 stage·SVG bbox가 픽셀 단위로 동일합니다. 코드 6개는 실행 출력과 `static_output`이 문자 단위로 6/6 일치합니다.

## 2026-08-01 모델 구조 시각자료 개선 — 최종 검수 PASS

- `reg-vs-norm-purpose`를 정칙화/정규화 2상태로 바꾸고 weight decay·dropout의 작용 위치와 공통 목적, LayerNorm의 표준화 $\hat{x}$와 affine 출력 $y=\gamma\hat{x}+\beta$를 분리했습니다.
- 신규 `embedding-retrieval-shape-flow`은 vector index `[N,d]`, chunk store `[N,L]`, top-k ids/scores `[B,k]`, 원문 회수 `[B,k,L]`, reranker→context 경로를 보여 줍니다. shared/frozen은 대표 배포 구성일 뿐 필수 구조가 아님을 명시했습니다.
- `rag-eval-pipeline`은 ANN 후보와 reranker 순위 경계를 포함하며 recall/precision은 후보, hit@1/MRR는 reranker, faithfulness/correctness는 답변 경계에 연결합니다.
- 480px 이하에서는 320px 세로형 SVG를 사용하고, §11.3·§11.4·§11.6은 각각 약 13.00·14.55·13.89분입니다.
- 저작자 R3↔독립 검증자 R3에서 최종 PASS, 사람 검수 전 `in_review` 상태를 유지합니다.

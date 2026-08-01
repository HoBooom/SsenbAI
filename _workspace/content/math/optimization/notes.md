# 저작 노트 — math.optimization (개념 전용 레슨)

- **개념 전용**: 수학 트랙 규칙(content-schema §3)에 따라 notebook.json·블록 셀 없음. concept.json 6개 섹션 = curriculum.json sub_topics 6개와 1:1(제목 동일, id 케밥).
- **본문 설계**: [MVP] 단일 `body`는 안개 낀 산/보폭(학습률) 비유를 6개 절에서 일관되게 재사용하고, AI 연결/사용 맥락/기하학적 기억 포인트를 각 섹션에 붙인다. master의 테일러 유도·Robbins-Monro·AdamW 세부 유도는 학습자 화면에서 제외하고 citations/media 메타데이터만 보존.
- **손계산 검증(§1 master)**: f(w)=w², f'(w)=2w, w₀=1.0, η=0.1 → w₁=1.0−0.1·2.0=0.8 (f=0.64), w₂=0.8−0.1·1.6=0.64 (f=0.4096). 일반형 w_{t+1}=(1−2η)w_t=0.8w_t, η=1.0 진동·η>1 발산까지 재계산 확인 완료.
- **횡적 연결**: §3 AdamW 예고→§5에서 L2 vs decoupled decay 본격 유도, §2 Robbins-Monro→§4 schedule 근거, §3 EMA(기울기)→§6 diffusion EMA(가중치) 대비 — 검수 시 상호참조 정합 확인 요망.
- **검수 포인트**: (1) LLM 레시피 수치(β₂=0.95, wd 0.1, clip 1.0, GPT-3 lr 대역)의 현실성, (2) PPO ratio clipping ≠ gradient clipping 구분 서술, (3) flat minima·implicit regularization은 '가설/연구 중'으로 한정 표기했는지.
- citations는 식별자만 기재(Kingma2015-adam, Loshchilov2019-adamw, RobbinsMonro1951, Pascanu2013, Ho2020-ddpm, Schulman2017-ppo, Hu2022-lora 등) — 참고문헌 DB 연동은 파이프라인 몫.

## 가독성 리듬 표준 확산 (2026-07-09 — math-track §2b, 전 6섹션)

챕터1(data-representation §1~§6) 사용자 검수 2회로 확정된 가독성 리듬 표준(math-track §2b, 2026-07-09)을 이 챕터 전 6섹션에 확산 적용. **visual/formula/code 자산 블록은 바이트 보존**(viz·caption·body_md / katex·note·plain·vars / code·explanation_md·static_output) — 스크립트로 자산 지문 6/6 MATCH 확인. text(산문) 블록만 재구성.

- 각 섹션 첫 블록 = 도입 훅 콜아웃(`왜 배우나요?`/`AI 어디에 쓰이나요?`, emphasis 스팬 라벨) — 6/6.
- 본문을 `### 소제목` 독립 text 블록으로 분할, 핵심 단위 끝 `> **한 줄 정리**` 독립 콜아웃. 소제목/콜아웃-산문 블록 분리(혼입 0건).
- 각 섹션 기존 말미 "기억할 한 문장:"을 최종 `한 줄 정리` 콜아웃으로 승격(문구 verbatim 이관). §6은 "운전 기술" 결론을 콜아웃으로 분리.

| 섹션 | 블록수(전→후) | 소제목 | 정리 | 비유(1개) | 훅 |
|---|---|---|---|---|---|
| gradient-descent | 7→13 | 3 | 2 | 안개 낀 산(안개=시야제한·골짜기=최솟값·한 걸음=파라미터 갱신, 1:1 명시+착지문) | O |
| sgd-and-mini-batch | 8→16 | 4 | 2 | 국 한 숟갈(한 숟갈=무작위 묶음·솥=전체 데이터) — 술 취한 사람 simile 제거 | O |
| momentum-and-adam | 8→15 | 4 | 2 | 무거운 공 굴리기(관성=이전 속도 이어받기) | O |
| lr-schedule-and-clipping | 9→16 | 4 | 2 | 안전벨트(clipping: 방향 유지·길이만 제한) — warmup 스트레칭 simile 제거 | O |
| regularization | 8→15 | 4 | 2 | 고무줄(0쪽 당기는 벌점, 시각 body_md와 일치) — 기출문제 암기 학생 analogy 제거(과적합은 정확 서술로) | O |
| ai-connections(종합) | 6→12 | 4 | 1 | 챕터 산 프레임 계승(신규 developed analogy 0) | O |

- **비유 원칙(2026-07-09)**: 섹션당 developed analogy 1개로 정리, 정의 선행·1:1 대응 명시·수학 용어 착지문 부착. 잔여 단어(§5 reg[4] "기출문제 수", §6 설정표 recap의 "고무줄"·"안전벨트")는 preserved/recap 텍스트의 1어 chapter-term 라벨로 developed analogy 아님.
- **⚠️ 선제 발견(자산 보존으로 미수정)**: `gradient-descent`의 formula 블록 `note` 필드가 옛 도입 text 블록 산문 전체를 통째로 담고 있음(정상 note는 한 줄 해석). 바이트 보존 규칙상 이번 작업에서 손대지 않음 — 별도 자산 수정 태스크에서 formula.note를 한 줄 해석으로 교정 필요.

## §2~§6 flow 전환 (2026-07-07 — §1에 이어 챕터 전체 완료)

레거시 단일 body_md(+정리카드 유예 데이터)를 전부 `body.flow` [시각→설명] 블록으로 이관. 6/6 섹션 완료.

- **§2 sgd-and-mini-batch(8블록)**: 국 간보기 비유, 전체 배치 $\frac{1}{N}\sum$ vs 미니배치 어림 $\frac{1}{B}\sum_{i\in\mathcal{B}}$. **frames `sgd-noise-tradeoff-states`**(3상태: full-batch/mini-batch/compare) — 노이즈 있지만 계산량 1,172배 절감을 시각화. code는 결정론 요건상 예외로 고정 시드(`default_rng(42)`) 사용 — SGD 개념 자체가 확률성이 핵심.
- **§3 momentum-and-adam(8블록)**: 좁고 긴 계곡 지그재그 문제, $v_t=\beta v_{t-1}+\nabla L$ ↔ 옵티마이저 객체 캡슐화. **frames `momentum-smoothing-states`**(2상태: plain-gd/momentum) — L=x²+25y² 등고선에서 지그재그 vs 매끄러운 가속 대비.
- **§4 lr-schedule-and-clipping(9블록)**: warmup+cosine decay 공식, gradient clipping $g\leftarrow g\cdot\min(1,c/\lVert g\rVert)$. **frames `lr-schedule-shape-states`**(2상태: constant/warmup-cosine) — 좌 lr(t) 곡선+우 실제 경사하강 경로 병치.
- **§5 regularization(8블록)**: overfitting=암기 비유, $L_{total}=L_{data}+\lambda\lVert w\rVert^2$ ↔ `weight_decay=` 옵티마이저 인자. **frames `regularization-smoothness-states`**(2상태: no-decay/with-decay) — 9차 다항식 fit, 계수 27.5→0.3.
- **§6 ai-connections(6블록, 종합)**: 1~5절 정확 인용 회수(gradient-descent/SGD/Momentum·Adam/lr schedule·clipping/regularization), LLM fine-tuning·diffusion·RL 세 장면. 시각자료 미부착(종합 섹션 원칙). code는 하강↔상승 부호 대비(loss 최소화 vs reward 최대화)로 억지 없는 마무리.

레거시 HTML viz 3종(gd-simulator·momentum-adam-race·lr-schedule)은 index.json에 유예 보존, flow에서 참조 해제(고아, 학습자 미노출).

## §1 gradient-descent flow 전환 (2026-07-07 — 신규 표준 검증 파일럿)

- **§1만 `body.flow`([시각→설명] 교차 7블록, content-schema §3.2)로 전환** — 하네스 개편 E2E 검증용 파일럿. §2~§6은 레거시 body_md 유지(재저작 시 이관). 기존 산문을 재사용해 재구성(내용 동등, 어체 ~습니다체 유지).
- **콘텐츠 축 기록(§1)**: ①개념=text1(안개 산 비유) ②AI 연결=text5(학습 루프 중심) ③수학 vs 코드 표기=code explanation($\eta$↔`lr`, $\nabla L$↔`grad`) ④코드 시연=code(numpy 4스텝, static_output 실제 실행 일치 확인 완료: 2.000/0.800/0.320/0.128) ⑤실무 활용=text7(autograd·optim.SGD·발산 시 lr 3배 감소 관행).
- **frames viz `gd-lr-frames`**: 3상태(converge lr=0.3 / oscillate lr=0.9 / diverge lr=1.1), L(w)=w² 실제 경사하강 경로 계산 렌더(matplotlib — 단순 플롯이라 Manim 미사용, renderer 필드 기재). 소스 `src/gd-lr-frames.py` 커밋, 팔레트 상수(math-track.md §5) 적용. 기존 `gd-simulator`(interactive HTML)는 §1 flow에서 참조 해제 — 레거시 유예로 index에 보존(§8-15-1 warning 대상), 재저작 시 제거 예정.

### 2026-07-09 데이터 이상 교정
확산 작업(에이전트 자체 검증)에서 발견된 기존 데이터 이상 1건 수정: `gradient-descent` 섹션 formula 블록의 `note` 필드에 (자산 보존 지시로 손대지 않고 남아있던) 옛 도입 산문 전체가 통째로 들어 있던 것을 한 줄 해석으로 교정("기울기의 반대 방향으로 학습률만큼 이동해 손실을 낮춤"). katex/vars/plain 등 다른 필드는 무변경.

## 2026-07-18 §4.1~§4.6 개선본 이관 (ssenbai_학습자료)

소스 `수학 for 인공지능/04_최적화/4.1.md~4.6.md`를 conversion-spec(2026-07-18)에 따라 전 6섹션 `body.flow`로 재저작. 섹션 id·citations·katex 유지, title은 md `#` 제목에서 절 번호 제거(하이픈은 기존 챕터 관례에 맞춰 em dash로 정규화). md의 시각자료 설계 메모 13개 전부에 visual 블록 배치 — 신규 렌더 9종(25프레임) + 기존 재사용 4종.

### 섹션별 콘텐츠 축 ①~⑤
- **gradient-descent**: ①손실/파라미터/경사하강 도입 산문 ②훅+§학습률 실무 다이얼(축② 훅에서, AI 학습 루프 서술은 md에 따라 마무리로) ③code explanation에서 `lr`↔$\eta$·`grad`↔$\nabla L$ 대응 ④numpy 4스텝 GD(출력 실측 일치) ⑤loss 폭주 시 lr부터 의심·3~10배 감소 관행.
- **sgd-and-mini-batch**: ①full-batch 비용→미니배치 어림 ②훅+DataLoader 연결 ③"수학의 $\frac{1}{N}\sum$ vs 코드의 무작위 배치" 소제목·용어 절 ④full vs mini 시뮬레이션(시드 42 결정론) ⑤batch size 조절·accumulation·shuffling.
- **momentum-and-adam**: ①지그재그 문제→관성 ②훅+AdamW 실무 기본값 ③"수학 표기와 코드 표기의 차이" 소제목(재귀식 vs optimizer 객체) ④GD vs momentum 비교 코드 ⑤betas/weight_decay 설정 읽기. PyTorch AdamW 스니펫은 실행 불가(torch·model 미정의)라 code 블록이 아닌 text 블록 내 fenced code로 유지(md 원문에도 출력 없음).
- **lr-schedule-and-clipping**: ①고정 lr 한계→schedule/warmup/cosine/clipping ②훅+대형 모델 설정표 ③$\eta_t$ 함수 vs `lr_at`/scheduler 객체(code explanation) ④schedule·clipping 코드 2개 ⑤warmup 스텝 관행·loss spike 시 점검 순서(md 그대로).
- **regularization**: ①과적합→weight decay/dropout/early stopping/증강 ②훅+AdamW `weight_decay` 인자 ③수식의 $+\lambda\lVert w\rVert^2$ vs 옵티마이저 인자 하나(AdamW 소제목, 스니펫은 text 내 fenced) ④vander 9차 다항식 벌점 코드 ⑤bias/LayerNorm 제외 관행·train/val 손실 동시 관찰.
- **ai-connections**: ①네 박자 공통 루프 ②전체가 축②(LLM ft·diffusion·RL 세 장면) ③yaml 설정표↔루프 다이어그램 ④하강/상승 부호 대비 코드 ⑤설정표 디버깅 감각(증상→다이얼). 서사 중심 섹션이지만 md에 코드 1개 존재(억지 아님).

### viz 설계 기록 (§4.0: 난점→표현→상태)
- **gd-parabola-position-states(신규 3상태)**: 난점=손실 함수와 파라미터 위치를 별개 개념으로 혼동 → 포물선 위 한 점을 상태 버튼으로 옮기며 w(가로 점선)·L(세로 점선)을 분리 표기. 상태 w5/w2/w0(본문 예시 수치와 결속).
- **gd-lr-compare-states(신규 3상태)**: 난점=학습률이 '빠르기만' 결정한다는 오해 → 같은 시작점 실계산 경로 3개(0.1 느림/0.3 안착/1.1 발산), 걸음 순서 번호로 md 메모의 "점 순서" 요구 반영. 기존 `gd-lr-frames`(0.3/0.9/1.1)는 메모의 0.1/0.3/1.1 구성과 상태 불일치라 재사용하지 않고 신규 제작(기존 엔트리는 보존, flow 참조 해제로 자동 미노출).
- **minibatch-cost-states(신규 3상태)**: 난점=정확한 gradient의 계산 비용 실감 부족 → 데이터 격자(전부 vs 일부 칠함)+비용 막대(같은 눈금, 미니배치는 안 보임=요점). 격자는 개략 표현(144칸), alt·해설에 명시.
- **adam-adaptive-step-states(신규 3상태)**: 난점=Adam을 '더 좋은 SGD'로만 암기 → 파라미터 3개(요동/일정/중간)의 gradient 8개 막대 기록 + 상대 보폭 화살표(실계산 mean/rms: 0.01x/1.00x/0.51x). md 메모의 "2.5D"는 §4.1 매핑상 막대 기록 비교가 더 명확해 2D 행 비교로 구현.
- **grad-clip-vector-states(신규 3상태)**: 난점=clipping이 방향을 왜곡한다는 오해 → 원점 벡터 + max_norm 점선 원, [평상시]/[절벽]/[잘린 뒤 겹침]. 본문 코드 수치([0.6,-0.8]·[6,-8]·c=1.0)와 결속.
- **overfit-vs-trend-states(신규 2상태)**: 난점=낮은 훈련 손실=좋은 모델 오해 → 같은 점 10개에 9차 정확 보간(요동) vs 1차 추세(부드러움). weight decay viz와 별개의 개념용 데이터(결정론 노이즈 수기 지정) — §5 도입 메모 전용.
- **training-loop-anatomy-states(신규 4상태)**: 난점=용어를 따로 외워 조립 구조를 놓침 → 4칸 루프에 태그 누적 부착(loop→+mini-batch→+clipping→+옵티마이저 3종). md 메모 4프레임 그대로.
- **diffusion-training-flow-states(신규 3상태)**: 난점=diffusion을 신비한 절차로 인식 → 6×6 격자 이미지(결정론 패턴/시드 3)로 노이즈 섞기→예측→손실·AdamW 3단계 강조 전환.
- **config-to-loop-map(신규 1상태, 정적)**: 난점=설정표가 암호처럼 느껴짐 → 8개 설정 항목을 루프 4칸에 선으로 연결(다수가 step 칸에 모이는 것이 인사이트).
- **재사용 4종(프레임 Read 검수 후 판정)**: `sgd-noise-tradeoff-states`(4.2 경로 비교 메모와 상태·수치 일치 — 6걸음/600만 vs 40걸음/5,120 vs 겹침 1,172배), `momentum-smoothing-states`(4.3 등고선 GD vs momentum 2상태 일치), `lr-schedule-shape-states`(4.4 곡선+경로 병치 2상태 일치, 끝점 1.32/0.0), `regularization-smoothness-states`(4.5 계수 27.5/0.3 곡선 메모와 일치).
- 전 신규 프레임 고정 캔버스 1280×720(§6.1 파일럿 규칙 — bbox_inches 미사용), 프레임 안 한글 0, vizstyle 팔레트.

### code static_output 재검증 (tools/viz/.venv/bin/python 실측)
7개 코드 블록 전건 문자 단위 일치 확인: §1 GD 4스텝 / §2 full-vs-mini(시드 42) / §3 momentum 비교표 / §4 lr_at 5포인트·clip_grad 2건 / §5 vander 27.5·0.3 / §6 하강 0.320·상승 2.872. md의 "예상 출력"과도 전건 동일(불일치 0건).

### md 원문과 달리한 점
- 훅을 flow 첫 블록으로 이동(md는 학습목표가 먼저 — spec §6.5), 학습목표 산문을 내용 무손실 불릿 3개로 변환(spec §6.3).
- 대표 display 수식 8개를 formula 블록으로 이관하고 md의 기호 풀이 산문은 `vars[]`로 흡수(중복 제거, spec §2.7): §1 갱신식, §2 full/mini 2개, §3 momentum(두 줄 식을 $\qquad$로 한 블록 결합), §4 warmup+cosine·clipping, §6 하강/상승 2개. 그 외 display·inline 수식은 text 유지.
- 시각자료 설계 메모 원문은 제거하고 실제 렌더 프레임을 해설하는 visual.body_md 신규 저작(상태 라벨 **[…]** 인용, 수치 결속).
- "한 줄 정리"·훅 라벨 뒤 구분자를 md의 하이픈에서 챕터 관례 em dash(—)로 정규화(문구 자체는 verbatim).
- torch 스니펫 2건(§3 AdamW 생성, §5 weight_decay 인자)은 실행 불가 코드라 text 블록 내 fenced code로 배치(code 블록 아님 — 게이트 12/13 AST·static_output 요건과 무관).
- citations는 기존 값 유지 — 내용상 어긋남 없음(4.2 Robbins-Monro·large-batch, 4.3 heavy-ball~adamw, 4.4 sgdr·clipping, 4.5 weight-decay·dropout, 4.6 gpt3·lora·ddpm·ppo 모두 개선본 서술 범위와 부합).

## 2026-07-19 "스스로 확인하기" 섹션 폐지

사용자 결정. 개선본 이관 때 md에서 따라온 `### 스스로 확인하기`(자가 점검 질문 목록)를 전 섹션에서 제거했다. 소제목 블록 + 질문 목록 블록 + 앞선 구분선을 함께 지워 구분선 중복 없이 [본문 → 흔한 오해 → 마무리] 리듬을 유지한다. 개념 본문은 읽기 흐름 중심으로 두고, 확인 문항은 별도 assessment(문항 뱅크) 소관으로 분리한다는 방침.

## 2026-07-31 챕터 4 개선·시각자료 v3.1 이관

- 6개 절을 선채점해 표본 처리량과 벽시계 시간, Adam의 EMA·bias correction, L2와 AdamW, optimizer/scheduler/epoch 역할을 교정했습니다.
- 노출 시각자료 13개를 자체완결 HTML로 이관했습니다. 곡선·경로·벡터는 matplotlib→토큰 SVG, optimizer 계산·학습 루프는 직접 저작 경로입니다.
- Momentum fixture, diffusion 변수 라벨, JSON `\\beta` 제어문자 회귀까지 세 라운드에서 해소했고 최종 `critic-round3.md` PASS입니다.

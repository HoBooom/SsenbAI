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

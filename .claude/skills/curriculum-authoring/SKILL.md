---
name: curriculum-authoring
description: "SsenbAI 학습 콘텐츠 저작 표준 — 트랙×레벨 커리큘럼 정렬, 개념+실습 통합 레슨 구조, [MVP] 블록 배치형 빈칸 채우기 셀 저작(full_solution+slots+block_split+distractors(medium만)+static_output+reveal_on_complete), 블록 분해 가이드, 2축 난이도(빈칸 수·오답 유무)와 시스템 순차 졸업, 의도적 에러 셀. **시각자료(그림·도표·차트·플롯·다이어그램)를 만들거나 고치는 작업은 트랙과 무관하게 references/visualization-standard.md를 반드시 함께 로드**(전 트랙 공통 정본 — 경로 A 직접저작/B 계산형/C matplotlib→토큰SVG 선택, 디자인 토큰, 상태 설계, mathcheck 검증). 수학 트랙 전용 표준([시각→설명] flow 블록·기하 편중 교정·연속 조작 금지)은 references/math-track.md — 수학 레슨·수학 개념·수학 시각자료 저작 시 반드시 함께 로드. 프로그래밍·데이터 트랙 전용 표준(코드→출력→해설 리듬·AI 협업 대화 예시·에러/터미널/diff 시각자료)은 references/programming-data-track.md — 프로그래밍·데이터 레슨(파이썬·환경·git·에러·numpy·pandas·SQL·EDA·파이프라인) 개념 저작 시 반드시 함께 로드. 레슨·코스·셀 저작, 커리큘럼 콘텐츠 작성, 난이도 변형, 학습 콘텐츠 초안 작성 시 반드시 이 스킬을 사용. curriculum-author 전용."
---

# Curriculum Authoring — 학습 콘텐츠 저작 표준

교육적으로 탄탄하고 파이프라인(`content-pipeline`)을 통과하는 학습 콘텐츠를 저작하는 표준. SsenbAI의 기본 단위는 **좌측 개념 + 우측 실습(노트북 셀)** 의 통합 레슨이다(기획 F1).

> 핵심 원칙: 콘텐츠는 "읽고 끝나는 글"이 아니라 **학습자가 직접 돌려보며 체화하는 루프**다. 모든 개념은 우측 셀에서 실제로 실행·관찰되어야 한다. 개념 따로, 코드 따로는 실패다.

## 1. 커리큘럼 정렬 (트랙 × 레벨)

기획서 §5의 "공통 기초(Foundation) + 3루트(추천 경로)" 체계(2026-07-06 확정)에 맞춰 콘텐츠를 배치한다:

- **공통 기초(Foundation)**: 데이터 핸들링·AI 수학·핵심 ML·딥러닝 기초 — 세부 체인: 파이썬/넘파이·데이터 핸들링 → AI 필수 수학 → 텐서·자동미분 → 선형/로지스틱 회귀 → MLP → 학습 루프·최적화 → 평가 지표.
- **AI 엔지니어 루트 ★콘텐츠 MVP**: LLM·RAG(벡터DB·임베딩·RAG 파이프라인) / AI 에이전트 / 플랫폼·추론·MLOps(경량화·배포 ONNX·양자화·TensorRT, 서빙 Triton·REST/gRPC, 버전관리·파이프라인·CI/CD, LLM 운영) / 평가·안전 / 멀티모달·CV/NLP.
- **AI 리서치 루트**: 아키텍처·효율화(CNN→Transformer 계보·NAS) / 생성 모델링(VAE·GAN·Diffusion) / 강화학습·후학습 / 해석가능성·안전 / 에이전트·추론 연구 / 표현학습·멀티모달 + 연구역량(논문 구현·재현).
- **응용 도메인 루트(상호 선후관계 없음)**: 피지컬·로보틱스 / 바이오·헬스 / AI 보안 / 네트워크·시스템 / 엣지·온디바이스 / AI for Science / 금융·핀테크.
- **루트 = 추천 경로**일 뿐 선수강 강제가 아니다(자유 접근 정책과 정합 — 접근 잠금 저작 금지). 저작 산출·저장 축은 과목 트랙(`{track}/{slug}` — math/ml/nlp/cv 등)을 유지하며, 루트는 그 위의 큐레이션 레이어다([향후] routes.v1).
- 레벨(L1 입문~L5 전문)을 명시하고, 선행 레슨을 전제로 점증적으로 쌓는다(앞 레슨의 개념을 뒤에서 재사용).
- **커리큘럼 자유 접근 [2026-07-06 확정]**: `prerequisites`는 **권장 선행(표시용)** 이다 — 추천 학습 경로를 안내할 뿐 레슨 접근을 잠그지 않는다(AI 백그라운드 학습자는 원하는 레슨만 골라 학습). 따라서 저작 시 점증적 설계는 유지하되, 각 레슨은 중간 진입 독자를 위해 앞 레슨 핵심 개념을 한 줄 환기(또는 권장 선행 참조)로 자립 가능하게 쓴다. 문제 난이도 easy→medium→hard **시스템 순차 졸업(§4)은 별개 축으로 유지**.

## 2. 레슨 구조

**[신설 2026-07-12] 문항 저작**: 진단/실력 점검 문항(뱅크)과 레슨 퀴즈(섹션 말미 판단 문제)는 `assessment.v1`(content-schema §10)로 저작한다 — 표준은 **[references/assessment-authoring.md](references/assessment-authoring.md) 필독**. 레슨 저작 시 섹션마다 "이 개념을 확인할 판단 문제가 가능한가"를 검토하고, 가능하면 레슨 `assessment.json`에 1개 이상 저작한다(North Star = 판단 문제 완료).

각 레슨 = 개념(좌) + 노트북(우, `Cell[]`). 정확한 JSON 스키마·파일 레이아웃은 **[docs/content-schema.md](../../../docs/content-schema.md)** 가 정본이다. [MVP] 셀 모델 **[3차 개정 2026-07-12]**: `id, type(code/markdown), intentional_error, learning_objective, implementations[]` — 각 구현 = `{stack(등록 enum), role(practice|scratch), variants{easy,medium,hard}}`, 각 변형은 `full_solution, slots, block_split, distractors(medium만), static_output, outputs?(typed output — §4.5 확정 2026-07-29), reveal_on_complete, hints`. 구현 1개=순차 배치(기본), 2개=탭 병기(셀 단위 1:1 대응일 때만). 정본은 content-schema §4.0·§4.5. (`classification`/`golden_required`는 [향후 고도화 — AI 컴파일러] 단계에서만 부활, §3 참조.)

- **개념(좌)**: 텍스트·수식(KaTeX)·다이어그램. **[변경됨 2026-07-12] 전 트랙 = `body` 단일 본문 — 이중 깊이(easy/master)는 폐지한다**(타깃이 AI 엔지니어 지망 성인 단일층으로 확정 — 이중 본문은 이중학습·저작 2배 문제). 신규 저작은 **`body.flow` [시각→설명] 교차 블록 흐름**(content-schema §3.2), math 상세 표준은 **[references/math-track.md](references/math-track.md) 필독**. 목표 깊이 = 실무·AI 엔지니어 활용에 충분한 수준(리서치 배제) — 기존 master급 심화는 단일 본문에 필요한 만큼 통합. 기존 easy/master 저작분은 레거시 유예(재저작 시 이관). 설명 본문은 렌더 전용이며 실행되지 않으므로 골든·캐시(cache_key)와 무관하다.
- **노트북(우)**: 셀을 학습 흐름대로 배열 — `import`/데이터 로딩 → 모델 정의 → 학습 → 평가·시각화. 한 셀은 한 개념. [MVP] 각 코드 셀은 블록 배치형 빈칸 채우기로 저작한다(§4·§4c).
- **개념↔실습 정합**: 좌측에서 설명한 개념이 우측 셀에서 실제로 실행·관찰되도록 1:1로 잇는다.
- **개념 전용 레슨(수학 트랙 기본)**: 코드가 등장하지 않는 레슨은 notebook.json·블록 셀을 저작하지 않는다 — concept.json의 단일 `body`로 완결한다. 수학 깊이 기준(리서치 배제·실무 충분·직관 경험)·구성·시각자료 표준은 [references/math-track.md](references/math-track.md).

## 2b. 설명 톤·깊이 기준 (단일 본문 — 전 트랙 공통) [변경됨 2026-07-12]

독자 = **AI 엔지니어 지망 성인 학습자(입문~초중급, 비전공 포함 — 전략 v1.1 페르소나 A~D: 관련학과 3~4학년 취준생·GPT 의존 독학자·직무 전환 개발자·진입 탐색 초심자)**. 배경지식 없이도 따라올 수 있는 친절함을 유지하되 실무 어휘로 착지한다. 깊이 기준 = **실무·AI 엔지니어 활용에 충분한 수준, 리서치 깊이 배제**(수학 트랙 기준의 전 트랙 확대 — math-track.md §1). 단일 본문 안에서의 깊이 배분: 직관·비유로 열고 → 정확한 정의·수식으로 착지하고 → AI/실무 사용 장면으로 닫는다. 수식 유도·내부 구현·엣지케이스는 엔지니어 실무에 필요한 만큼만.

- **공통**: 친절하고 자세하게. 전문용어는 첫 등장 시 한 줄로 풀어 도입("합성곱(convolution) — 필터를 이미지 위에서 밀며 곱해 더하는 연산")하고, 단계 사이의 논리를 건너뛰지 않는다. "당연히", "자명하게"로 비약하지 않는다.
- **어체 = ~습니다체 통일(2026-07-06 확정)**: 학습자 노출 산문(body_md·summary one_liner/note/meaning·code_illustration explanation_md·sub_topics summary 등)은 모두 **친절한 ~습니다체(존댓말)**로 쓴다. "~이다/~한다/~해 보자" 반말 서술체 금지("~입니다/~합니다/~해 볼까요?"로). 제목(title)·표·기호 뜻풀이의 간결한 명사형 종결은 허용. 챕터·레슨 간 어체 혼용은 검수 반려 사유.
- 수식·유도를 다룰 때도 친절함을 유지한다 — 유도의 각 스텝에 "왜 이 항이 나오는지"를 붙이고, 기호는 처음 쓸 때 정의한다.
- **나쁜 예**: "역전파는 연쇄법칙에 의해 $\delta^{(l)} = (W^{(l+1)})^T\delta^{(l+1)} \odot \sigma'(z^{(l)})$이다." — 압축·건조, 기호 미정의.
- **좋은 예**: "출력층의 오차가 앞 층으로 어떻게 전달될까요? 연쇄법칙을 한 층씩 적용해 봅시다. 먼저 $\delta^{(l)}$을 'l층이 최종 손실에 기여한 정도'로 정의하면 … (각 항의 의미를 짚으며 유도) … 이렇게 $(W^{(l+1)})^T$가 곱해지는 이유는 순전파에서 곱했던 가중치를 따라 오차가 거슬러 올라가기 때문입니다."
- (구 easy/master 이중 깊이 규칙은 2026-07-12 폐지 — 비유는 정의 선행·1:1 대응 등 math-track §2b 비유 원칙을 전 트랙 공통으로 따른다.)

## 2c. 수학 트랙 저작 — [references/math-track.md](references/math-track.md) [2026-07-07 개편]

**수학 레슨을 저작·수정·검수할 때는 반드시 `references/math-track.md`를 로드한다.** 핵심 요약:

- 깊이 = 리서치 배제, 실무·AI 엔지니어 충분 수준. 핵심 가치 = 수학적·기하학적 직관 경험("쉽게 풀어 설명하는 동영상을 보는 느낌").
- 본문 = `body.flow` [시각→설명] 교차 블록 흐름(text/visual/formula/code + **collapse(접기 영역, 2026-07-28)** 5종, content-schema §3.2). 접기는 심화·보충 묶음 전용 — 접힌 내용을 읽지 않아도 학습 목표에 닿아야 한다(핵심 개념 접기 반려, 깊이 1). 콘텐츠 축 ①개념 ②AI 연결 ③수학 vs 코드 표기 차이 ④코드 시연 ⑤실무 데이터 활용.
- 시각자료 = **[references/visualization-standard.md](references/visualization-standard.md)가 전 트랙 공통 정본**(경로 A/B/C 선택·디자인 토큰·상태 설계·상태 해설 문단 분리·`mathcheck` 검증). 수학 고유 규율은 math-track §4 — **기하 편중 교정**(행렬곱을 공간 shear로 그리지 않는다, 텐서는 실제 숫자 블록)과 **연속 조작 금지**(슬라이더·자유 입력 대신 상태 2~4개로 이산화).

> **레거시(2026-07-06 정리 카드 체계) — math 신규 사용 중단**: `summary`(one_liner·formulas·cautions·symbols·narrative)와 `code_illustration`은 수학 신규 저작에서 쓰지 않는다 — 공식 정리는 flow의 `formula` 블록, 코드는 `code` 블록으로 통합(세부 저작 규칙은 이관되어 math-track.md §2에 보존). 기존 데이터는 재저작 시 이관(매핑표: math-track.md §6), 그때까지 렌더 폴백·게이트(§8-11·11-1·12) 유지. 비수학 트랙에서 정리 카드가 필요해지면 content-schema §3.1을 따른다.

## 2d. 프로그래밍·데이터 트랙 저작 — [references/programming-data-track.md](references/programming-data-track.md) [2026-07-19 신설]

**프로그래밍·데이터 트랙 레슨(파이썬·환경/git·에러/검증·numpy·pandas·SQL·EDA·파이프라인)의 개념 본문을 저작·수정·검수할 때는 반드시 `references/programming-data-track.md`를 로드한다.** 핵심 요약:

- 목표 역량 = AI 코딩 에이전트와 협업하는 데이터 실무자(요청 설계→결과 읽기→검증 루프). 깊이 축은 수식이 아니라 엣지케이스 감각(조용한 버그·환경 에러·누수).
- 본문 = math-track §2·§2b 골격 상속(훅 TL;DR·소제목·구분선·흔한 오해→마무리), 기본 리듬은 [시각→설명]이 아니라 **[코드→출력→해설]**. formula 블록 기본 0개.
- code 블록 = 실행 검증 가능한 것만(python/SQL-sqlite 재현), 에러·traceback도 실측 재현. 환경 의존 출력(pip·git·API)은 code 블록 금지 — text fenced code(예시 표기) 또는 시각자료.
- 고유 표준: AI 협업 대화 예시 규약(**[요청]**/**[AI 응답(예시)]** 라벨·나쁜/좋은 요청 짝 제시), 시각자료 표현 매핑(터미널·diff·표·파이프라인 — 기하 은유 금지). 목차 정본·슬러그·수학 트랙 역할 분담은 문서 §2.
- 실습 셀 규격은 subjects/01이 정본 — 트랙 문서 §7은 장별 배치 가이드(1·10장 개념 전용, 억지 코드 셀 금지)만 담당.

## 2a. 실습(코드) 구성 체계 — 구현 배열·역할 3층·과목별 스택 [3차 개정 2026-07-12]

**고정 축은 프레임워크가 아니라 역할 3층이다**: 원리(scratch, 결정적 개념만) / 실무 표준 스택(practice, 과목별) / Production Lens(응용 섹션). "numpy·pytorch 고정 병기"(구 계약)는 딥러닝 계열에만 맞으므로 폐기 — 셀은 `implementations[]` 1개 이상을 갖는다(content-schema §4.0 정본).

- **순차 배치가 기본**: 원리 셀과 실무 셀은 학습 목표가 다르므로 **별도 셀**로 흐름 속에 순서대로 배치한다(원리 → 실무). 구현 1개짜리 셀.
- **탭 병기는 셀 단위 1:1 대응일 때만**: 두 구현이 같은 학습 목표·같은 입출력 의미의 셀을 각자 완결되게 표현할 때(예: ④DL 학습 루프 numpy↔pytorch, ①벡터화 python↔numpy). 코드는 실제로 다르게 — 형식적 복붙 금지. 탭 셀은 notes.md 사유 기록 + 검수 승인(게이트 warning).
- **원리(scratch) 구현은 결정적 개념 화이트리스트에만**: 벡터화(①)·경사하강/손실(③)·역전파/학습 루프/어텐션(④)·reparam/noise schedule(⑦)·Q-learning(⑧ — 원리 비중 예외 과목)·행렬분해(⑨). 소유 과목 외 중복 저작 금지(참조로 연결 — 멀티뷰/F-REFVIEW-001). 억지 스크래치(sklearn 재현 등)는 반려.
- **스택은 등록 enum**(content-schema §4.0). 과목별 사용 스택·셀 구성·문항 포인트는 **과목 가이드 필독**:

| 과목 | 가이드 |
|------|--------|
| ① 프로그래밍·데이터 | [references/subjects/01-programming-data.md](references/subjects/01-programming-data.md) (실습 셀) + [references/programming-data-track.md](references/programming-data-track.md) (개념 본문 트랙 표준 — 2026-07-19 신설) |
| ② 수학 | [references/math-track.md](references/math-track.md) (기존) |
| ③ 머신러닝 | [references/subjects/03-machine-learning.md](references/subjects/03-machine-learning.md) |
| ④ 딥러닝 | [references/subjects/04-deep-learning.md](references/subjects/04-deep-learning.md) |
| ⑤ LLM·에이전트 | [references/subjects/05-llm-agents.md](references/subjects/05-llm-agents.md) |
| ⑥ CV·멀티모달 | [references/subjects/06-cv-multimodal.md](references/subjects/06-cv-multimodal.md) |
| ⑦ 생성형 | [references/subjects/07-generative.md](references/subjects/07-generative.md) |
| ⑧ 강화학습 | [references/subjects/08-reinforcement-learning.md](references/subjects/08-reinforcement-learning.md) |
| ⑨ 추천·GNN | [references/subjects/09-recsys-gnn.md](references/subjects/09-recsys-gnn.md) |
| ⑩ 배포·운영 | [references/subjects/10-deploy-ops.md](references/subjects/10-deploy-ops.md) |

- **실행 계층 전면 STATIC**(REAL 셀 MVP 제거 — 2026-07-12b): 모든 출력은 저작 시점에 확정된 정적 출력이다. `static_output`(평문, **항상 필수**)에 더해, 표·그림은 **typed output `outputs[]`**로 저작한다(§4.5 확정 2026-07-29 — `stream|table|image|error`). **출력 재현성 규칙** — 수치·이미지·테이블은 시드 고정 실측값 + 재현 소스 커밋(`outputs/src/{cell_id}.py`, `source`로 선언). 이미지는 `.webp`/`.png` **파일 참조**(data URI 금지, GIF 금지). *(`is_illustrative`는 MVP 실행 0에서 셀별로 값이 갈리지 않아 P-Gate 유예 — §4.5.)*
- [향후 고도화 — AI 컴파일러] LLM 시뮬레이션 단계에서 stack이 cache_key 축이 되고 골든이 부활한다(§3).

## 3. [향후 고도화 — AI 컴파일러] 셀 classification 태깅 (명세 §3.1)

> AI 컴파일러는 로드맵 **최후방 게이트 페이즈**다(MVP 제외, 리텐션 ≥ 기준 시 착수). **[MVP] 셀은 `classification`이 불필요하다** — 검증=슬롯 매칭, 출력=`static_output`. 아래는 LLM 시뮬레이션 단계에서만 부활한다(내용 보존).

각 코드 셀에 올바른 분류를 부여한다 — 이것이 실행 엔진 라우팅과 비용을 결정한다:

| 분류 | 저작 시 용도 |
|------|------|
| **REAL** | import, 데이터 로딩, numpy 연산, shape 출력, matplotlib 시각화 — 샌드박스 실제 실행. 가볍고 안전하게 |
| **SIMULATE** | `model.train()`, forward/backward, 추론 루프, ONNX/TensorRT — LLM 시뮬레이션 |
| **HYBRID** | 데이터 준비(실제) + 학습(시뮬)이 한 셀에 섞임. 가능하면 셀을 분리해 단순화 |
| **DETERMINISTIC** | `summary()`, param/shape 계산 — 수식 엔진(LLM 0). 적극 활용해 비용 절감 |

저작 원칙: **DETERMINISTIC/REAL로 처리 가능한 것을 SIMULATE로 만들지 않는다.** shape·param·summary는 결정론 경로로 가게 설계하면 골든 생성·실행 원가가 낮아진다. 분류는 셀 기본값을 두되 **프레임워크별 오버라이드**가 가능하며(§2a), `golden_required`는 이 분류에서 파생되어 둘이 정합해야 한다(게이트 교차검증).

## 4. 블록 배치형 빈칸 채우기 — 2축 난이도 + 시스템 순차 졸업 [변경됨]

[MVP] 실습은 **블록 배치형 빈칸 채우기(Parsons)**다. 셀 코드 일부를 빈칸(슬롯)으로 비우고, 셀 하단에 제시된 코드 **블록**을 클릭/배치해 채운다. 검증은 **슬롯 매칭(결정론, 실행 불필요)**이다('객관식/보기 중 택1'이 아니라 블록을 올바른 위치·순서로 배치하는 방식 — 이 용어를 쓰지 말 것). 같은 학습 목표를 두 직교 축으로 3변형(easy/medium/hard) 저작한다:

- (a) **재구성량** = 빈칸(슬롯) 수.
- (b) **변별 난이도** = 오답 블록(`distractors`) 유무.

| 난이도 | (a) 빈칸 | (b) 오답 블록 | 힌트 | 배치 동작 |
|--------|----------|--------------|------|-----------|
| **easy** | 일부 셀만 빈칸 | **없음(정답 블록만)** | 각 빈칸 주석 힌트 | 정답 블록을 올바른 순서로 배치 |
| **medium** | 빈칸 수 증가 | **포함(정답 N + 오답 N = 2N)** | 축소 | 변별 배치 |
| **hard** | 셀 전체 빈칸 | **없음(정답 블록만)** | 없음 | 전체 순서 재구성 |

> **주의(오해 방지):** easy·hard에 오답 블록이 없는 것은 **의도된 설계이지 누락이 아니다.** 변별 난이도 축(b)은 medium에서만 작동하고, hard의 난이도는 재구성량 축(a — 셀 전체 빈칸)에서 온다. "hard에 오답이 없다"를 실수로 읽지 말 것.

- **셀 변형 저작 필드**(각 변형에 저작): `full_solution`(항상, 빈칸 없는 전체 정답 코드) + `slots`(항상, 빈칸 위치·정답 토큰) + `block_split`(항상, 배치 가능한 정답 블록 분할) + `distractors`(**medium만**, 오답 블록) + `static_output`(항상, 정적 기대출력 LLM 0) + `reveal_on_complete`(항상; easy=`false` 항상 표시, medium/hard=`true` 정답 구성 시 공개) + `hints`(easy 위주). 필드명은 content-schema §4.1과 일치시킨다.
- 변형은 **동일한 학습 목표와 동일한 `full_solution` 정답 동작**을 가져야 한다(난이도는 두 축으로만 다름). **변형 수 정책(2026-07-12)**: `role:"practice"` 구현 = 3변형 필수, `role:"scratch"` 구현 = easy·medium 2변형까지 허용(hard 생략 시 notes 기록, 서빙은 medium 폴백) — 파이프라인 단계 2가 검증한다.

**난이도 운영 = 시스템 순차 졸업**(easy → medium → hard). 단일 학습 경로이며 유저가 임의로 고르는 토글이 아니다. easy는 숙련자가 빠르게 통과하도록 가볍게 설계해 초반 이탈을 줄인다. 이는 개념 본문(`body`)과는 **별개 축**임에 유의한다.

### 4-graduation. 졸업 가능(graduation-ready) 저작 원칙

`full_solution` + `slots` + `block_split`을 **항상** 저작하므로, 향후 AI 컴파일러 연동 시 **추가 제작 없이** '블록 배치 → 빈칸 직접 타이핑 → 셀 전체 작성' 모드로 무비용 확장된다. MVP는 블록 배치 모드만 제공한다. 구현 배열 계약(content-schema §4.0)과 개념 본문 계약(`body` 단일 본문)은 유지한다.

## 4-block. 블록 분해(block decomposition) 가이드 [신규]

`full_solution`을 어떻게 빈칸(slots)·블록(`block_split`)·오답(`distractors`)으로 쪼개느냐가 블록 배치형 실습의 핵심 저작 기술이다.

1. **full_solution을 먼저 완성한다**: 빈칸 없는 전체 정답 코드를 결정론적으로 작성(고정 seed 전제). 이것이 검증·졸업·`static_output`의 기준점이다.
2. **의미 단위로 블록 경계를 긋는다**: 한 블록 = 학습자가 "한 결정"으로 인식하는 단위(예: `grad = backward(loss)` 한 줄, `nn.Conv2d(3, 32, 3)` 한 호출 인자 묶음). 토큰을 잘게 쪼개 퍼즐로 만들지 말 것 — 학습 목표가 드러나는 최소 의미 단위로.
3. **빈칸(slots)을 고른다**: 셀의 학습 포인트에 해당하는 블록을 비운다. easy=핵심 1~2개 슬롯만, medium=주요 로직 슬롯 증가, hard=셀 전체를 슬롯으로(전 블록 재배치). `block_split.blocks`를 정답 순서로 결합하면 `slots` 정답 토큰을 포함해 `full_solution`을 재구성해야 한다(단계 2 정합 단언).
4. **medium 오답 블록(distractors)을 설계한다**(medium만): 정답 N개당 오답 N개(총 2N). 오답은 **흔한 오개념을 재현**해 변별력을 갖게 한다 — `backward`↔`forward`, `-=`↔`+=`, 잘못된 축/차원, 잘못된 활성화 등. 무의미한 더미가 아니라 "그럴듯하지만 틀린" 블록이어야 한다(오답을 고르는 순간이 곧 학습 포인트).
5. **easy/hard에는 distractors를 두지 않는다**(정답 블록만). easy는 주석 힌트로, hard는 전체 재구성량으로 난이도를 만든다.
6. **static_output을 확정한다**: 정답 구성 시 표시할 정적 기대출력을 데이터셋·모델에 맞게 현실적으로 작성(CIFAR-10 ~80%대 등). 비현실 수치 금지(게이트 반려). easy는 `reveal_on_complete:false`(항상 표시), medium/hard는 `true`(정답 구성 시 공개).

## 4a. 시각자료 — 전 트랙 공통 표준 [2026-07-27 v3.1 트랙 중립 승격]

**시각자료를 만들거나 고칠 때는 트랙과 무관하게 [references/visualization-standard.md](references/visualization-standard.md)를 로드한다.** 그 문서가 설계-우선 4질문 · **경로 A/B/C 선택** · 표현 매핑(math·ml·programming·nlp·cv) · 디자인 스펙 · 상태 설계 · 상태 해설 문단 분리 · 워크플로 · 검수 체크의 정본이다. 디자인 정본은 `tools/viz/DESIGN.md` v3.1, 등록 규범은 content-schema §6.2.

핵심만 요약하면:

- **출력은 트랙·정적/조작 구분 없이 `visualizations/{viz_id}.html` 자체완결 파일 하나**다(인라인 HTML 문자열 금지). `index.json`에 `type:"interactive"` + `asset` + `sandbox`로 등록하고 `bound_section`으로 1:1 바인딩한다.
- **고르는 것은 "그리는 도구"뿐이다** — 자유 배치 도식은 경로 A(`template2d.html`), 수치 플롯(막대·축·곡선·산점·등고선)은 **경로 C**(`tools/viz/mplsvg.py` — matplotlib을 그려 토큰화 SVG로 내보냄), 3D는 `plotly3d.py`. **플롯을 손좌표 SVG로 그리면 반려**다.
- **`type:"frames"`(webp)는 동결 레거시** — 신규 등록 금지. 금지 대상은 matplotlib이 아니라 webp 산출이다.
- 샌드박스: iframe `sandbox="allow-scripts"`만(no `allow-same-origin`), **외부 네트워크·CDN 금지**(모든 코드 인라인).
- 디자인: `:root`의 `--viz-*` 토큰만(인라인 hex 금지), **자산 안 텍스트는 한국어**(전문 용어 영문 병기 · 영어 원문은 `L()`/`data-en`/`*_en`에 보존, 2026-07-28), 수식은 MathML, 상태 버튼 `aria-pressed`, 결정론(`Math.random`·`Date.now` 금지).
- 숫자가 화면에 뜨면 `viz-math` 선언 + **`python3 tools/viz/mathcheck.py` exit 0**이 하드 게이트다.

**트랙별 차이는 두 가지뿐이다.** ① **연속 조작(슬라이더)은 ml 트랙만 허용** — math·programming·nlp·cv는 유한 상태 2~4개로 이산화한다. ② 트랙 고유 표현 매핑은 각 트랙 레퍼런스(math-track §4·ml-track §6·programming-data-track §6)에 있다. nlp·cv는 트랙 레퍼런스가 없으므로 visualization-standard §3의 매핑을 그대로 쓴다.

## 4b. 응용 예제·아키텍처 (모델 레슨 한정)

`is_model_lesson` 레슨(기초를 넘어선 실제 모델)은 `applied.json`에 **응용 예제 + 시스템 아키텍처**를 저작한다. 기초 레슨은 생략한다.

> **[변경됨 2026-07-12] Production Lens 매핑:** `applied.json`은 사업전략 v1.1의 **Production Lens**(모델이 실제 서비스에서 어떻게 쓰이는지 보여주는 실무 응용 섹션 — XGBoost 신용평가/이탈예측 파이프라인, CNN 전이학습+ONNX/TensorRT 추론, LLM RAG, 추천 배치 추론 등)의 데이터 그릇이다. **모든 챕터에 저작하지 않는다** — 실무 연결이 명확한 챕터에만(콘텐츠 제작 부담 관리, 확정). C++/ONNX/TensorRT 심화는 기본 탭이 아니라 이 축으로만 등장한다. Pro 노출 정책은 렌더/권한 계층 소관.

- `applied_example`: 문제 정의·데이터셋(출처/라이선스/splits)·해결 파이프라인(`pipeline[]`, `ref_cells`로 셀 연결)·`expected_outcome`(현실 지표 범위)·`references`.
- `architecture`: 구조화 `nodes`/`edges`(정본) + 파생 `mermaid`. 블록빌더 DAG·성능 예측기가 재사용한다.

## 5. 셀 출력 저작 — [MVP] static_output / [향후] 골든

**[MVP]** 셀 출력은 저작 시점에 확정한 **정적 기대출력(`static_output`)**으로 표시한다(LLM 0, 런타임 생성 없음). 저작 시:

- 출력이 **현실적**이도록 설계: 데이터셋·모델에 맞는 합리적 지표(CIFAR-10 AlexNet ~80%대 등). 비현실적 기대값을 박지 않는다 — 자동 정합성 게이트(단계 2)가 반려한다.
- 학습 곡선이 **연속**되도록 셀 순서를 설계(이어지는 학습 셀은 loss가 이어서 감소). 셀 누적 상태를 전제로 `static_output`을 일관되게 배치.
- 노출 타이밍은 `reveal_on_complete`로: easy=`false`(항상 표시), medium/hard=`true`(정답 블록 구성 시 공개).

### 5.1 typed output `outputs[]` — 표는 표로, 그림은 그림으로 (§4.5 확정 2026-07-29)

`static_output`은 **평문 표현**이고 **항상 필수**다(폴백·대체텍스트·검색 텍스트). 평문으로 표현할 수 없는 출력은 형제 필드 `outputs[]`에 구조화해 저작한다 — **`outputs`가 있으면 그것이 렌더 정본**이다. 원소 타입은 `stream | table | image | error`이며 배열 순서 = 렌더 순서(한 셀이 출력 여러 개를 낼 수 있다). 전체 규격은 content-schema §4.5가 정본.

- **`outputs`는 선택이다. 기존 저작분은 수정 대상이 아니다** — 평문이 정답인 stream 출력에 억지로 구조를 씌우지 않는다. 전환 대상은 **표**(pandas `head()`·SQL 결과)와 **그림**(matplotlib)뿐이다.
- **표**: `columns` + `rows`(각 행 길이 == columns 길이). 필요하면 `index`(pandas 인덱스)·`dtypes`·`caption`·`truncated`. 파이프(`|`)로 표를 흉내 낸 평문은 표가 아니다.
- **그림**: `outputs/{cell_id}/{stack}-{n}.webp` **파일**로 커밋하고 `src`로 선언한다(data URI 금지). `alt` **필수**(빈 alt 반려 — 접근성), `width`/`height`는 내재 픽셀(레이아웃 박스 예약).
- **같은 그림을 easy/medium/hard 3변형이 공유한다** — 정답 동작은 난이도 불변이므로 파일을 3번 복사하지 않고 같은 `src`를 가리킨다.
- **재현 소스 커밋 필수**: `outputs/src/{cell_id}.py`를 함께 커밋하고 `source`로 선언한다. 재실행 시 동일 산출이 나오도록 `matplotlib.use("Agg")` · 명시 시드 · `figsize`/`dpi` 상수 고정 · `bbox_inches="tight"` 금지 · `facecolor="white"` 고정.
- **시각자료(§6)와 다르다**: viz는 토큰화 SVG(경로 C)로 테마에 반응하지만, 셀 출력은 **matplotlib이 실제로 그린 래스터** 그대로다. 셀 출력은 코드가 화면에 같이 있어서, 팔레트를 브랜드 토큰으로 치환하면 `color='tab:orange'`라 쓴 코드 옆에 coral 막대가 놓여 학습자를 속이게 된다. 다크 테마에서도 반전하지 않는다.

**[향후 고도화 — AI 컴파일러]** LLM 시뮬레이션 단계에서는 정답 셀이 골든 출력으로 고정되어 런타임 LLM 호출을 0으로 만든다(`static_output`을 골든으로 승격). 그때 정답 셀 코드는 **결정론적**(고정 seed)이어야 같은 입력이 같은 골든을 내며, 학습 곡선 연속성은 VKS 상태 누적을 전제로 한다.

## 6. 의도적 에러 셀 (디버깅 학습 — 교육적 핵심)

학습자가 디버깅을 배우도록 **의도적으로 버그가 있는 셀**을 둘 수 있다(명세 §3.4). 저작 시:

- 흔한 실수를 재현: 차원 불일치(shape mismatch), 미정의 변수, 잘못된 손실 함수 등.
- 셀 메타에 `intentional_error: true`를 표식한다 — 자동 게이트가 이를 정상 에러로 인식(아니면 단계 2에서 반려).
- [MVP] 에러 출력도 **정적 에러 출력(`static_output`)**으로 저작한다(실제 트레이스백 형태의 에러 텍스트를 그대로 표시 — 교육 포인트 보존).
- 좌측 개념/이어지는 셀에서 **에러의 원인과 수정법**을 다룬다. 에러를 내고 방치하지 않는다.

## 7. 출력 형식 (검수-준비 산출물)

저작 결과는 `content-pipeline`이 소비할 수 있는 형태로 `_workspace/content/{track}/{lesson_slug}/`에 저장한다(트랙=math/ml/nlp/cv). 정확한 스키마는 [docs/content-schema.md](../../../docs/content-schema.md). 파일 세트:
- `lesson.json`(매니페스트+메타: track·level L1~L5·prerequisites·tags·`is_model_lesson`·content_version·status), `concept.json`(전 트랙 단일 `body` — 신규는 `body.flow`; `depth.easy/master`는 2026-07-12 폐지·레거시 유예), `notebook.json`(셀×구현 배열(§2a — stack·role)×난이도 변형, 각 변형에 `full_solution`+`slots`+`block_split`+`distractors`(medium만)+`static_output`+`outputs?`(typed output §4.5)+`reveal_on_complete`+`hints`), `outputs/`(typed output image 에셋 + `src/{cell_id}.py` 재현 소스 — image 출력이 있을 때만), `applied.json`(모델 레슨만), `visualizations/`(index.json + 전 트랙 `{viz_id}.html` 자체완결 자산 — frames/·src/는 동결 레거시), `golden/`([향후 고도화 — AI 컴파일러] 단계 전까지 미사용, `static_output`로 대체), `notes.md`.
- 새 레슨은 `_workspace/templates/lesson-template/`를 복사해 시작한다.
- 정답 셀에는 기대 동작(`static_output`)을 명시하되 비현실적 수치는 박지 않는다(게이트가 검증).
- 저작 노트(`notes.md`)에 분류·난이도·본문 구조(`flow` 또는 레거시 body_md) 설계 의도를 1~2줄로 남기고, 수학 flow 섹션은 **콘텐츠 축 적용/생략 사유를 섹션별 1줄**로 기록한다(math-track.md §3 — 검수자 대조용).

## 후속 저작 (유지보수)

기존 레슨이 있으면 읽고 변경분만 수정한다. "난이도 보완"은 해당 변형(블록 분해·distractors·`static_output`)만, "최신 논문/뉴스 반영"은 해당 개념·셀만 갱신하고 `content_version` 증분이 재배포를 처리하게 한다. [MVP]는 결정론 슬롯 매칭이라 골든·캐시 무효화가 불필요하다([향후 고도화] 단계에서는 전면 재작성이 골든 재생성 비용을 키우므로 변경분만 수정).

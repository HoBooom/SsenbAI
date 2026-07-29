# 콘텐츠 품질 게이트 단언 (Quality Gate Assertions)

파이프라인 자동 게이트의 상세 단언. 이 게이트들이 콘텐츠의 테스트 스위트다. SKILL.md §2에서 조건부 로드.

> **[MVP]** 자동 게이트는 단계 2(Validate)뿐이다 — 검증=결정론 슬롯 매칭, 출력=`static_output`이므로 골든 생성·자동 정합성 단계가 없다. **[향후 고도화 — AI 컴파일러]** LLM 시뮬레이션 단계 착수 시 단계 3(Golden-Gen)·단계 4(Auto-Verify)가 부활한다(아래 내용 보존).

## 목차
1. 단계 2: Validate (구조 + 블록 정합) — [MVP]
2. [향후 고도화] 단계 3: Golden-Gen
3. [향후 고도화] 단계 4: Auto-Verify
4. 게이트 실패 처리
5. 사전 검수(content-reviewer)가 추가로 보는 것

---

## 1. 단계 2: Validate (구조 + 블록 정합 검증) — [MVP]

저작 산출물이 파이프라인을 탈 수 있는 형태인지 확인한다. 실패 시 즉시 반려.

**구조 단언:**
- **스키마**: 코스/레슨/셀이 계약(`shared-types.md`)의 필드를 만족. 필수 필드 누락 없음.
- **AST 파싱**: 모든 코드 셀의 `full_solution`이 해당 스택 문법으로 검증 가능 — python 계열 스택은 AST 파싱, `sql`은 SQL 파서, `dockerfile`/`yaml`/`cli`는 구문 린트(의도적 버그 셀은 예외 — `intentional_error: true` 표식).
- **구현 배열 정합 [3차 개정 2026-07-12]**: 모든 코드 셀에 `implementations[]` 1개 이상 존재·비어있지 않음 · 각 구현 `stack`이 등록 enum(content-schema §4.0)에 실재 · `role`이 `practice|scratch` · 구현 2개(탭 병기)면 **warning + notes.md 사유 존재**(셀 단위 1:1 판단은 검수) · 구현 3개+ 반려 · scratch 구현은 원리 화이트리스트 개념에만(위반 시 반려 — subjects/ 가이드 소유표 기준). 구 frameworks 키만 있으면 warning(이관 대상).
- **개념 본문 완전성 [2026-07-12 재개정 — 단일 본문]**: 전 트랙 — 모든 개념 섹션에 `body.flow`(신규 표준, content-schema §3.2)가 비어있지 않거나 `body.body_md`(레거시 유예)가 존재·비어있지 않음. **신규 저작에 `depth.easy/master`가 있으면 반려**(이중 깊이 폐지 — 이중학습 방지). 기존 depth 저작분은 레거시 유예 — `body` 없이 `depth`만 있으면 warning(재저작 시 단일 body 이관 대상 플래그). 구 depth_parity 단언 폐기.
- **viz 샌드박스**: 모든 시각화 에셋이 `sandbox`(allow-scripts, no allow-same-origin) 선언을 갖고, 외부 `http(s)://` 네트워크 참조가 없음.
- **viz 수학 정확도(15-4, 2026-07-27 신설 — DESIGN v3 §5)**: `python3 tools/viz/mathcheck.py _workspace/content/{track}/{slug}/visualizations` exit 0. 자산의 순수 JS(node 단독 실행)와 `claims[].ref`(sympy 독립 재계산)가 `tol` 안에서 일치해야 한다. 레거시 frames만 있는 디렉토리는 `--legacy-ok`.
- **모델 레슨 정합**: `metadata.is_model_lesson`이면 `applied.json`의 `applied_example`·`architecture`(nodes/edges)가 존재.
- **개념↔실습 정합**: 레슨에 좌측 개념과 우측 셀이 모두 존재(통합 학습 페이지 단위).

**블록 배치형 단언(content-schema §8과 동일):**
- **`full_solution` 존재 [3차 개정]**: 모든 구현의 존재하는 모든 변형에 `full_solution` 존재·비어있지 않음. 변형 수: `role:"practice"`=3변형 필수, `role:"scratch"`=easy·medium 필수(hard 생략 허용 — notes 기록, medium 폴백 서빙).
- **`block_split` ↔ `full_solution` 정합**: `block_split.blocks`를 정답 순서로 결합하면 `slots` 정답 토큰을 포함해 `full_solution`을 재구성함(불일치 시 반려).
- **`distractors`는 medium만**: easy·hard 변형에는 `distractors`가 없고 정답 블록만 존재. medium은 오답 수 = 정답 블록 수(총 2N).
- **`static_output` 존재 [3차 개정]**: 모든 구현·변형에 `static_output`+`reveal_on_complete` 존재(easy=false, medium/hard=true). **`outputs`가 있어도 이 단언은 완화되지 않는다**(§4.5 — `static_output`은 평문 표현·폴백·대체텍스트로 항상 필수).
- **`outputs` 형식·자산·재현 정합(존재 시 — 단언 8-1, §4.5 확정 2026-07-29)**:
  - **구조**(저장 API `validate_notebook`도 동일 검사): `outputs`는 **비어있지 않은 배열** · 각 원소 `type ∈ {stream, table, image, error}` · `stream`/`error`는 `text`가 비어있지 않은 문자열(`ename`/`evalue`는 있으면 문자열) · `table`은 `columns` 1개+ 문자열 배열 + `rows`의 **모든 행 길이 == columns 길이**(직사각) + 셀 값이 `string|number|boolean|null` + (있으면) `index` 길이 == rows 길이 · `dtypes` 길이 == columns 길이 · `truncated.rows_total` 음이 아닌 정수 · `image`는 `src`/`source`가 상대 경로 형식(`^[A-Za-z0-9][A-Za-z0-9._/-]*$`, `..` 미포함)·확장자 `.webp|.png` / `.py` + `alt` 비어있지 않음(**접근성 — 빈 alt 반려**) + `width`·`height` 양의 정수.
  - **자산·재현**(발행 게이트 전용): `outputs/{src}` 파일 실재 + **선언 `width`/`height`가 실제 이미지 픽셀 크기와 일치** + `outputs/{source}` 재현 소스 실재 + 그 소스가 `matplotlib.use("Agg")` 선언·무시드 난수(`random.`/`np.random.`)·`datetime.now`/`time.time` 미사용.
  - **`outputs/` 트리에 `.gif` 존재 시 반려**(GIF 금지를 `outputs/`로 확장).
  - `outputs` 부재는 통과(선택 필드 — 기존 저작분 무영향).
  > **검증 2계층 이유**: 저장 API가 개발자 워킹트리의 바이너리 유무로 422를 내면 안 되고, 반대로 발행이 깨진 `<img>`를 학습자에게 내보내면 안 된다. 바이트 동일 재현은 matplotlib 버전 종속이라 단언하지 않는다(규율이지 게이트가 아니다).
  > *(`is_illustrative`는 MVP 실행 0에서 셀별로 값이 갈리지 않아 P-Gate 유예 — §4.5.)*
- **2축 난이도 규칙**: easy=일부 빈칸·오답 없음, medium=빈칸 증가·오답 2N, hard=전체 빈칸·오답 없음·힌트 없음. (easy/hard 오답 없음은 정상 — 변별 축은 medium만, hard는 재구성량 축.)
- **졸업 가능성**: `full_solution`+`slots`+`block_split`이 모든 변형에 항상 존재(타이핑 모드 확장 보장).

**섹션 정리 카드·예시 코드 단언(content-schema §8-11·12, 2026-07-06 신설 — 선택 필드, 존재 시에만 강제):**
- **`summary` 형식**: 존재 시 `one_liner`가 비어있지 않음 + 각 `formulas[].katex`가 KaTeX로 파싱 가능 + 각 `symbols[].{sym,meaning}` 존재 + `media`가 있으면 그 id가 `visualizations/index.json`에 실재(단, 정리 카드 렌더러는 media 미표시 — 대표 지정 메타데이터, 2026-07-06). `formulas[].note`·`formulas[].plain`·`cautions[]`·`symbols[].meaning` 산문 속 수식 조각은 `$...$`로 감싸야 함(달러 없는 생짜 TeX — `\^{`·`_{`·`\\` 패턴이 `$..$` 밖에 있으면 실패). **개념서 스타일(2026-07-06)**: `note`/`plain`/`cautions[]`는 구 단위로 짧아야 하고(긴 서술 문장 반려), `cautions`는 3개 이하, `plain`은 공식의 일상어 직역일 때만(억지 비유 반려). (부재는 통과.)
- **`summary.narrative` 형식(존재 시, 2026-07-06 신설 — What·Why·When·How 서사형 카드, content-schema §8-11-1)**: `what_md`·`why_md`·`when_md`·`how_md`·`recap_md` 5필드 모두 비어있지 않음 + `what_formulas[].katex` KaTeX 파싱 가능(순수식, `$` 없음) + 각 `what_formulas[].vars[].{sym,meaning}` 존재 + `*_md` 산문 속 수식 조각 `$...$` 래핑(생짜 TeX 반려) + ~습니다체(§2b) + **문답당 2~5문장 내**(본문 수준 장문 반려) + `recap_md` 1~3줄 + Why에 세 갈래(배우는 이유·이름의 유래·공식의 필연성)가 담겼는지, How가 유도 논리 흐름을 보이는지(결과 재진술만이면 반려). narrative가 있어도 `one_liner` 필수 유지. (부재는 통과 — 기존 표형 카드 렌더.)
- **`code_illustration` 형식**: 존재 시 `code`가 파이썬 AST로 파싱 가능 + `language=="python"` + `framework=="numpy"` + `explanation_md` 존재 + `static_output`이 있으면 문자열. 읽기 전용 정적 셀이므로 실행·골든 없음. (부재는 통과.)

> **⚠ §3.1 필드는 math 신규 저작에서 사용 중단(deprecated for math, 2026-07-07)** — 위 summary/narrative/code_illustration 단언은 **레거시 데이터 한정**으로 유지된다. 신규 math 저작은 아래 flow 단언을 따른다.

**수학 flow·frames 단언(content-schema §8-13~15, 2026-07-07 신설 — §3.2·§6.1):**
- **`flow` 형식(존재 시)**: 각 블록 `type`이 `text|visual|formula|code` 중 하나 · `text.body_md`·`visual.body_md` 비어있지 않음(**[시각→설명] 단위 — visual 아래 해설 필수**) · `visual.viz`가 `visualizations/index.json` 실재 id · `formula.katex` KaTeX 파싱 가능(순수식, `$` 없음) + `note`/`plain`/`vars[].meaning` 산문 속 수식 조각 `$...$` 래핑·구 단위 짧게 · `code.code` 파이썬 AST 파싱 가능 + `explanation_md` 존재 + `static_output`이 있으면 문자열 · 산문 어체 ~습니다체. **visual 블록 0개인 섹션은 warning**(반려 아님 — 검수 플래그).
- **flow-레거시 배타**: `flow`가 있는 섹션에 `body_md`(flow 밖)·`media`(body 직속)·`summary`·`code_illustration`이 함께 존재하면 반려(이중 렌더·혼합 모델 방지). 레거시 섹션(flow 부재)은 자동 유예 — 기존 단언들 그대로 적용.
- **`frames` 형식(viz `type:"frames"` 존재 시 — 동결 레거시, 신규 등록은 warning)**: `states` ≥1 · `default_state`가 states 실재 · 각 `frame` 파일 실재 + 확장자 `.webp|.png` · 각 `alt` 존재 · states ≥2면 각 `label` 존재 · `clips[].{from,to}` states 실재 + `asset` 파일 실재·확장자 `.webm|.mp4` · `frames.source`(`src/*.py`) 파일 실재. frames 타입에는 `asset`/`sandbox` 불요(HTML 계열은 viz 샌드박스 단언 그대로). **게이트는 Manim을 실행하지 않는다** — 산출물 실재·정합만 검증.
- **GIF 금지**: `visualizations/` 트리 전체에 `.gif` 파일 존재 시 반려(긴 GIF로 상태를 묶는 우회 차단 — 상태 점프·되돌아가기 보장).
- **[폐기 2026-07-27] ~~math HTML viz 신규 억제(warning)~~** — DESIGN v3에서 자체완결 HTML이 전 트랙 신규 표준이 되어 이 warning은 제거한다.
- **`frames` 신규 등록 억제(warning, 2026-07-27 신설 — 15-3)**: 새로 추가된 `type:"frames"` 항목에 warning 플래그. 기존 항목 수정·재렌더는 대상 아님. 신규는 content-schema §6.2 자체완결 HTML로 저작한다.
- **자산 규율(mathcheck 자동 검사)**: `:root` 밖 inline hex 0 · 외부 `https://` 0(`www.w3.org` 예외) · `Math.random`/`Date.now`/`new Date(` 0 · `<svg viewBox>` 존재 · 상태 버튼 `aria-pressed` 존재 · 3D는 자동 회전+⏸ 버튼 존재.

**[향후 고도화 — AI 컴파일러]** classification 정합: 각 셀의 `classification`(REAL/SIMULATE/HYBRID/DETERMINISTIC)이 AST 기반 자동 분류와 일치, 프레임워크별 `classification`과 `golden_required`가 정합(SIMULATE만 true). MVP 셀에는 적용하지 않는다.

### 문항 단언 (assessment.v1 — 2026-07-12 신설, content-schema §10)

`assessment.json`(레슨 퀴즈) 및 `_workspace/content/assessments/*.json`(진단 뱅크)에 적용:

- **17. 문항 형식**: `id` 전역 유일 · `usage`(diagnostic|lesson_quiz)/`item_type`(6유형)/`answer_format`(single_choice|multi_choice|block_placement)/`difficulty`(easy|medium|hard)가 enum에 실재 · `concept_tags` 1개 이상 + 각 태그가 커리큘럼 개념 사전에 실재 · `stem_md` 비어있지 않음 · 산문 ~습니다체·수식 `$...$` 래핑.
- **18. 정답 유일성·해설 완결성**: single_choice는 `correct:true` 정확히 1개(multi_choice는 1개 이상 + 문두 "모두 고르세요" 명시) · **모든 오답 option에 `explanation_md` 존재** · 종합 `explanation_md` 존재 · block_placement면 notebook.v1 변형 단언(블록 정합·distractors 규칙) 재사용.
- **19. 바인딩·커버리지 정합**: `binds_lesson`/`bound_section`이 있으면 실재 · `usage`에 lesson_quiz 포함 시 `bound_section` 필수 · `stimulus.code`는 AST 파싱 가능(`intentional_error` 예외) · **diagnostic 문항의 `concept_tags`·`binds_lesson`은 발행 콘텐츠 범위 내**(미발행 과목 태그 반려 — 추천 챕터 404 방지, MVP Beta=수학+①③④).

(문항 타당성 — 오답 매력도·변별력·암기형 여부 — 은 자동 단언이 아니라 사전 검수 §5 소관. 저작 표준: curriculum-authoring `references/assessment-authoring.md`.)

## 2. [향후 고도화 — AI 컴파일러] 단계 3: Golden-Gen (골든 생성)

> AI 컴파일러는 로드맵 최후방 게이트 페이즈다(MVP 제외). **MVP에서는 이 단계를 실행하지 않는다**(출력=`static_output`). 아래는 게이트 착수 시 적용(내용 보존).

`ai-compiler-engine` 엔진을 호출해 골든 출력을 생성한다. **재현성이 핵심** — 같은 입력은 항상 같은 골든을 내야 캐시·검수가 성립한다.

- 프레임워크(numpy/pytorch — tensorflow는 선택, 2026-07-12 기본 탭 제외) × 난이도(easy/medium/hard) × 고정 seed 조합마다 골든 생성. (SIMULATE 셀만 — REAL/DETERMINISTIC은 골든 불필요)
- 캐시 키 = `hash(normalize(code)+vks_digest+seed+difficulty+framework+content_version)`로 색인.
- 결정론 보정 계층을 반드시 통과한 출력만 저장(보정 전 raw LLM 출력 저장 금지).
- 생성 비용(tokens/cost)을 `llm_usage_logs`에 적재 — 콘텐츠 빌드 원가 가시화.
- 동일 콘텐츠 재빌드 시 골든이 바이트 동일해야 한다. 다르면 비결정성 버그(normalize·seed 누락)이므로 빌드 실패 처리.

## 3. [향후 고도화 — AI 컴파일러] 단계 4: Auto-Verify (정합성 단언)

> **MVP에서는 이 단계를 실행하지 않는다**(검증=결정론 슬롯 매칭). 아래는 게이트 착수 시 적용(내용 보존).

골든 출력이 수학적으로 옳은지 자동 검증한다. 하나라도 실패하면 검수 큐로 올리지 않는다. 단언은 **프레임워크 변형별**로 실행하되 현실 지표 상한은 데이터셋 기준(프레임워크 무관)으로 적용한다. 단언 항목(`ai-compiler-engine`의 보정 공식과 동일 기준):

- **shape 정합**: 모든 텐서 shape이 Conv/Pool 출력 공식 계산값과 일치. 불가능 shape(음수·0 차원) 없음. shape mismatch는 `intentional_error` 셀에서만 허용.
- **지표 범위**: 모든 정확도·F1 등이 `[0,1]` 이내 + 데이터셋·모델별 현실 상한 이하(예: CIFAR-10 AlexNet >90%면 실패).
- **loss 단조성**: 학습 곡선이 단조 감소 경향 + 소량 노이즈. 무작위 급등 없음. VKS history와 연속(이전 끝점에서 점프 없음).
- **param 일치**: `summary()`·param 카운트가 레이어별 공식 합산값과 일치.
- **timing 타당성**: 소요시간 추정이 device·배치·모델 크기에 비례하는 합리적 범위.
- **메타 완전성**: `meta.cache_hit`, `meta.llm_cost_usd`, 시뮬레이션 표식 필드 존재.

단언은 코드로 구현하여 CI에서 실행한다(반복 패턴이므로 스크립트화 권장 — 저작 때마다 동일 검증).

## 4. 게이트 실패 처리

- **[MVP]** 단계 2 실패 → 저작자에게 구체적 누락/오류를 반려(스키마·블록 정합·2축 규칙). `auto_check_result`에 실패 항목 기록. 저작자가 해당 셀/변형(블록 분해·distractors·`static_output`)을 수정 후 재제출.
- **[향후 고도화]** 단계 3 비결정성 → 빌드 실패. normalize/seed 구성을 점검.
- **[향후 고도화]** 단계 4 단언 실패 → 골든을 검수 큐에 올리지 않고 `auto_check_result`에 실패 항목을 기록해 반려.
- 실패는 사일런트로 넘기지 않는다 — 어떤 단언이 왜 실패했는지 `파일/셀:항목` 단위로 보고.

## 5. 사전 검수(content-reviewer)가 추가로 보는 것

[MVP] 자동 게이트(단계 2)는 *구조·블록 정합*만 본다. `content-reviewer` 에이전트는 사람 검수 **전에** *교육적* 품질 + 블록 설계 품질을 사전 심사한다:

- **블록 정합·졸업 가능성**: `block_split`↔`full_solution` 재구성이 자연스러운가, `slots`가 학습 포인트에 놓였는가, `full_solution`+`slots`+`block_split`이 항상 존재해 타이핑 모드로 졸업 가능한가.
- **distractor 변별 품질**(medium): 오답 블록이 흔한 오개념을 재현해 변별력이 있는가(무의미한 더미가 아님). 정답 N개당 오답 N개(2N).
- **static_output 품질**: 정적 기대출력이 데이터셋·모델에 맞게 현실적인가(비현실 수치 없음). `reveal_on_complete` 타이밍이 난이도에 맞는가(easy=`false`, medium/hard=`true`).
- **2축 난이도 적정성**: 재구성량(빈칸 수)·변별(오답 유무)이 easy→medium→hard 순차 졸업에 맞게 단계적인가. easy/hard 오답 없음이 의도된 설계임을 확인(누락으로 반려하지 말 것).
- **오개념 위험**: 출력·서술이 흔한 오개념을 심거나 강화하지 않는가.
- **개념↔실습 정합**: 좌측 개념이 우측 셀에서 실제로 블록 배치로 체화되는가(개념 따로 코드 따로 아님).
- **에러 셀의 교육 가치**: 의도적 에러 셀의 정적 에러 출력이 디버깅 학습에 유효한 형태인가(진짜 트레이스백 형태).
- **수학 flow 구성 품질(§3.2, 2026-07-07 신설)**: ① **[시각→설명] 교차 리듬** — 긴 text 블록 연속(글 벽)·visual 블록 연속(시각 벽)은 반려, 시각자료마다 아래 해설이 그 시각자료를 **실제로** 해설하는가(무관한 산문이면 반려) ② **깊이 적정** — 리서치 수준 전개(엄밀 증명·논문 세부)는 반려, 실무·엔지니어 활용에 충분한 깊이 + 수학적·기하학적 직관 경험이 담겼는가("쉽게 풀어주는 동영상을 보는 느낌") ③ **콘텐츠 축 커버리지** — ①개념 ②AI 연결 ③수학 vs 코드 표기 차이 ④코드 시연 ⑤실무 데이터 활용이 해당하는 만큼 다뤄졌는가, 생략된 축은 `notes.md`의 섹션별 사유와 대조(사유 없는 누락 반려, 억지 적용도 반려) ④ formula/code 블록이 §3.1 이관 규칙(구 단위·`$...$` 래핑·소규모 결정론·static_output 실제 실행 일치)을 지키는가.
- **수학 가독성 리듬(math-track §2b, 2026-07-09 신설 — readability-pilot 확정)**: ① **도입 훅** — 섹션 첫 블록이 `> <span data-color="emphasis">**왜 배우나요?**</span> …` + `**AI 어디에 쓰이나요?**` 콜아웃인가(누락 반려, 라벨 emphasis 스팬 누락은 warning) ② **소제목 분할** — 본문이 `### 소제목` 독립 블록으로 2~4개 의미 단위로 나뉘는가(소제목 없는 장문 연속 = 글 벽 반려), 소제목이 비유에 기대지 않고 개념 중심인가 ③ **구간 정리** — `> **한 줄 정리**` 콜아웃이 핵심 단위에 2개 내외(종합 섹션 0~1, 남발 반려) ④ **블록 분리** — 산문 text 블록에 `###`/`>` 혼입 시 반려(독립 블록 강제 — 인라인 편집성) ⑤ **비유 원칙** — 정의 선행(비유가 정의 대체 시 반려), 섹션당 비유 1개·1~2문장(이중 비유 반려), 1:1 대응 명시 + 수학 용어 착지 문장, 의인화·이야기 확장 반려 ⑥ 분량 — 리듬 도입이 분량 증가로 이어졌는지(중복 정리 여부) 확인.
- **섹션 구성 표준(math-track §2, 2026-07-16 신설)**: ① "수학 표기 vs 코드 표기" 식 혼합 소제목 반려 — 개념(정의·공식) 소제목 선행 + `### 코드로 확인하기` 분리 구성인가 ② 코드 블록이 개념 파지에 실제로 기여하는가 — 서사·연결 섹션의 억지 코드 반려, **코드 0개 섹션은 허용**(반려 아님) ③ 시각자료가 소제목 단위 난점마다 배치됐는가 — "섹션당 1개" 기계 배치는 난점 스캔(§4.0 notes.md) 부실 신호, 설명 진전마다 필요한 만큼 0~N개(2.5 레퍼런스: 한 섹션 3개).
- **시각자료 설계-우선·디자인 스펙(visualization-standard.md — 전 트랙 공통 정본, 2026-07-27 승격)**: ① 렌더 전 설계(학습자 난점 진단·표현 선택+근거·스토리보드)가 notes.md에 있는가 ② 표현이 유형에 맞는가(visualization-standard §3 매핑 — 행렬곱=숫자 격자 계산구조 O / 공간 shear X, 텐서=실제 숫자 블록 O / 추상 벡터 X, 기하 변환은 정말 최선일 때만) ③ 디자인 스펙(visualization-standard §4·tools/viz/DESIGN.md) 준수 — **자산 안 텍스트는 한국어**(2026-07-28 전환 — 전문 용어는 영문 병기, 영어 원문은 `L()`·`data-en`·`label_en`/`alt_en`에 보존. 라벨이 길어져 그림을 밀어내면 반려), 각진 형태(둥근 모서리 반려), 정사각 격자, 고대비 굵은 테두리, 강조 위계, **가운데 정렬**(콘텐츠가 프레임 좌우로 치우치면 반려 — xlim/ylim을 주 그래픽 중심 대칭으로, 잉크 bbox 좌우 여백 대칭 확인) ④ 수학 정확도(Python 계산값·실제 반복·참 밀도 등, 손그림 근사 반려) ⑤ **[개정 2026-07-27 — DESIGN v3] 자체완결 HTML(SVG/CSS/vanilla JS) + `tokens.css` 인라인 사용**(webp `frames` 신규 저작 반려). 수식은 MathML, 수치는 `viz-math` 선언 + `mathcheck` 통과. ⑥ **[신설 2026-07-27 — DESIGN v3.1 §4.5·§7 경로 선택]** 막대·축·눈금·곡선·산점·등고선을 **손좌표 SVG로 그렸으면 반려**하고 경로 C(`tools/viz/mplsvg.py` — matplotlib → 토큰화 SVG)로 돌린다. 반대로 박스&화살표 도식을 matplotlib으로 억지 배치한 것도 반려(경로 A가 맞다). 생성 경로(B·C)는 `src/{viz_id}.py` **재실행 결과가 커밋된 `.html`과 동일한지**까지 확인한다.
- **frames 시각자료 품질(§6.1 — 동결 레거시 자산 유지보수 시에만 적용)**: 상태 설계가 학습 포인트(비교·전환·겹침)를 담는가(불필요한 다중 상태·상태 1개로 충분한데 쪼갬은 반려), `label`이 상태를 명확히 말하는가, 프레임이 `src/*.py` 소스와 정합하는가(소스 없는 프레임·소스와 다른 프레임 반려), 디자인 정합(화이트 캔버스·ink `#1d1d1f`·단일 블루 `#0066cc` — 렌더 이미지는 육안 확인), **[개정 2026-07-27] 신규 `frames` 등록은 반려** — 해당 절을 손대면 그때 §6.2 HTML로 이관한다(일괄 변환 금지).
- **자체완결 HTML 시각자료 품질(§6.2, 2026-07-27 신설)**: 상태가 학습 포인트를 담는가(상태 1개로 충분한데 쪼갬·의미 없는 다중 상태는 반려) · 버튼 라벨이 상태를 명확히 말하는가 · `aria-label`이 그림 내용을 1문장으로 서술하는가 · 토큰만 쓰는가(`:root` 밖 hex 반려) · 수식이 MathML인가(이미지로 구운 수식 반려) · `viz-math` 선언의 `ref`가 **JS를 옮겨 적은 식이 아니라 정의에서 다시 세운 식**인가(같은 실수를 두 번 하는 것을 막는 핵심 검수 항목) · `mathcheck` 통과 · `sandbox.max_height_px`가 실측 렌더 높이를 담는가.
- **정리 카드 품질(수학 §3.1) [레거시 데이터 한정]**: `one_liner`가 개념을 정확히 1문장으로 담는가, `formulas`가 본문 핵심 공식과 정합하는가, `symbols`가 본문에 실제 등장한 기호만인가(과잉·누락 없음), `media` 대표 시각자료가 그 개념을 잘 나타내는가. (math 신규 저작에서 summary/narrative 발견 시 반려 — flow로 통합할 것.)
- **예시 코드 품질(수학 §3.1) [레거시 데이터 한정]**: `code`가 개념을 정직하게 구현하는 소규모·결정론 코드인가(억지 코드화 아님), `static_output`이 그 코드 실제 실행 결과와 일치하는가, `explanation_md`가 코드↔공식 매핑을 짚는가. (신규는 flow의 `code` 블록에 동일 기준 적용.)

[향후 고도화 — AI 컴파일러] 게이트 착수 시 골든 출력의 수학적 정합성(단계 4 통과)·서술 자연스러움(로그가 실제 학습 로그처럼 읽히는가)도 사전 심사에 추가된다.

사전 심사 결과는 `review_tasks.notes`에 첨부하여 사람 검수자의 부담을 줄인다. **최종 사인오프는 사람**이다(NFR 100% 사람 검수) — 에이전트는 검수 큐 품질을 높일 뿐 사람을 대체하지 않는다.

### 문항(assessment) 사전 검수 추가 항목 (2026-07-12)

암기형 문항(정의 재인만 측정) · 명백히 틀린 오답(변별력 없음) · 정답 티나는 선택지(정답만 유독 길거나 구체적) · 오답 해설 부실(왜 아닌지 없음) · concept_tags 오매핑(추천 정확성 직결) · 진단 뱅크 커버리지(6유형·영역 분포 — assessment-authoring.md §6 대조).

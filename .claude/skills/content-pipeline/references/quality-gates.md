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
- **AST 파싱**: 모든 코드 셀의 `full_solution`이 파이썬으로 파싱 가능(의도적 버그 셀은 예외 — 메타에 `intentional_error: true` 표식).
- **3프레임워크 완전성**: 모든 코드 셀에 `numpy`·`pytorch`·`tensorflow` 변형이 모두 존재·비어있지 않음.
- **이중 깊이 완전성**: 모든 개념 섹션에 `depth.easy`·`depth.master`가 존재·비어있지 않음. 예외는 `depth_parity:false` 표기 시에만 허용.
- **viz 샌드박스**: 모든 시각화 에셋이 `sandbox`(allow-scripts, no allow-same-origin) 선언을 갖고, 외부 `http(s)://` 네트워크 참조가 없음.
- **모델 레슨 정합**: `metadata.is_model_lesson`이면 `applied.json`의 `applied_example`·`architecture`(nodes/edges)가 존재.
- **개념↔실습 정합**: 레슨에 좌측 개념과 우측 셀이 모두 존재(통합 학습 페이지 단위).

**블록 배치형 단언(content-schema §8과 동일):**
- **`full_solution` 존재**: 모든 코드 셀의 모든 변형(easy/medium/hard)에 `full_solution`이 존재·비어있지 않음.
- **`block_split` ↔ `full_solution` 정합**: `block_split.blocks`를 정답 순서로 결합하면 `slots` 정답 토큰을 포함해 `full_solution`을 재구성함(불일치 시 반려).
- **`distractors`는 medium만**: easy·hard 변형에는 `distractors`가 없고 정답 블록만 존재. medium은 오답 수 = 정답 블록 수(총 2N).
- **`static_output` 존재**: 모든 코드 셀의 모든 변형에 `static_output`과 `reveal_on_complete`가 존재(easy=`false`, medium/hard=`true`).
- **2축 난이도 규칙**: easy=일부 빈칸·오답 없음, medium=빈칸 증가·오답 2N, hard=전체 빈칸·오답 없음·힌트 없음. (easy/hard 오답 없음은 정상 — 변별 축은 medium만, hard는 재구성량 축.)
- **졸업 가능성**: `full_solution`+`slots`+`block_split`이 모든 변형에 항상 존재(타이핑 모드 확장 보장).

**[향후 고도화 — AI 컴파일러]** classification 정합: 각 셀의 `classification`(REAL/SIMULATE/HYBRID/DETERMINISTIC)이 AST 기반 자동 분류와 일치, 프레임워크별 `classification`과 `golden_required`가 정합(SIMULATE만 true). MVP 셀에는 적용하지 않는다.

## 2. [향후 고도화 — AI 컴파일러] 단계 3: Golden-Gen (골든 생성)

> AI 컴파일러는 로드맵 최후방 게이트 페이즈다(MVP 제외). **MVP에서는 이 단계를 실행하지 않는다**(출력=`static_output`). 아래는 게이트 착수 시 적용(내용 보존).

`ai-compiler-engine` 엔진을 호출해 골든 출력을 생성한다. **재현성이 핵심** — 같은 입력은 항상 같은 골든을 내야 캐시·검수가 성립한다.

- 프레임워크(numpy/pytorch/tensorflow) × 난이도(easy/medium/hard) × 고정 seed 조합마다 골든 생성. (SIMULATE 셀만 — REAL/DETERMINISTIC은 골든 불필요)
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

[향후 고도화 — AI 컴파일러] 게이트 착수 시 골든 출력의 수학적 정합성(단계 4 통과)·서술 자연스러움(로그가 실제 학습 로그처럼 읽히는가)도 사전 심사에 추가된다.

사전 심사 결과는 `review_tasks.notes`에 첨부하여 사람 검수자의 부담을 줄인다. **최종 사인오프는 사람**이다(NFR 100% 사람 검수) — 에이전트는 검수 큐 품질을 높일 뿐 사람을 대체하지 않는다.

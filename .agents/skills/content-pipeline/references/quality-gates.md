# 콘텐츠 품질 게이트 단언 (Quality Gate Assertions)

7단계 파이프라인의 자동 게이트(단계 2~4) 상세 단언. 이 게이트들이 콘텐츠의 테스트 스위트다. SKILL.md §2에서 조건부 로드.

## 목차
1. 단계 2: Validate
2. 단계 3: Golden-Gen
3. 단계 4: Auto-Verify
4. 게이트 실패 처리
5. 사전 검수(content-reviewer)가 추가로 보는 것

---

## 1. 단계 2: Validate (구조 검증)

저작 산출물이 파이프라인을 탈 수 있는 형태인지 확인한다. 실패 시 즉시 반려(골든 생성 비용 발생 전 차단).

- **스키마**: 코스/레슨/셀이 계약(`shared-types.md`)의 필드를 만족. 필수 필드 누락 없음.
- **AST 파싱**: 모든 코드 셀이 파이썬으로 파싱 가능(의도적 버그 셀은 예외 — 메타에 `intentional_error: true` 표식).
- **classification 정합**: 각 셀의 `classification`(REAL/SIMULATE/HYBRID/DETERMINISTIC)이 AST 기반 자동 분류와 일치. 불일치 시 경고(저작자가 의도적으로 덮어썼는지 확인).
- **난이도 완전성**: Easy/Medium/Hard 3종이 모두 존재하고, 각 변형의 코드 골격·가이드가 비어있지 않음.
- **3프레임워크 완전성**: 모든 코드 셀에 `numpy`·`pytorch`·`tensorflow` 변형이 모두 존재·비어있지 않음. 프레임워크별 `classification`과 `golden_required`가 정합(SIMULATE만 golden_required=true).
- **이중 깊이 완전성**: 모든 개념 섹션에 `depth.easy`·`depth.master`가 존재·비어있지 않음. 예외는 `depth_parity:false` 표기 시에만 허용.
- **viz 샌드박스**: 모든 시각화 에셋이 `sandbox`(allow-scripts, no allow-same-origin) 선언을 갖고, 외부 `http(s)://` 네트워크 참조가 없음.
- **모델 레슨 정합**: `metadata.is_model_lesson`이면 `applied.json`의 `applied_example`·`architecture`(nodes/edges)가 존재.
- **개념↔실습 정합**: 레슨에 좌측 개념과 우측 셀이 모두 존재(통합 학습 페이지 단위).

## 2. 단계 3: Golden-Gen (골든 생성)

`ai-compiler-engine` 엔진을 호출해 골든 출력을 생성한다. **재현성이 핵심** — 같은 입력은 항상 같은 골든을 내야 캐시·검수가 성립한다.

- 프레임워크(numpy/pytorch/tensorflow) × 난이도(easy/medium/hard) × 고정 seed 조합마다 골든 생성. (SIMULATE 셀만 — REAL/DETERMINISTIC은 골든 불필요)
- 캐시 키 = `hash(normalize(code)+vks_digest+seed+difficulty+framework+content_version)`로 색인.
- 결정론 보정 계층을 반드시 통과한 출력만 저장(보정 전 raw LLM 출력 저장 금지).
- 생성 비용(tokens/cost)을 `llm_usage_logs`에 적재 — 콘텐츠 빌드 원가 가시화.
- 동일 콘텐츠 재빌드 시 골든이 바이트 동일해야 한다. 다르면 비결정성 버그(normalize·seed 누락)이므로 빌드 실패 처리.

## 3. 단계 4: Auto-Verify (정합성 단언)

골든 출력이 수학적으로 옳은지 자동 검증한다. 하나라도 실패하면 검수 큐로 올리지 않는다. 단언은 **프레임워크 변형별**로 실행하되 현실 지표 상한은 데이터셋 기준(프레임워크 무관)으로 적용한다. 단언 항목(`ai-compiler-engine`의 보정 공식과 동일 기준):

- **shape 정합**: 모든 텐서 shape이 Conv/Pool 출력 공식 계산값과 일치. 불가능 shape(음수·0 차원) 없음. shape mismatch는 `intentional_error` 셀에서만 허용.
- **지표 범위**: 모든 정확도·F1 등이 `[0,1]` 이내 + 데이터셋·모델별 현실 상한 이하(예: CIFAR-10 AlexNet >90%면 실패).
- **loss 단조성**: 학습 곡선이 단조 감소 경향 + 소량 노이즈. 무작위 급등 없음. VKS history와 연속(이전 끝점에서 점프 없음).
- **param 일치**: `summary()`·param 카운트가 레이어별 공식 합산값과 일치.
- **timing 타당성**: 소요시간 추정이 device·배치·모델 크기에 비례하는 합리적 범위.
- **메타 완전성**: `meta.cache_hit`, `meta.llm_cost_usd`, 시뮬레이션 표식 필드 존재.

단언은 코드로 구현하여 CI에서 실행한다(반복 패턴이므로 스크립트화 권장 — 저작 때마다 동일 검증).

## 4. 게이트 실패 처리

- 단계 2 실패 → 저작자에게 구체적 누락/오류를 반려. 골든 생성 안 함(비용 절약).
- 단계 3 비결정성 → 빌드 실패. normalize/seed 구성을 점검.
- 단계 4 단언 실패 → 골든을 검수 큐에 올리지 않고 `auto_check_result`에 실패 항목을 기록해 반려. 저작자가 코드/난이도/기대값을 수정 후 재제출.
- 실패는 사일런트로 넘기지 않는다 — 어떤 단언이 왜 실패했는지 `파일/셀:항목` 단위로 보고.

## 5. 사전 검수(content-reviewer)가 추가로 보는 것

자동 게이트(단계 4)는 *수학적* 정합성만 본다. `content-reviewer` 에이전트는 사람 검수(단계 5) **전에** *교육적* 품질을 사전 심사한다:

- **오개념 위험**: 출력·서술이 흔한 오개념을 심거나 강화하지 않는가.
- **난이도 적정성**: Easy/Medium/Hard의 가이드 양·빈칸 코드량이 레벨에 맞게 단계적인가.
- **개념↔실습 정합**: 좌측 개념이 우측 셀에서 실제로 체화되는가(개념 따로 코드 따로 아님).
- **에러 셀의 교육 가치**: 의도적 에러 셀이 디버깅 학습에 유효한 형태인가(진짜 트레이스백 형태).
- **서술 자연스러움**: 로그·서술이 실제 학습 로그처럼 읽히는가.

사전 심사 결과는 `review_tasks.notes`에 첨부하여 사람 검수자의 부담을 줄인다. **최종 사인오프는 사람**이다(NFR 100% 사람 검수) — 에이전트는 검수 큐 품질을 높일 뿐 사람을 대체하지 않는다.

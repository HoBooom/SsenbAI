# QA 리포트 — F-DIAG-001 진단 퍼널 경계면 교차검증 (2026-07-13)

> qa-integration 에이전트 산출(오케스트레이터 저장). 검증 시점 = 라벨 정합·in_review 게이트 수정 반영 후.

## 요약
| 구분 | 결과 |
|---|---|
| 경계면 교차검증 6항 | 6/6 PASS (지정 수정 2건 + PricingV2 연결 반영 후) |
| 실서버 e2e | 전 단계 PASS (201 세션·리댁션 → 200 채점 → claim → 403 limit → 204 events) |
| 백엔드 회귀 | `pytest -q` 184 passed (기존 183 + 신규 1) |
| 프론트 | `npx tsc --noEmit` 0 에러 · `NEXT_PUBLIC_DATA_SOURCE=api npm run build` 성공 |

## 지정 수정 (적용 완료)

**수정 1 — 영역 라벨 시안 정합**: `pipeline_judgment` "파이프라인 판단"→"실무 파이프라인 판단" 5곳 동시 수정:
- backend/app/domains/diagnostics/scoring.py:28 (AREA_LABELS 서버 정본)
- frontend/src/components/diagnosis/chips.tsx:14 (퀴즈 폴백 라벨)
- frontend/src/content/assessments/diag-core-mock.ts:31 (mock 라벨)
- backend/tests/test_diagnostics.py:150 (기대값)
- _workspace/contracts/api-spec.md §8.3 응답 예시 + shared-types.md·frontend/src/lib/types.ts 주석 동기화

**수정 2 — in_review 서빙 게이트**:
- backend/app/core/config.py: `diag_include_in_review: bool = False` 신설
- backend/app/domains/diagnostics/service.py start_session: 플래그 True일 때만 `status in ("published","in_review")` 확장
- backend/.env 신규 생성: `SSENBAI_DIAG_INCLUDE_IN_REVIEW=true`(개발 전용 주석 — env prefix `SSENBAI_` 필수)
- 테스트 추가 test_in_review_items_not_served_by_default (기본 False에서 in_review 미출제 + True에서 출제)

**연결 — PricingV2**: frontend/src/components/pricing/PricingV2.tsx:26 TODO no-op → `postEvent("pro_cta_click", { placement: "pricing", plan })` 교체.

## 경계면 교차검증
1. **세션 시작 shape — PASS**: DiagnosisSessionOut/DiagnosisItemOut/RedactedOption ↔ types.ts ↔ api.ts isDiagnosisSession 1:1. 리댁션은 필드 자체 미정의(exclude 아님), 프론트 타입에도 없음. e2e 실측 전 옵션 keys=={id,body_md}.
2. **결과 ↔ DiagnosisResultView — PASS**: areas 6고정·review·recommended_start null·claimed·completed_at 전 필드 대응. gap_tag null→칩 미렌더, recommended_lesson null→/curriculum 폴백, recommended_start null→/curriculum+폴백 카피, total=0→"—". 리뷰 칩은 서버 areas[].label 재사용.
3. **에러 코드 8종 — PASS**: DIAG_LIMIT_REACHED→인트로 안내+결과 링크, SESSION_ALREADY_COMPLETED→결과 이동, SESSION_NOT_FOUND/NOT_COMPLETED→/diagnosis 리다이렉트, DIAG_ALREADY_CLAIMED→claim 무음(가입 비차단).
4. **claim 흐름 — PASS**: X-Diagnostic-Token 헤더 정합, req {anon_token}, SignupV2/LoginV2 훅 → claimDiagnosis → markDiagClaimed → 저장됨 배지 전이.
5. **mock↔api 동형성 — shape PASS / 내용 편차 4건**: (a) item_key 3건 상이 (b) difficulty 3건 상이 (c) gap_tag 표기 상이(mock 한글 vs 실서버 concept 슬러그) (d) 정답 문항 recommended_lesson mock null vs 실서버 매핑 제공 → 후속 정합 대상.
6. **퍼널 이벤트 — PASS**: enum 8종 3면 일치, diag_start/diag_complete/signup/recommended_chapter_start/pro_cta_click 발화 확인. roadmap_visit·chapter_complete·payment는 후속 기능 몫.

## 실서버 e2e 증거 (uvicorn :8001, dev DB, 게이트 개방)
```
① POST /diagnostics/sessions (무인증) → 201, items=8, anon_token=dg_…, 전 옵션 {id,body_md}만
② 3정답 제출 → 200: readiness_pct 38 · areas(수학-모델 연결 100 / 실무 파이프라인 판단 100 / 나머지 0)
   오답 5건 전부 chosen_option.explanation_md·종합 해설·gap_tag 존재
   recommended_start: math.information-theory-loss(정보이론과 손실함수, math, L1)
③ register 201 → claim 200 {claimed:true} → 구 anon_token 조회 404(무효화·은닉)
④ 재시작 → 403 DIAG_LIMIT_REACHED  ⑤ POST /events → 204 · 잘못된 event_type → 422
```

## 미해결 리스크 (후속 처리 현황)
1. api-spec §8.3 예시 라벨 수정 — 시안 정본과 일치(확인 완료로 처리).
2. mock 편차 4건 — 후속 정합 작업 대상.
3. gap_tag 실서버 표기(concept 슬러그) — 뱅크 gap_tag 문안 서빙으로 후속 정합.
4. ml.* 폴백 추천이 draft ML 레슨을 가리킴 — 콘텐츠 있는 레슨만 추천 후보로 제한 예정.
5. 실뱅크 발행 후 backend/.env dev 플래그 제거 가능 — 프로덕션 설정 금지(기본 False가 발행 게이트).
6. 포트 8000 스테일 uvicorn(구 버전) — 재기동 필요.

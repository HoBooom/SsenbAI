---
name: core-api-backend
description: "SsenbAI Core API 백엔드 구현 표준. Python FastAPI 프로젝트 구조, SQLAlchemy/Pydantic 모델, JWT 인증(단기 access+회전 refresh)·RBAC, 결제 웹훅 멱등 처리, 코스·진도·반·과제 엔드포인트 패턴. FastAPI 백엔드·인증·결제·API 구현 시 반드시 이 스킬을 사용. backend-engineer 전용."
---

# Core API Backend — FastAPI 구현 표준

SsenbAI Core API(코스/유저/결제/진도/반)를 Python FastAPI로 구현하는 표준. 실행 엔진은 별개 서비스이며 Core는 HTTP 클라이언트로만 호출한다.

## 1. 프로젝트 구조

도메인 단위로 모듈을 나눈다(모듈러 모놀리식). 계층은 router → service → repository → model로 일관 유지.

```
app/
├── main.py                 # FastAPI 앱, 미들웨어, 라우터 등록
├── core/                   # config, security(JWT), db(session), deps
├── domains/
│   ├── auth/               # router.py · service.py · models.py · schemas.py
│   ├── users/
│   ├── curriculum/         # tracks·courses·lessons·cells
│   ├── progress/           # enrollments·progress·user_cell_state
│   ├── billing/            # plans·subscriptions·payments·webhook
│   ├── classes/            # classes·assignments·submissions·grades
│   ├── diagnostics/        # [MVP★ 2026-07-13] 진단 세션·문항·채점·퍼널 이벤트 (0010)
│   └── execution_proxy/    # 실행 엔진 호출 + 과금 태그 전파
└── shared/                 # 공통 스키마, 예외, 페이지네이션
```

각 도메인: `schemas.py`(Pydantic 요청/응답) → `models.py`(SQLAlchemy) → `service.py`(비즈니스 로직) → `router.py`(엔드포인트). 라우터는 얇게, 로직은 서비스에.

## 2. 응답 일관성 (경계면 버그 예방)

`_workspace/contracts/api-spec.md`가 정의한 케이스 컨벤션과 래핑 규칙을 정확히 따른다. DB는 snake_case지만 API 응답 케이스는 계약을 따른다.

- Pydantic 모델로 응답 shape을 명시적으로 직렬화한다(ORM 객체 raw 반환 금지). `model_config`의 alias로 케이스 변환을 일관 적용.
- 리스트는 계약대로 래핑한다. 페이지네이션이 있으면 `{ items, total, page, page_size }` 표준 envelope를 `shared/`에 정의해 재사용.
- 에러는 표준 형태 `{ error: { code, message, detail? } }`로 통일. 사일런트 실패 금지.

## 3. 인증 & RBAC (명세 §11)

- **토큰**: 단기 access JWT(분 단위 만료) + 회전 refresh 토큰. refresh는 해시로 저장(`auth_identities.refresh_token_hash`), 회전 시 이전 토큰 무효화. 세션 무효화는 `sessions` 테이블 + 블랙리스트.
- **역할**: `learner / instructor / org_admin / super_admin`. 권한은 리소스 단위(코스/반/콘텐츠) + 역할 매트릭스로 결정. FastAPI 의존성(`Depends`)으로 역할·리소스 소유권을 검사하는 가드를 둔다.
- **테넌시**(B2B): 조직 단위 격리는 쿼리에 org_id 스코프를 강제하는 의존성으로 구현. SSO(OIDC/SAML)는 Phase 3.

```python
# 역할 가드 예시
def require_role(*roles):
    def dep(user = Depends(get_current_user)):
        if user.role not in roles: raise HTTPException(403)
        return user
    return dep
```

## 4. 결제 웹훅 멱등 처리 (명세 §12 — 금전 사고 방지)

PG/Stripe 웹훅은 **동일 이벤트 재수신을 항상 가정**한다. 멱등 키로 중복 처리를 차단한다.

```
1. 웹훅 수신 → 서명 검증(위조 차단)
2. event_id를 멱등 테이블에 INSERT (UNIQUE 제약). 이미 존재하면 200 즉시 반환(재처리 안 함)
3. 트랜잭션 내에서 subscription/payment 상태 전이 적용
4. 처리 완료 표시
```

상태 전이(`active/past_due/canceled` 등)는 명시적 전이 맵으로 관리하여 무단 전이를 차단한다 — QA가 상태 전이 완전성을 검증한다.

## 5. 실행 엔진 프록시 + 과금 태깅

`/notebooks/{id}/cells/{cid}/execute`는 실행 엔진을 호출하는 프록시다. 요청에 코스/유저/셀 태그를 실어 보내고, 엔진이 `llm_usage_logs`를 적재하도록 한다. Core는 실행 자체를 수행하지 않는다(보안 격리). 즉시 `run_id`를 반환하고 스트리밍은 WSS로.

## 6. 사용량 가드 (명세 §12)

무료 플랜의 일 실행 한도를 Redis 카운터로 관리한다. 초과 시 업셀 응답(429 또는 전용 코드). rate limit은 Gateway/미들웨어 레벨.

## 7. 보안 기본 (명세 §13)

- 입력 검증은 Pydantic으로 강제. 시크릿은 환경/시크릿 매니저로만 주입(코드·로그에 노출 금지).
- 개인정보·결제정보는 암호화 저장, 민감 작업은 `audit_logs` 적재.
- 셀 코드 등 사용자 입력을 시스템 프롬프트나 쿼리에 직접 보간하지 않는다.

## 8. 진단 도메인(diagnostics) 패턴 (명세 §2.5 · api-spec §8) [MVP★ 2026-07-13]

`backend/app/domains/diagnostics/` — 마이그레이션 0010(`diagnostic_items`/`diagnostic_sessions`/`diagnostic_responses`/`funnel_events`).

- **익명 토큰**: 비회원 진단은 `X-Diagnostic-Token` 헤더로 세션을 식별한다. 서버는 토큰 원문을 저장하지 않고 **SHA-256 해시로 저장**(refresh 토큰 해시 저장 선례와 동일 원칙 — §3).
- **OptionalUser 의존성**: 진단 라우터는 인증이 있으면 유저, 없으면 익명 토큰으로 동작하는 `OptionalUser` Depends를 쓴다(강제 인증 가드 금지 — 비회원 시작이 퍼널 핵심). 가입 시 `POST /diagnostics/sessions/{sid}/claim`으로 익명 세션을 계정에 귀속.
- **결정론 채점 = 순수 함수 분리**: 채점 로직은 `scoring.py` 순수 함수 모듈로 분리(현행 균등가중, LLM 0 — 가중치는 열린 결정이라 함수 교체만으로 정책 변경 가능). service는 조회·상태 전이만 담당하고 채점은 scoring을 호출 — 단위 테스트가 쉬워진다.
- **플랜 가드**: 무료 진단 1회 제한 초과 시 **403 + 에러 코드 `DIAG_LIMIT_REACHED`**(계정/익명 해시 기준).
- **퍼널 이벤트 수집**: `POST /events`로 퍼널 이벤트 8종을 `funnel_events`에 적재(로드맵 방문~Pro CTA 클릭 — 명세 §9 퍼널 지표의 데이터 근간). 수집은 실패해도 학습 흐름을 막지 않는다(비차단).
- **시드 게이트**: 문항 뱅크(`_workspace/content/assessments/*.json`) 시드 시 **assessment.v1 라이트 단언**(형식·정답 유일성·오답 해설 존재)을 통과해야 적재한다. 서빙은 `published` 문항만(개발 편의 `DIAG_INCLUDE_IN_REVIEW` 플래그로 in_review 포함 가능 — content-pipeline 상태머신 공유).

## 구현 우선순위

명세 §16을 따른다: P0(인증·노트북 실행 프록시) → P1(결제·커리큘럼·진도) → P3(반·과제·채점). 계약이 준비된 도메인부터 구현하고, 완성 즉시 `frontend-engineer`·`qa-integration`에 실제 응답 shape을 통지한다.

# Backend 구현 노트 (backend-engineer)

## 2026-07-02 — F-BLOCK-001 backend(검증 프록시) + F-LEARN-001 backend(커리큘럼·진도) + 시드

### 구현 결정

- **prerequisites 이중 표기**: `lessons.prerequisites`에는 curriculum.json의 단축형(같은 트랙이면 `"slug"`)을 그대로 저장. `GET /curriculum`은 저장값 그대로, `GET /lessons/{id}` metadata는 `qualify_prerequisites()`로 `"{track}.{slug}"` 정규형으로 확장 — 두 픽스처(curriculum.json vs lesson.json)와 각각 deep-equal.
- **variant 원본 보존**: cell_variants의 optional 컬럼(distractors/hints)은 원본에 키가 없으면 NULL 저장 → 재조립(`variant_to_dict`) 시 NULL이면 키 생략. notebook.v1 응답과 engine payload 모두 원본 픽스처와 동형.
- **curriculum LessonRef.description**: 시드 스텁은 `''` → 응답에서 키 생략(types.ts optional). 비어있지 않을 때만 포함.
- **미발행 가드**: lesson 본문뿐 아니라 concept/notebook/applied/validate/progress-PUT 전부 `get_visible_lesson()` 공통 가드(learner/비인증 → 404 LESSON_NOT_FOUND).
- **engine 프록시**: `engine_client()` 단일 생성 지점(httpx, timeout 2.0s) — 테스트에서 MockTransport로 monkeypatch. 응답은 status_code 포함 그대로 패스스루(200/422 CONTENT_INVALID 등). `httpx.RequestError` → 502 ENGINE_UNAVAILABLE.
- **진도 완료 판정**: PUT 시 해당 레슨 notebook의 code 셀 전체가 (framework/difficulty 무관) correct면 progress.status='completed', 아니면 'started'. user_cell_state는 (user,cell,framework,difficulty) pg upsert — 재수신 시 attempts+1, correct_at 갱신(멱등). retention_metrics는 (user,오늘) upsert, max_difficulty_depth는 easy<medium<hard로 깊어질 때만 갱신.
- **GET /me/progress cell_states**: 셀당 1엔트리 — 같은 셀에 복수 (framework,difficulty) 행이 있으면 correct_at 최신 행 승자.
- **news 날짜**: 픽스처 `"6월 30일"` → `date(2026,m,d)` 파싱 저장, 응답은 ISO `YYYY-MM-DD`. news.json은 `_workspace/content/`에 없어 `frontend/src/content/news.json` 사용(후보 순회).
- **시드 왕복 검증 비교 범위**: 픽스처 status는 draft지만 시드가 참조 레슨을 published로 발행 → 기대값은 해당 레슨(curriculum LessonRef + lesson metadata) status만 'published'로 치환한 픽스처. 그 외 필드는 원본 그대로 deep-diff==0.

### 계약에 없어 임의 확정한 에러 코드 (tech-lead 확인 필요)

- `GET /lessons/{id}/concept` 콘텐츠 부재 시 404 `CONCEPT_NOT_FOUND` (applied의 APPLIED_NOT_FOUND와 대칭).
- notebook 부재 시 404 `NOTEBOOK_NOT_FOUND`.

### 미해결/후속

- validate 프록시의 `llm_usage_logs` 비용 귀속 태그 전파는 MVP 블록 검증(결정론, llm_cost_usd=0)에서는 미적용 — AI 컴파일러 게이트 페이즈에서 코스/유저/셀 태그 추가.
- CellVariant slots.answer 리댁션은 후속(shared-types.md MVP 계약 = answer 포함).
- 실제 engine(:8100) 연동 E2E는 리더 수행 — 테스트는 MockTransport 대체.

### 엔드포인트 준비됨 (frontend-engineer·qa-integration 통지용)

| 엔드포인트 | 응답 shape |
|---|---|
| GET /curriculum | curriculum.v1 (픽스처 동형, 비인증 허용) |
| GET /lessons/{id} · /concept · /notebook · /applied | lesson.v1/concept.v1/notebook.v1/applied.v1 (픽스처 동형) |
| GET /news | news.v1, date는 ISO로 정규화 |
| GET·PUT /me/progress 🔒 | ProgressDoc / ProgressUpdate→204 (shared-types.md) |
| POST /notebooks/{id}/cells/{cid}/validate 🔒 | engine BlockVerifyResponse 패스스루 |

시드: `cd backend && .venv/bin/python scripts/seed.py` (멱등, 왕복 검증 내장). 데모 계정 3인 비번 = `SSENBAI_SEED_PASSWORD`(기본 `ssenbai-dev`).

## 2026-07-02 — OAuth2 소셜 로그인(F-AUTH-002) + refresh 세션 단위 개편(0002)

### 구현 결정

- **0002 마이그레이션**: `sessions.refresh_token_hash varchar(255) NULL` 추가. refresh 해시는 이제 세션 행에 저장 — 세션 단위 회전으로 다중 기기 지원. `auth_identities.refresh_token_hash/refresh_expires_at`은 사용 중단(컬럼 잔존, 읽기/쓰기 모두 제거).
- **refresh 회전**: jti로 세션 조회 → revoked면 유저 세션 전체 무효화 + 401 REFRESH_REUSED(기존 계약 불변) → 유효하면 세션 해시 대조 → 구 세션 revoke + 새 세션 발급. `logout`은 유저 세션 전체 revoke.
- **provider 레지스트리**: `app/domains/auth/oauth.py` — google/github/kakao/naver의 authorize/token/userinfo URL·scope·userinfo 정규화(subject/email/name). HTTP는 `oauth.get_http_client()` 팩토리 경유(테스트 MockTransport 주입 지점). github public email 부재 시 `/user/emails` primary 폴백, kakao email 미동의 시 None.
- **계정 확정**: api-spec §1 규칙 ①(provider,subject) ②(email 자동 연결) ③(신규 learner) + 대체 이메일 `{provider}_{subject}@users.noreply.ssenbai.dev`. 로그인 성공 시 audit_logs 1행(action="oauth_login", resource=provider, detail.provider_subject).
- **state**: `ssenbai:oauth:state:{state}` Redis TTL 600s, 일회 소진(get+delete — fakeredis 호환 위해 getdel 미사용). state 부재/재사용 → `#error=INVALID_STATE`(redirect_uri를 모르므로 cors_origins[0]으로 폴백 redirect). state의 provider ≠ 경로 provider → INVALID_STATE.

### 계약에 없어 임의 확정한 에러 코드 (tech-lead 확인 필요)

- callback fragment 에러: `OAUTH_DENIED`(provider가 error= 반환), `OAUTH_EXCHANGE_FAILED`(code 부재/토큰 교환 실패/네트워크), `OAUTH_USERINFO_FAILED`, `USER_SUSPENDED`, `IDENTITY_CONFLICT`(같은 email 유저에 동일 provider의 다른 subject가 이미 연결 — uq(user_id,provider) 위반 방지).
- naver는 표준 scope 파라미터 없음 → authorize URL에 scope 미포함.

### 엔드포인트 준비됨 (frontend-engineer·qa-integration 통지용)

| 엔드포인트 | 응답 shape |
|---|---|
| GET /auth/oauth/providers | `{items:[{provider,enabled}×4]}` (google·github·kakao·naver 순) |
| GET /auth/oauth/{provider}/authorize?redirect_uri= | 302 → provider 인가 URL. 400 INVALID_REDIRECT/PROVIDER_NOT_CONFIGURED, 404 UNKNOWN_PROVIDER |
| GET /auth/oauth/{provider}/callback?code&state | 302 `{redirect_uri}#access_token=..&refresh_token=..&expires_in=..` / `#error={code}` |

env: `SSENBAI_OAUTH_{GOOGLE|GITHUB|KAKAO|NAVER}_CLIENT_ID/_CLIENT_SECRET`, `SSENBAI_OAUTH_REDIRECT_BASE`(기본 http://localhost:8000). 검증: alembic 0002 head + pytest 109 passed.

## F-ACCOUNT-002 — 계정 관리 고도화 (2026-07-04)

- **0003 마이그레이션**: users에 `school varchar(120) NULL`, `phone varchar(20) NULL`, `email_notifications bool NOT NULL DEFAULT true`, `marketing_opt_in bool NOT NULL DEFAULT false` (db-schema.sql 0003 주석 그대로).
- **UserOut 확장**: `{..., school, phone, email_notifications, marketing_opt_in}` — /me, PATCH /me, TokenPair.user 모두 동일 shape.
- **register**: `phone` 필수(패턴 `^[0-9-]{9,20}$`, 위반 422 VALIDATION_ERROR) + `marketing_opt_in?:bool=false`. OAuth 가입(oauth_login)은 phone 없이 유지.
- **PATCH /me**: 부분 업데이트 5필드(name/school/phone/email_notifications/marketing_opt_in). 전부 미제공 시 422(pydantic model_validator). school/phone은 `""` 전달 시 null 저장(삭제). 명시적 null 전달은 no-op(변경 아님).
- **DELETE /me**: body `{password?, confirm_email?}`. password identity(해시 존재) → password 필수(미제공 400 CURRENT_PASSWORD_REQUIRED, 불일치 401 INVALID_CREDENTIALS); 소셜 전용 → confirm_email 필수·불일치 400 CONFIRM_EMAIL_MISMATCH. 처리: audit(action="account_deleted", resource="user:{id}", detail.email=원래 이메일) → 세션 전체 revoke → auth_identities 전체 삭제 → deleted_at + email=`deleted:{uuid8}:{email}`(255자 절단) → 204. 구 access는 get_current_user deleted_at 필터로 자동 거부, 동일 이메일 재가입 허용.
- **GET /me/activity 개편**: `{completed_lessons, in_progress_lessons(progress.status='started'), last_learned_at(max last_run_at), daily:[{date,count}]}` — daily는 user_cell_state.correct_at 기준 최근 365일, `date_trunc('day', timezone('UTC', correct_at))` 그룹, count>0인 날만, 오름차순. 구 correct_cells/total_attempts/max_difficulty 제거(**FE 동시 배포 필요 — frontend-engineer 통지**).
- 검증: alembic 0003 head + pytest 137 passed(기존 갱신 + 신규 test_account2.py).

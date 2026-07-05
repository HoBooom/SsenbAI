# SsenbAI Core API 명세 (MVP P0)

> 정본. 응답 shape의 최종 정본은 `frontend/src/lib/types.ts`(shared-types.md 참조).
> 컨벤션: **snake_case 고정**, 리스트는 `{items, total, page, page_size}` envelope
> (단, 콘텐츠 문서형 응답(curriculum/lesson/concept/notebook/applied/news)은 프론트 계약 유지를 위해
> content-schema 문서 그대로 반환 — envelope 미적용).
> 에러: `{"error": {"code": "<UPPER_SNAKE>", "message": "<사람이 읽는 메시지>"}}` + 적절한 HTTP status.

## 0. 공통

- Base URL(dev): `http://localhost:8000`
- 인증: `Authorization: Bearer <access_jwt>` (아래 표의 🔒 표시). 401 `UNAUTHORIZED` / 403 `FORBIDDEN`.
- `GET /healthz` → `{"status":"ok","db":true,"redis":true}` (비인증)

## 1. 인증 (F-CORE-002)

| 메서드/경로 | 설명 |
|---|---|
| `POST /auth/login` | body `{email, password}` → `{access_token, refresh_token, token_type:"bearer", expires_in, user:{id,email,name,role}}`. 실패 401 `INVALID_CREDENTIALS`. 레이트리밋(IP+email, 10회/분) 초과 429 `RATE_LIMITED`. |
| `POST /auth/register` | body `{email, password(≥8자), name?, phone(필수, 9~20자 숫자/하이픈), marketing_opt_in?:bool=false}` → 201 + TokenPair(가입 즉시 자동 로그인, role=learner). 중복 이메일 409 `EMAIL_EXISTS`, 전화번호 형식 오류 422. 레이트리밋(IP, 10회/분) 429. name 미제공 시 이메일 로컬파트. OAuth 가입은 phone 없음(마이페이지/추후 결제 시 수집 — freemium 대비). |
| `POST /auth/refresh` | body `{refresh_token}` → 새 `{access_token, refresh_token, ...}` (회전). 구 토큰 재사용 → 401 `REFRESH_REUSED` + 유저 세션 전체 무효화. |
| `POST /auth/logout` 🔒 | 현재 세션 revoke → 204 |
| `GET /me` 🔒 | `{id, email, name, role, created_at}` |

### 계정 관리 (F-ACCOUNT-001)

| 메서드/경로 | 설명 |
|---|---|
| `PATCH /me` 🔒 | body `{name?, school?, phone?, email_notifications?, marketing_opt_in?}`(부분 업데이트, 최소 1개 — 빈 body 422) → UserOut. school/phone은 빈 문자열로 삭제 가능(null 저장) |
| `PUT /me/password` 🔒 | body `{current_password?, new_password(≥8)}` → 204. password identity 있으면 current 필수·불일치 401 `INVALID_CREDENTIALS`; 없으면(소셜 전용) current 없이 신규 설정(identity 생성). current 필요한데 미제공 → 400 `CURRENT_PASSWORD_REQUIRED` |
| `DELETE /me` 🔒 | body `{password?, confirm_email?}` → 204. password identity 있으면 password **미제공 400 `CURRENT_PASSWORD_REQUIRED` / 불일치 401 `INVALID_CREDENTIALS`**; 없으면(소셜 전용) confirm_email == 본인 이메일 필수(400 `CONFIRM_EMAIL_MISMATCH`). 처리: soft delete(deleted_at) + **email을 `deleted:{uuid8}:{email}`로 치환**(재가입 허용) + auth_identities 전체 삭제(소셜 재연결 허용) + 세션 전체 revoke + audit_logs(action=account_deleted, resource=`user:{id}`) 기록 |
| `GET /me/identities` 🔒 | `{items:[{provider, connected, created_at?}]}` — password·google·github·kakao·naver 5종 고정 |
| `GET /me/activity` 🔒 | `{completed_lessons, in_progress_lessons, last_learned_at, daily:[{date:"YYYY-MM-DD", count}]}` — 요약 3지표 + 최근 365일 일일 정답 셀 수(count>0인 날만, user_cell_state.correct_at 기준). (구 correct_cells/total_attempts/max_difficulty 필드는 제거 — FE 동시 배포) |

UserOut(확장): `{id, email, name, role, created_at, school, phone, email_notifications, marketing_opt_in}` — school/phone은 null 가능.

### OAuth2 소셜 로그인 (F-AUTH-002 — google·github·kakao·naver)

| 메서드/경로 | 설명 |
|---|---|
| `GET /auth/oauth/providers` | `{items:[{provider, enabled}]}` 4종 고정. enabled = client_id/secret env 설정 여부. |
| `GET /auth/oauth/{provider}/authorize?redirect_uri=` | 302 → provider 인가 URL. `redirect_uri`는 `cors_origins` 오리진만 허용(아니면 400 `INVALID_REDIRECT`). state 생성 후 Redis `ssenbai:oauth:state:{state}`(TTL 600s)에 {provider, redirect_uri} 저장. 미설정 provider → 400 `PROVIDER_NOT_CONFIGURED`, 미지원 → 404. |
| `GET /auth/oauth/{provider}/callback?code&state` | state 검증·일회 소진 → code→토큰 교환→userinfo → 사용자 확정 → 우리 토큰쌍 발급 → 302 `{redirect_uri}#access_token=..&refresh_token=..&expires_in=..`. 실패 시 302 `{redirect_uri}#error={code}`. |

**계정 연결 규칙**: ① `auth_identities(provider, provider_subject)` 일치 → 해당 유저 ② 없으면 email 일치 유저에 identity 추가(자동 연결) — 단, 그 유저에 같은 provider의 **다른 subject**가 이미 연결돼 있으면 `#error=IDENTITY_CONFLICT` ③ 둘 다 없으면 신규 user(role=learner) 생성. email 미제공(kakao 미동의 등) 시 대체 이메일 `{provider}_{subject}@users.noreply.ssenbai.dev`.

**fragment 에러 코드(확정)**: `INVALID_STATE`(state 부재/소진/provider 불일치 — redirect_uri를 모르는 경우 `cors_origins[0]`으로 폴백) · `OAUTH_DENIED`(사용자 거부 등 provider 에러) · `OAUTH_EXCHANGE_FAILED` · `OAUTH_USERINFO_FAILED` · `USER_SUSPENDED` · `IDENTITY_CONFLICT`. naver는 표준 scope 파라미터가 없어 authorize URL에 scope 미포함(제공 항목은 개발자센터 앱 설정).

**refresh 저장 위치 변경(0002)**: refresh 해시는 `sessions.refresh_token_hash`(세션 단위 회전·다중 기기 지원). `auth_identities.refresh_token_hash`는 사용 중단(잔존 컬럼).

**설정(env)**: `SSENBAI_OAUTH_{GOOGLE|GITHUB|KAKAO|NAVER}_CLIENT_ID` / `..._CLIENT_SECRET`, 콜백 베이스 `SSENBAI_OAUTH_REDIRECT_BASE`(기본 `http://localhost:8000`).

## 2. 커리큘럼·레슨 (F-LEARN-001)

| 메서드/경로 | 설명 |
|---|---|
| `GET /curriculum` | curriculum.v1 문서 그대로: `{schema_version, tracks:[{id,title,levels:[{level,title,lessons:[LessonRef]}]}]}`. 비인증 허용. learner/비인증에게 LessonRef.status는 실제 상태 노출(프로토타입 동형). LessonRef 선택 필드(F-CURR-001, math 트랙): `tags?`(정규 태그 — 태그 필터), `key_concepts?`, `ai_links?` — 원본에 있을 때만 포함. |
| `GET /lessons/{lesson_id}` | lesson.v1 (`{schema_version, lesson_id, metadata, manifest}`). **learner/비인증: status='published' && 현재 content_version만** — 아니면 404 `LESSON_NOT_FOUND`. instructor/org_admin/super_admin: 미발행 열람 가능. |
| `GET /lessons/{lesson_id}/concept` | concept.v1 문서. 없으면 404 `CONCEPT_NOT_FOUND`. |
| `GET /lessons/{lesson_id}/notebook` | notebook.v1 문서(cells[].frameworks.{fw}.variants.{difficulty} = CellVariant 전체 — slots.answer 포함, MVP 계약). 없으면 404 `NOTEBOOK_NOT_FOUND`. |
| `GET /lessons/{lesson_id}/applied` | applied.v1 문서. 없으면(비모델 레슨) 404 `APPLIED_NOT_FOUND`. |
| `GET /news` | news 문서 `{schema_version, items:[NewsItem]}` |

lesson_id 형식: `"{track}.{slug}"` (예: `cv.image-classifier-cnn`).

## 3. 블록 검증 (F-BLOCK-001)

### Core API (프록시)
`POST /notebooks/{notebook_id}/cells/{cell_id}/validate` 🔒
- `notebook_id` = lesson_id (프로토타입 시맨틱 유지).
- body = `VerifyRequest`: `{notebook_id, cell_id, framework, difficulty, placements: string[]}`
  (placements = 학습자가 배치한 순서 그대로의 블록 값, 위치당 1개)
- 200 = `BlockVerifyResponse`(types.ts 정본):
```jsonc
{
  "cell_id": "cell-train",
  "difficulty": "medium",
  "framework": "pytorch",
  "correct": true,
  "slot_results": [{"slot_id": "s1", "placed": "...", "correct": true}],
  "outputs": [{"type": "stream", "text": "epoch 0 loss=2.31 ..."}],  // correct일 때만 비어있지 않음
  "reveal_on_complete": true,
  "meta": {"deterministic": true, "llm_cost_usd": 0}
}
```
- 404 `CELL_NOT_FOUND` / `VARIANT_NOT_FOUND`, 502 `ENGINE_UNAVAILABLE`(engine 다운/타임아웃 2s).
- 슬롯 판정 시맨틱(정본 = frontend/src/lib/verify.ts·cell.ts):
  - `normalize(s) = s.replace(/\s+/g," ").trim()` 후 완전 일치.
  - whole-cell 모드: slots가 1개이고 그 answer가 full_solution 전체와 같으면, drop 위치는
    block_split.blocks 순서(키 `cell#i`). 아니면 slots 순서(키 slot.id).
  - `outputs`는 correct일 때만 `[{type: classify(static_output, intentional_error), text: static_output}]`.
  - `classifyOutput`: intentional_error→error; "traceback"/"error"→error; "[matplotlib figure]"/"chart"/"곡선"→chart; 전 줄에 `|` 포함(2줄+)→table; else stream.

### Engine (내부, Core만 호출)
`POST http://localhost:8100/validate`
- body: `{cell_id, difficulty, framework, intentional_error, variant: CellVariant, placements: string[]}`
- 200 = `BlockVerifyResponse`. 콘텐츠 정합 위반 시 422 `CONTENT_INVALID`
  (block_split 결합≠full_solution(공백 정규화 비교), medium distractors 개수≠블록 수, easy/hard에 distractors 존재).
- `GET /healthz` → `{"status":"ok"}`

## 4. 진도 (F-LEARN-001)

| 메서드/경로 | 설명 |
|---|---|
| `GET /me/progress` 🔒 | `{completed_lessons: string[], cell_states: {"{lesson_id}::{cell_id}": {framework, difficulty, correct_at}}}` |
| `PUT /me/progress` 🔒 | body `{lesson_id, cell_id, framework, difficulty, correct: true}` → user_cell_state upsert(멱등) + retention_metrics 방문 upsert + (레슨 전 코드셀 정답 시) progress.status='completed' → 204 |

## 5. RBAC (F-AUTH-001)

역할: `learner | instructor | org_admin | super_admin`. 권한 매트릭스(발췌, `domains/auth/permissions.py` 정본):

| 리소스.행위 | learner | instructor | org_admin | super_admin |
|---|---|---|---|---|
| curriculum.read / lesson.read(published) | ✅ | ✅ | ✅ | ✅ |
| lesson.read_unpublished | ❌ | ✅ | ✅ | ✅ |
| validate.execute / progress.write(자신) | ✅ | ✅ | ✅ | ✅ |
| classes.manage | ❌ | ✅ | ✅ | ✅ |
| org.manage | ❌ | ❌ | ✅ | ✅ |
| admin.console (`GET /admin/ping`) | ❌ | ❌ | ❌ | ✅ |

위반 시 403 `{"error":{"code":"FORBIDDEN",...}}`.

## 6. 데모 시드 (scripts/seed.py)

- 사용자: `learner@ssenbai.dev`(learner) / `instructor@ssenbai.dev`(instructor) / `admin@ssenbai.dev`(super_admin), 비밀번호 env `SEED_PASSWORD`(기본 `ssenbai-dev`).
- 콘텐츠: `_workspace/content/curriculum.json` 전체 + `cv/image-classifier-cnn` 레슨(published, content_version=1).
- 시드는 멱등(재실행 안전)이며 적재 후 직렬화 왕복 무손실(deep-diff==0)을 자체 assert.

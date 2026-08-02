# Backend 구현 노트 (backend-engineer)

## 2026-07-02 — F-BLOCK-001 backend(검증 프록시) + F-LEARN-001 backend(커리큘럼·진도) + 시드

### 구현 결정

- **prerequisites 이중 표기**: `lessons.prerequisites`에는 curriculum.json의 단축형(같은 트랙이면 `"slug"`)을 그대로 저장. `GET /curriculum`은 저장값 그대로, `GET /lessons/{id}` metadata는 `qualify_prerequisites()`로 `"{track}.{slug}"` 정규형으로 확장 — 두 픽스처(curriculum.json vs lesson.json)와 각각 deep-equal. **[2026-07-06] prerequisites는 권장 선행(표시용) 메타데이터 — 서버는 이를 근거로 접근을 잠그지 않으며 접근 가드는 발행 상태(`get_visible_lesson()`)뿐(커리큘럼 자유 접근 정책).**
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

## F-LEARN-001 — 섹션 단위 진도 (2026-07-05)

- **0007 마이그레이션**: `user_section_states(user_id, lesson_id FK CASCADE, section_id, status studying|completed, unique(user,lesson,section))`. 섹션 정본은 `lessons.concept.sections[].id` — PUT 시 미존재 section_id는 404 `SECTION_NOT_FOUND`.
- **PUT /me/progress body 유니온**: `ProgressUpdate | SectionProgressUpdate`(cell_id 유무로 pydantic 판별). 섹션 upsert는 업그레이드 전용 — studying이 completed를 강등하지 않음(on_conflict `where status != 'completed'`로 no-op). retention 방문 upsert는 `_upsert_retention_visit` 헬퍼로 셀/섹션 공용화(섹션은 depth 갱신 없음).
- **완료 판정**: 개념 전용 레슨(notebook 없음)만 concept.sections 전부 completed 시 `progress.status='completed'`; 노트북 레슨은 셀 기준 유지, 섹션 열람이 기존 completed를 'started'로 강등하지 않도록 가드.
- **GET /me/progress**: `section_states: {"{lesson_id}::{section_id}": {status, updated_at}}` 추가 — studying·completed 모두 노출(FE 세부 목차 페이지 표시용).
- 검증: alembic 0007 head + seed 왕복 deep-diff=0 + pytest 143 passed(신규 test_progress_sections.py 6건). db-schema.sql에는 user_section_states 미반영 — tech-lead 반영 필요.

## F-CONTENT-001 슬라이스1 — 콘텐츠 인라인 편집 (2026-07-07)

- **0008 마이그레이션**: `lessons.updated_by uuid REFERENCES users(id)`(편집자 귀속). `updated_at`(TimestampMixin, 0001 기존)이 낙관적 잠금 토큰. 테스트 DB는 create_all이라 자동 반영.
- **RBAC**: `permissions.py`에 `content.edit = _INSTRUCTOR_UP`(instructor/org_admin/super_admin) 신설. 라우터 가드 `require_permission("content","edit")` → learner 403 `FORBIDDEN`, 비인증 401 `UNAUTHORIZED`. test_rbac EXPECTED 매트릭스에도 항목 추가(전수 테스트 통과).
- **PUT /lessons/{lesson_key}/concept**(`curriculum/router.py`·`service.edit_concept`): 전체 문서 교체(PUT).
  - 순서: 가시성 가드(`get_visible_lesson`, 미가시 404 `LESSON_NOT_FOUND`) → 상태 가드(draft/in_review 외 409 `EDIT_FORBIDDEN_STATUS`, detail.status) → 낙관적 잠금(`expected_updated_at` 제공 시 `lessons.updated_at`과 datetime 동치 비교, 불일치/파싱실패 409 `EDIT_CONFLICT`, detail.updated_at=현재토큰) → 최소 구조 검증(422 `CONCEPT_INVALID`, detail.violations=위반 문자열 배열) → DB 저장 → git dual-write → 감사 → commit.
  - **검증(`validate_concept`)**: schema_version=='concept.v1' / sections 비어있지 않음·각 id(문서 내 유일)·title / 본문 존재(flow 비어있지 않음 or body_md or depth.easy+master) / flow-레거시 배타(flow 섹션에 body.body_md·body.media·section.summary·section.code_illustration 공존 금지) / flow 블록 구조(type∈{text,visual,formula,code}, text·visual.body_md 비어있지 않음, formula.katex·code.code·code.explanation_md 문자열, visual.viz 존재). **body.katex·body.citations는 flow와 공존 허용**(math 실데이터 정합 — 배타 대상 아님). KaTeX 파싱·AST·viz index 실재는 발행 게이트 몫(미검사).
  - **git dual-write**: `{content_dir}/{track}/{slug}/concept.json` 원자적 재작성(tempfile→os.replace, parent mkdir). 직렬화 = `json.dumps(ensure_ascii=False, indent=2)+"\n"`(seed 왕복 규약). 실패 시 `db.rollback()` + 507 `CONTENT_EXPORT_FAILED`(저장 원자성). 경로 루트 = 설정 `content_dir`(env `SSENBAI_CONTENT_DIR`, 기본 리포 `_workspace/content` — config.py `_REPO_ROOT/parents[3]`). track = lesson_id.split('.')[0], slug = lessons.slug.
  - **감사**: `AuditLog(action='content_edited', resource='lesson:{lesson_id문자열키}', detail={content_version})`. content_version·status·content_versions 이력 불변(발행 경계 소유).
  - **응답 200**: `{lesson_id, status, content_version, updated_at(ISO, 다음 저장 토큰), concept(에코)}`.
- **lesson.v1 metadata.updated_at 노출**: `lesson_doc(lesson, viewer)` — `can_read_unpublished(viewer)`(instructor+)일 때만 `metadata.updated_at`(ISO) 추가. 학습자/비인증/seed(viewer=None) 응답은 픽스처 동형 유지(roundtrip deep-diff=0 불변). GET /lessons/{id}가 viewer 전달.
- **에러 shape 확장**: `ApiError`에 optional `detail` 추가 → `{"error":{"code","message","detail?}}`. 인라인 편집 4xx가 detail(status/updated_at/violations) 실림.
- 검증: alembic 0008 head + seed 왕복 deep-diff=0 + pytest 159 passed(신규 test_concept_edit.py 12건, test_rbac 매트릭스 갱신). 테스트는 tmp `content_dir`로 dual-write 리다이렉트(실제 콘텐츠 파일 무오염).

### FINDING-1 수정 — export 정준 키 순서 정규화 (2026-07-07, QA 반려 대응)

- **결함**: JSONB가 키 순서를 정규화(길이→바이트순)해 GET→편집→PUT 왕복 후 export가 전체 키 재정렬로 재작성 → git diff 오염(D7 위반).
- **수정 1**: `service.py`에 `normalize_concept_key_order`(+`_norm_order`/`_KEY_ORDER`/`_CHILD_CTX`) — concept.v1 스키마 서술 순서(content-schema §3/§3.1/§3.2) 기반 재귀 정렬. flow 블록은 type별 디스패치(text/visual/formula/code), 알 수 없는 키는 삭제 없이 정준 키 뒤에 입력 상대 순서로 보존(전방호환), 알 수 없는 블록 type은 원래 순서 통과. `_serialize_concept`가 정규화 후 dumps하고, `edit_concept`도 검증 직후 정규화해 **DB 저장·export·응답 에코 모두 정준 순서**(shared-types "서버 정규화 반영" 이행).
- **수정 2(일회 정규화)**: `_workspace/content/*/*/concept.json` 5개 + `frontend/src/content/*/*/concept.json` 5개 전부 `_serialize_concept`로 재직렬화 — **파일별 재직렬화 전후 deep-diff==0 assert 통과**(의미 무변경), 재실행 멱등(전 파일 byte-stable) 확인. 8개 REWROTE/2개 NOOP. 주요 재정렬: flow formula 블록 `note·plain·vars`→`vars·note·plain`(정준), cv compact 인라인 배열→2-스페이스 전개, optimization 말미 개행 추가. 이후 저자 순서 == export 순서 → 편집이 최소 diff.
- **회귀 테스트 2건 추가**(`test_concept_edit.py`): (a) 재귀 역순 스크램블 입력 PUT → export 파일이 정준 직렬화와 바이트 동일 + 재PUT 멱등 + 에코 키 순서 확인, (b) 정규화기 단위 — 알 수 없는 키 보존·deep-diff==0·멱등.

### 슬라이스2 — 제한 스타일 스팬 게이트 (content-schema §3.2 / §8-16, 2026-07-07)

- **범위**: `validate_concept`(PUT /concept, 422 `CONCEPT_INVALID` violations[])에 §8-16 단언 추가. 슬라이스1 검증 위에 additive — 상태/잠금/기존 구조 검증·응답 shape 불변.
- **검사 대상 = 산문 md 필드만**: `_iter_prose_md(node, path)`가 섹션 서브트리를 재귀하며 **key가 `_md`로 끝나거나 {`note`,`plain`,`one_liner`}인 문자열**만 (경로, 텍스트)로 수집. 이 키 규칙으로 flow `text/visual.body_md`·`code.explanation_md`·`formula.note/plain`·레거시 `body_md`·`depth.*.body_md`·`summary.one_liner`·`narrative.*_md`를 포괄하고, **`code.code`·`formula.katex`·viz id·`binds_cells`·id/title 등 비-md 문자열은 자연 제외**(md 아님).
- **단언(`_restricted_span_violations`)**: 실제 태그(`<(span|font|p)\b…>`, `<` 직후 태그명·공백 없음)만 매칭 → ① `style=` 속성 포함 반려, ② `<font>` 반려, ③ `<span data-X>`의 X가 color/size/align 밖이거나 값이 enum(color:primary|emphasis|muted · size:small|large · align:left|center|right) 밖이면 반려, ④ 태그 내 `#[0-9a-f]{3,8}` hex 리터럴 반려. 위반 위치는 `sections[{id}].….{md경로}: 사유` 컨벤션.
- **오탐 방지**: 태그명 직후(공백 불허) 매칭이라 수식 `$x < span$`(공백)·`$a<b$`(span/font/p 아님)는 트리거 안 함 — 회귀 테스트 `test_math_inequality_not_false_positive`로 확인. 산문 md 외 필드(katex/code)는 애초에 수집 대상 아님.
- **실측 422 예**: `data-color="red"`+`style="color:#f00"` 섞인 flow text.body_md →
  `["sections[intro].body.flow[0].body_md: data-color=\"red\" 비허용 값(emphasis|muted|primary)", "…: style= 속성 금지(<span>)", "…: 원시 hex 색상 리터럴 금지(디자인 토큰 enum만)"]`. 같은 섹션 formula.note의 `$x < y$`는 무위반.
- **테스트 5+2건 추가**: 허용 스팬 3종(color/size/align) 통과 · style= 반려 · `<font>` 반려 · `data-color="red"`(비enum) 반려 · `data-color="#ff0000"`(hex) 반려 + 수식 오탐 무반려. `cd backend && .venv/bin/python -m pytest tests/ -x -q` → **167 passed**.
- 검증: pytest **161 passed** + seed 왕복 deep-diff=0 재확인.

## F-DIAG-001 진단 도메인 (2026-07-13)

- **범위**: `app/domains/diagnostics/`(models·schemas·scoring·router·service) + alembic 0010(diagnostic_items/sessions/responses/funnel_events — 계약 db-schema 0010 DDL 그대로) + `core/security.py` 익명 토큰 헬퍼(`new_diagnostic_token`/`verify_diagnostic_token`, refresh 선례: SHA-256 해시 저장·compare_digest) + seed_assessments(게이트 라이트 17~19) + test_diagnostics.py 16건.
- **엔드포인트(계약 §8.2 그대로)**: `POST /diagnostics/sessions`(OptionalUser, 익명 IP 레이트리밋 5/시간 — `SSENBAI_DIAG_RATE_LIMIT/WINDOW_SEC`) · `POST /diagnostics/sessions/{sid}/responses`(일괄 제출·결정론 채점) · `GET …/result` · `POST …/claim` 🔒 · `POST /events`(prefix 없는 events_router 분리, main.py 별도 등록).
- **리댁션**: 세션 시작 응답 옵션은 `RedactedOption{id, body_md}` — correct·explanation_md **필드 자체가 모델에 없음**(exclude 아님). 해설은 result.review에서만 노출.
- **채점(scoring.py 순수 함수)**: `score_session(items, answers)` — DB/IO 0, readiness_pct=round(100*정답/전체) 균등 가중, 6영역 항상 고정(뱅크에 없는 유형 total 0·label 서버 제공), single_choice 정답 정확히 1개 강제(위반 ValueError). recommended_lesson/recommended_start는 레슨 조회가 필요해 service가 enrich.
- **추천**: recommended_start = 오답 문항 binds_lesson(부재 시 concept_tags↔lessons.key_concepts 매칭 — 태그 `{track}.{slug}`의 slug를 key_concepts 정규화(소문자·공백/`/`→`-`)와 대조, 커리큘럼 순서 최선두) 후보 중 Track.position→Course.position→Lesson.position 최선두. 전부 정답 시 null.
- **result 영속**: 채점 결과 JSONB 통저장(결과 페이지 단일 read). `claimed`는 저장값이 아니라 **조회 시점 세션 user_id 기준으로 재계산**(claim 후 정합).

### 계약 대비 결정사항 (모호 지점 — tech-lead 확인 요망)

1. **뱅크 멤버십**: `diagnostic_items`에 bank 컬럼이 없어(계약 DDL) MVP 단일 뱅크 `diag-core-v1` = "usage에 diagnostic 포함 + status='published' 문항 전체"로 정의(`service.KNOWN_BANKS` 레지스트리). 미지 slug → 404 BANK_NOT_FOUND. 다중 뱅크 도입 시 스키마 확장 필요.
2. **published 전용 노출**: 학습자 조회 경로 원칙에 따라 세션 출제는 `status='published'` 문항만. **현재 실뱅크(diag-core-v1.json) 8문항이 전부 in_review → 발행 전까지 세션 시작은 404**(발행 게이트 통과 후 동작). 계약이 상태 필터를 명시하지 않아 원칙 적용.
3. **출제 순서**: 뱅크 파일 내 순서를 저장할 컬럼이 없어 `item_key` 오름차순으로 고정(결정론·세션 재현은 sessions.item_ids가 보장).
4. **미완료 세션 claim**: 계약 미규정 — 409 SESSION_NOT_COMPLETED 반환(claim 응답이 result shape이므로 완료 전 귀속 불가로 해석).
5. **review[].recommended_lesson**: 계약 문언이 정오답 조건을 달지 않아 정답 문항에도 바인딩 매핑을 제공(gap_tag만 정답 시 null).
6. **completed_at**: `…Z` 서픽스 ISO(계약 예시 형식).
- **시드**: `seed_assessments`는 `_workspace/content/assessments/*.json`(schema_version==assessment.v1) 발견→item_key 업서트+프룬, seed_curriculum 이후 실행(binds_lesson 실존 검증). 파일 부재 시 경고 후 스킵(병렬 저작 가정). 게이트 라이트: id 유일·enum·concept_tags≥1·single_choice 정답 1개·오답 explanation_md 필수·binds_lesson 실존 — 위반 시 RuntimeError 중단. 실뱅크 8문항 게이트 통과·적재 확인(seed OK, roundtrip deep-diff=0).
- **검증**: test_diagnostics.py 16 passed + 전체 회귀 183 passed. alembic 0010 head, dev DB upgrade 적용 완료.

## F-DIAG-001 QA 후속 정합 3건 (2026-07-13, QA 리포트 리스크 2~4)

- **gap_tag 뱅크 문안 서빙**: `diagnostic_items.gap_tag varchar(80) NULL` 추가 — **0010 마이그레이션 직접 수정**(브랜치 로컬 전용이라 신규 0011 대신, dev DB는 downgrade 0009→upgrade head→재시드로 적용). seed 업서트 `gap_tag=item.get("gap_tag")`, scoring `review[].gap_tag = 뱅크 gap_tag 문안(부재 시 concept_tags[0] 폴백, 정답 null)`. 계약 동기화: db-schema.sql 0010 섹션(additive 2026-07-13 주석)·api-spec §8.3 예시("data leakage")·§8.4 규칙·shared-types.md·frontend types.ts 주석.
- **추천 후보 = 학습 가능한 레슨만**: `_curriculum_order`에 `Lesson.status IN _servable_statuses() AND deleted_at IS NULL` 필터 — **문항 서빙 게이트와 동일 게이트 공유**(기본 published만, `SSENBAI_DIAG_INCLUDE_IN_REVIEW=true` 개발 플래그 시 in_review 포함). draft 스텁 레슨(ml.* 등 콘텐츠 미시드)은 항상 제외 → ml 전용 태그 문항 recommended_lesson=null(프론트 /curriculum 폴백). binds_lesson이 비학습가능 레슨을 가리키면 by_key에서 빠져 태그 폴백→null로 동일 적용. 부수 효과: diag-next-prompt-overfit-001(math.overfitting 태그 보유)은 draft ml 레슨 대신 **math.generalization-high-dim**으로 추천됨(정합 — 학습 가능).
- **mock 실뱅크 동기화(frontend/diag-core-mock.ts)**: item_key 3건(diag-next-prompt-overfit-001·diag-imbalanced-acc-001·diag-drift-first-001), difficulty 4건(leakage·eval-mode→hard, drift→medium, **cosine→easy** — QA 리포트의 3건 외 추가 편차 발견·동기화), gap_tag 8건 뱅크 문안 그대로(코사인 유사도→"cosine similarity"), `concept_tags/binds_lesson` 필드를 `gap_tag/recommended_lesson`(서버 _resolve_lesson 결과 동형)으로 재정의 — 정답 문항에도 recommended_lesson 매핑 제공(서버 동일), ml 전용 4문항은 null. LESSON_RANK/START_META를 학습 가능 math 레슨으로 재구성.
- **검증**: pytest **185 passed**(기존 184 + 신규 test_recommendation_excludes_unlearnable_lessons — 플래그 True/False 양방향 결정론 단언, 기존 채점 테스트는 monkeypatch로 게이트 명시 고정). dev DB 재시드 후 uvicorn:8002 e2e — 전 오답 제출 시 gap_tag 8건 전부 뱅크 문안, ml 전용 4문항 recommended_lesson=null, recommended_start=math.data-representation(L1); 혼합 제출 시 정답 문항 gap null+추천 매핑 유지, recommended_start=math.information-theory-loss. `npx tsc --noEmit` 0 에러.

## F-CONTENT-001 진단 문항 검수·발행 API (2026-07-13, api-spec §8.6)

관리 콘솔용 `GET /admin/diagnostics/items` + `PUT /admin/diagnostics/items/{item_key}/status`. 라우터는 diagnostics 도메인 내 `admin_router`(prefix `/admin/diagnostics`)로 분리해 main.py 등록 — 학습자 라우터(익명 허용)와 가드 체계가 달라 섞지 않음.

### 구현 결정

- **RBAC = `content.edit`(instructor/org_admin/super_admin)**: 목록·전이 모두 curriculum 인라인 편집(PUT concept)과 동일한 `require_permission("content", "edit")` 재사용. **발행 전용 상위 권한은 permissions.py에 부재**(admin.console은 super_admin 콘솔 접근용이지 콘텐츠 발행 권한이 아님)하여 계약 지침대로 published 전이도 동일 권한 채택 — content-pipeline §7의 author/reviewer/publisher 분리가 도입되면 published 전이 가드만 교체하면 됨(tech-lead 인지 요망).
- **관리자 out 모델 분리**: `AdminDiagnosticItemOut`/`AdminOptionOut` 신설 — 학습자 리댁션 스키마(`RedactedOption` 등)와 재사용 금지 원칙. options의 `correct`·`explanation_md` 포함, `stimulus`는 원본 JSONB 무손실 패스스루(학습자용 StimulusOut의 키 생략 직렬화와 달리 관리자 뷰는 원본 그대로).
- **상태 전이 맵**(`service.STATUS_TRANSITIONS`): 전진 draft→in_review→approved→published, 반려 in_review|approved→draft, 회수 published→draft. 그 외 409 `INVALID_STATUS_TRANSITION`(detail {from,to}). 자기 전이(draft→draft)도 맵 외라 409.
- **git dual-write**: 대상은 `{content_dir}/assessments/diag-core-v1.json` **하나뿐**(draft-parts/ 등 병렬 저작 파일 불가침). json.load 순서 보존 + status 값만 in-place 치환 + `dumps(ensure_ascii=False, indent=2)+"\n"` 원자적 재작성(mkstemp→os.replace, concept 편집과 동일 규약). 실뱅크 파일이 이 직렬화와 **바이트 왕복 동일함을 실측**(2026-07-13) — diff는 status 한 줄. 파일/항목 부재는 `logger.warning` 후 스킵(DB 전이는 수행 — 계약 지침), 쓰기 실패는 rollback + 507 `CONTENT_EXPORT_FAILED`.
- **감사**: 전이 성공 시 `audit_logs`에 `diagnostic_item.status_changed`, resource `diagnostic-item:{item_key}`, detail {from,to}.
- **q 검색**: `stem_md ILIKE %q%`(escape 처리 — `%`/`_`/`\` 리터럴 매칭). 정렬 item_key 오름차순 고정(계약).
- **시드와의 상호작용 주의**: `seed_assessments`는 뱅크 파일 status를 그대로 업서트하므로 **발행 후 재시드해도 정합**(dual-write가 파일도 갱신했기 때문). dual-write가 스킵된 문항(파일에 없는 경우)은 재시드 시 DB 상태가 파일 기준으로 되돌아갈 수 있음 — 정본 파일 밖 문항의 상태 전이는 저작 병합 후 재수행 필요.

### 검증

- `tests/test_admin_diagnostics.py` 신설 21건: 권한(401/403/200)·목록 shape/정렬/관리자 필드·필터(status/item_type/q/복합/무결과/enum 422)·유효 전이 체인(draft→…→published→draft 회수)·반려 2종·무효 전이 6종 파라미터라이즈(409+DB 미반영)·감사 로그·dual-write(파일 반영 바이트 단언·항목 부재 스킵·파일 부재 스킵)·404. dual-write는 tmp content_dir 픽스처로 실파일 미오염.
- 전체 회귀 **206 passed**(기존 185 + 신규 21).

### 엔드포인트 준비됨 (frontend-engineer·qa-integration 통지용)

| 엔드포인트 | 응답 shape |
|---|---|
| GET /admin/diagnostics/items 🔒content.edit | `{items: AdminDiagnosticItem[]}` (shared-types.md — correct·explanation_md 포함, item_key asc) |
| PUT /admin/diagnostics/items/{item_key}/status 🔒content.edit | `{item_key, status}` / 409 INVALID_STATUS_TRANSITION / 404 ITEM_NOT_FOUND / 507 CONTENT_EXPORT_FAILED |

## notebook `frameworks{}` → `implementations[]` 이관 (data·backend·engine)

계약: `_workspace/contracts/notebook-implementations-migration.md`. 리비전 `0011_cell_implementations`.

### 구현 결정

- **스택 enum 단일 원천**: `curriculum/schemas.py`의 `Stack` Literal(18종)에서 `STACKS`·`STACK_CHECK_SQL`을 `get_args`로 파생한다. DB CHECK 본문·시드 검사·Pydantic 검증이 모두 이 한 곳을 본다(목록이 코드에 두 번 등장하지 않음). alembic 0011만은 목록 스냅샷을 자체 보유한다 — 애플리케이션 상수를 import하면 이후 enum 변경 시 과거 리비전의 의미가 흔들린다.
- **구현 순서**: `FRAMEWORK_ORDER` 상수 삭제. 순서는 `CellVariant.position` ASC(동률 시 `stack` ASC) — 저작 데이터가 결정하며 코드에 스택 이름이 남지 않는다.
- **`_upsert_impl` + 프루닝**: 셀별로 픽스처에 존재하는 `(stack, difficulty)` 집합을 모으고 그 밖의 행을 DELETE한다. 미프루닝 시 왕복 diff가 깨진다.
- **§2.4 불변식 단언**: `verify_implementation_invariant`가 같은 `(cell_id, stack)`의 모든 행이 동일한 `role`·`position`·`archived`를 갖는지 시드 검증 단계에서 확인한다(별도 `cell_implementations` 테이블을 두지 않은 대가).
- **hard 폴백**: `execution_proxy.service`가 hard 행 부재 시 medium을 재조회한다. **엔진에는 실제 서빙된 행의 난이도(`served_difficulty`)를 보내고, 응답의 `difficulty`만 요청 회차(hard)로 덮어 반환한다** — 판정은 실제 변형 기준, 진도 축은 hard 유지. (QA FAIL-1 수정, 아래 참조.)

### tensorflow enum 충돌 — 리더가 스키마 쪽에서 해소(2026-07-19)

이관 중 발견한 모순: 계약 §2.1의 등록 enum 18종에 `tensorflow`가 없는데 §4.1·§6.1(5)는 tensorflow 구현의 **보존**을 요구했다(보존분은 `cell_variants` 행으로 적재되므로 CHECK와 충돌). 3차 개정 당시 enum 누락이 원인이었고, **리더가 `docs/content-schema.md` §4.0 등록 enum에 `tensorflow`를 추가(보존 전용·신규 저작 금지)** 하여 근본 해소했다. 초기 임시 조치였던 `archived OR (stack IN ...)` 특수 CHECK는 **철회**했다.

현재 상태:

- **등록 enum 19종** — `Stack` Literal(backend `curriculum/schemas.py`) · engine `app/schemas.py` · DB CHECK가 모두 19종으로 일치. `STACK_CHECK_SQL`은 여전히 Literal에서 `get_args`로 파생하므로 목록은 코드에 한 번만 존재한다.
- **DB CHECK는 단일 규칙** — `stack IN (19종)`. archived 여부와 무관하며, `archived=true` 행에 `stack='keras'`를 넣어도 거절됨을 실측 확인했다.
- **신규 저작 금지는 저작 게이트가 강제** — `PRESERVED_ONLY_STACKS = {"tensorflow"}`(schemas.py). 시드의 `_assert_stacks`가 `implementations[]`에 보존 전용 스택이 오면 반려하고, `archived_implementations[]`에만 허용한다. DB는 "무엇이 유효한 스택인가"만 알고, "무엇을 새로 저작해도 되는가"는 저작 게이트가 판단한다 — 관심사 분리.
- **레거시 어댑터의 tensorflow 처리**: 구 `frameworks{}` 문서에 tensorflow가 있으면 `implementations[]`로 변환된 뒤 저작 게이트에 걸려 시드가 실패한다. 어댑터가 archived를 추측하지 않는다는 계약 D4를 유지한 결과이며, 저작자가 수동으로 `archived_implementations[]`로 옮겨야 한다(에러 메시지가 이를 안내). 회귀 테스트 있음.
- **§6.1(6) 성립 확인** — `{"stack":"tensorflow"}` validate → **404 VARIANT_NOT_FOUND**(실측). tensorflow가 enum에 등록되어 Pydantic을 통과하고 archived 필터가 거절한다. 이전 보고의 422는 해소되었다. 미등록 스택(`keras`)은 그대로 422.
- **엔진 픽스처 스윕 — 보존분 블록 정합 검증 복원**: tensorflow가 엔진 enum에도 등록되어 archived 24건을 포함한 **72건 전건을 다시 판정 검증**한다(엔진은 stack을 판정에 쓰지 않고 echo만 하므로 동일 경로를 통과). 보존 데이터가 조용히 깨지는 것을 막는다. 의도적 에러 셀 단언도 9건으로 복원.

**frontend 후속 필요**: `frontend/src/lib/types.ts`의 `Stack`은 현재 18종으로 `tensorflow`가 빠져 있다(§6.4(1) 4곳 집합 일치 위반). 프론트 담당이 19번째 항목을 추가해야 하며, 렌더러는 `archived_implementations`를 읽지 않으므로 **UI 동작 변화는 없다**(타입 집합 일치 목적).

### QA FAIL-1 — hard 폴백이 런타임에서 항상 422 (수정 완료)

**증상**: hard 변형이 없는 구현(scratch 2변형)에 `difficulty:"hard"` 검증 요청 → 항상 422 `CONTENT_INVALID`("hard must not have distractors"). 학습자가 해당 셀을 졸업할 수 없다.

**원인**: 폴백 시 medium 행을 서빙하면서 엔진 payload의 `difficulty`는 요청값 `"hard"`로 보냈다. `engine/app/matcher.py:validate_content`는 **받은 difficulty** 기준으로 규칙을 적용하므로, medium 필수 조건(`len(distractors) == len(blocks)`)을 만족한 폴백 변형이 hard 금지 조건(`distractors == 0`)에 **반드시** 걸린다. 계약 D6가 런타임에서 성립하지 않았다.

**수정**(`execution_proxy/service.py`, 엔진 무변경): `served_difficulty`를 도입해 엔진에는 실제 서빙된 난이도를 보내고, 200 응답의 `difficulty` 필드만 요청값으로 덮어 반환한다. 폴백이 일어나지 않은 경로에는 덮어쓰기가 적용되지 않는다(`served_difficulty != req.difficulty` 조건).

**왜 219건이 못 잡았나 — 목 충실도 문제**: 프록시 테스트의 `engine_mock`이 수신 payload와 무관하게 **고정 canned 응답**을 돌려줬다. 엔진의 난이도 규칙이 실행되지 않으니 잘못된 difficulty를 보내도 200이 났다. 유일 저작분 cv 픽스처가 전 구현에 hard를 갖고 있어 폴백 경로 자체도 실행된 적이 없었다.

**목 충실도 보강**: `engine_mock`이 이제 (a) 수신 `difficulty`·`stack`을 echo하고(프록시의 덮어쓰기를 관찰 가능), (b) `_engine_content_rule`로 엔진의 난이도별 distractor 규칙을 그대로 적용해 위반 시 422를 반환한다(정본: `engine/app/matcher.py:validate_content`). **엔진 규칙이 바뀌면 이 헬퍼도 함께 갱신해야 한다** — 주석에 명시.

**회귀 테스트**: `test_hard_falls_back_to_medium`(계약 §6.1(7)) — 200 + 엔진 payload `difficulty=="medium"` + medium 변형 + 응답 `difficulty=="hard"`. 수정을 되돌리면 이 테스트가 실제로 실패함을 확인했다(가짜 그린 아님). `test_hard_fallback_does_not_apply_when_hard_exists`로 정상 경로 미오염도 확인.

### manifest의 golden 선언 — 노트북 존재 → 골든 자산 존재 (0012)

**증상**: 프로그래밍 트랙 노트북 8종 시드 시 왕복 deep-diff 8건 — `manifest.golden: 원본 픽스처에 없음`.

**원인**: `_lesson_manifest`가 `if has_notebook: manifest["golden"] = "golden/"`로 노트북 보유만으로 golden을 선언했다. MVP는 골든을 쓰지 않으므로(static_output 대체) 신규 저작 레슨에는 `golden/`이 없고 픽스처도 선언하지 않는다. cv 레퍼런스 레슨만 실제 디렉터리를 가진다.

**선택한 신호와 근거**: 콘텐츠 디렉터리의 **`golden/` 실재**를 시드가 `lessons.has_golden`(0012 신규 컬럼)에 기록하고, 직렬화는 이 컬럼만 본다.

- `golden_outputs` 테이블은 **신호로 쓸 수 없다** — P-Gate 자산이라 시드가 한 행도 적재하지 않는다(실측 0행). 이걸 조건으로 삼으면 cv도 golden 선언을 잃어 왕복이 반대 방향으로 깨진다.
- 픽스처에 `golden` 키를 추가하는 반대 방향 수정은 배제 — 존재하지 않는 디렉터리를 선언하게 되고 MVP 표준에 어긋난다.
- 채택안은 기존 패턴과 동일하다: `applied`/`viz_index`가 nullable 컬럼의 존재 여부로 manifest 키를 결정하는 것과 같은 구조이며, 파일시스템 조회는 시드 시점에만 일어나고 API 서버는 콘텐츠 디렉터리를 읽지 않는다.
- 0012는 기존 행 백필로 cv만 `true`로 올린다. 이후로는 시드 재실행이 디렉터리 실재로 덮어쓴다.

**결과**: `has_golden=true`는 cv 1건, 노트북 보유·golden 미선언 8건(프로그래밍). 실 API에서 cv manifest는 `golden: "golden/"` 유지, `programming.pandas-explore`는 미선언 확인.

### 검증 결과

- `alembic upgrade head` → 0012, `downgrade`→`upgrade` 왕복(0011·0012) 모두 성공.
- `\d cell_variants`: `stack varchar(24)`·`role`·`position`·`archived` 존재, `framework` 없음. `stack='keras'` INSERT는 `ck_cell_variants_stack` 위반으로 거절.
- `scripts/seed.py` 2회 연속 → **roundtrip deep-diff=0**, 불변식 위반 0. 적재 행 72건(numpy pos0 scratch / pytorch pos1 practice / tensorflow pos0 practice archived, 각 24).
- `pytest -q` backend **220 passed**(신규 `test_notebook_normalize.py` 10건 + FAIL-1 회귀 2건 포함), engine **34 passed**(엔진 무변경).
- 실 API: `GET /lessons/cv.image-classifier-cnn/notebook`에 `frameworks` 키 0건, `implementations`=[numpy, pytorch] 순서, `archived_implementations`=[tensorflow].
- `PUT /me/progress` `{stack,...}` 멱등 재호출 → 행 1개 유지, `GET /me/progress`의 `cell_states[*]`에 `framework` 없음.

### 엔드포인트 준비됨 (frontend-engineer·qa-integration 통지용)

| 엔드포인트 | 응답/요청 shape 변경 |
|---|---|
| GET /lessons/{id}/notebook | 코드 셀: `frameworks{}` 제거 → `implementations: {stack, role, variants{easy,medium,hard?}}[]` + archived 존재 시에만 `archived_implementations[]` (없으면 키 자체 생략) |
| POST /notebooks/{id}/cells/{cid}/validate | 요청 `framework` → `stack`. 미등록 스택(`keras` 등) 422. archived 구현(`tensorflow`) 404 VARIANT_NOT_FOUND. hard 부재 시 medium 폴백(응답 difficulty는 hard echo) |
| PUT /me/progress · GET /me/progress | `framework` → `stack` (`ProgressUpdate`, `cell_states[*]`) |

## 노트북 셀 typed output `outputs[]` — backend (2026-07-29)

계약: `_workspace/contracts/notebook-cell-outputs.md`(tech-lead 정본). 계약 §7.2 backend 항목 전량 + §7.5 자산 동기화.

### 구현 결정

- **0016 마이그레이션 — `cell_variants.outputs JSONB NULL`**: 기본값 없음·백필 없음. `static_output`(Text, 필수)은 손대지 않았다(D1). downgrade는 컬럼 드롭이며 `downgrade -1` → `upgrade head` 왕복을 실측 확인했다.
- **`variant_to_dict`는 값이 있을 때만 키 방출**: `distractors`/`hints`와 동일 패턴. 이것이 레거시 1037 변형의 바이트 불변과 시드 왕복 `deep_diff == 0`이 성립하는 지점이다.
- **`_LOCKED_VARIANT_FIELDS`에 `outputs` 추가**: 인라인 편집기가 이미지 경로·표 데이터를 무가드로 덮어쓰는 경로를 차단(계약 §6.1 주의). 잠금 diff 가드는 `s_var.get(f) != r_var.get(f)`라 "키 생략 == null"이 그대로 유지된다.
- **검증은 구조만(계층 A)**: `_validate_variant`에 V17~V23을 추가했고 **파일시스템에 접근하지 않는다**(D9). 자산 실재·선언 픽셀 일치·재현 소스 실재는 발행 게이트 단언 8-1의 몫이다. V24는 별도 코드가 아니라 **기존 `static_output: 문자열 필수` 단언을 `outputs` 유무와 무관하게 그대로 두는 것**으로 충족했다(완화 0).
- **선택 필드의 null 취급이 두 층에서 다르다**: 변형 수준 `outputs: null`은 부재와 동일 취급(distractors/hints 선례·잠금 가드 주석과 일관). 반면 **원소 내부**의 선택 필드(`index`/`dtypes`/`caption`/`truncated`/`ename`/`evalue`)는 명시 null을 반려한다 — "값이 없으면 키 생략"이 FE·엔진 공통 확정이기 때문. `table.rows`의 셀 값 null은 정상 값이므로 예외.
- **[계약 밖 추가 — 리더 확인 필요] `_canonical_outputs`**: PostgreSQL JSONB는 객체 키를 (길이, 바이트) 순으로 재정렬해 저장한다. 저작 원문 `{"type":"stream","text":…}`가 읽을 때 `{"text":…,"type":"stream"}`으로 돌아오는 것을 실측했다. 변형 수준 키 순서는 `variant_to_dict`가 파이썬에서 조립하므로 안전하지만 **배열 원소 내부는 DB가 정한다**. 정규화하지 않으면 typed 저작분의 git dual-write 내보내기가 저작 파일과 바이트 불일치하는데, `deep_diff`는 dict 비교라 **통과해 버려서 조용히 샌다**. `variant_to_dict`가 계약 §2.2 순서로 되돌리도록 했고 미지 키는 뒤에 원순서로 보존한다. 레거시 1037 변형은 `outputs`가 없어 이 경로를 타지 않는다.
- **`sync-viz-assets.py`에 `outputs/` 복사 분기(§7.5)**: 별도 스크립트를 만들지 않았다. `visualizations/` 경로는 한 줄도 바꾸지 않았다. `outputs/`는 **`visualizations/` 유무와 독립**이라 index.json 글롭이 아니라 레슨 디렉토리를 직접 훑는다(셀 출력만 있고 시각자료가 없는 레슨이 정상적으로 가능). 재현 소스 제외는 **최상위 `outputs/src/`만** 대상으로 경로를 비교한다 — `ignore_patterns("src")`를 쓰면 셀 id가 우연히 `src`인 하위 디렉토리까지 사라진다.

### 미해결 / 다음 담당자에게

- **`tests/test_notebook_edit.py`가 사전 실패 16건**(내 변경 이전부터). `CODE_CELL = "nb-s1-raw-types"` / `MD_CELL = "nb-s1-intro"`가 재저작된 `programming/python-bridge` 노트북에 더 이상 없어 `next()`가 `StopIteration`을 낸다. 잠금 가드·토큰 회귀를 지키는 테스트가 통째로 무력화된 상태다. 신규 `test_notebook_outputs.py`는 같은 함정을 피해 셀 id를 문서에서 동적으로 찾는다.
- 발행 게이트 단언 8-1(자산 실재·픽셀 일치·재현 소스 실재·`outputs/` GIF 금지)은 **미구현**. `docs/content-schema.md` §8·`content-pipeline` 게이트 소관이라 이번 범위 밖으로 두었다.
- 백엔드 이미지 서빙 라우트 `GET /lessons/{key}/outputs/{path}`는 계약대로 P-Gate 유예. MVP는 mock/api 모두 Next.js `public/`을 쓴다.
- `_workspace/contracts/db-schema.sql`에 `cell_variants.outputs` 반영은 tech-lead 소관이라 손대지 않았다.
## 2026-08-02 — Tech News MVP v2 live 적용(0017)

- 실제 로컬 DB가 기존 작업트리 예상 `0010`보다 앞선 `0016`이어서, 뉴스 전환을 `down_revision="0016"`인 `0017_news_v2.py`로 포팅했다.
- 마이그레이션 전 기존 v1 테이블을 `/tmp/ssenbai-news-v1-before-0017.sql`에 백업했다.
- 실제 PostgreSQL에서 news.v2 통합 테스트 18/18 PASS 후 `0016→0017` upgrade 적용, `alembic current = 0017 (head)` 확인.
- 전체 콘텐츠 시드 대신 `scripts/seed_news.py`로 뉴스만 2회 멱등 적재했다. 매회 50건, 공개 응답 roundtrip deep-diff=0.
- API PID 72593을 `/Users/hobongs/Desktop/SsenbAI/backend`에서 `127.0.0.1:8000`으로 재시작했다.
- 실제 `GET /news`: `news.v2`, 5주·50건, exact 9키, `week_start DESC/rank ASC`, `evidence_urls` 비노출 확인.
- 브라우저 `/news`: 5개 주차·50카드·150 TLDR 문장·50 HTTPS 원문 링크, 필터 0개, 권리 안내 메일 노출 확인.

## F-PAPER-001 — Paper 경향 Core API (2026-08-02)

### 구현 결정

- **도메인 격리**: `app/domains/papers/`를 신설하고 기존 `ops.Paper` 최소 ORM을 canonical Paper 모델로 이전·확장했습니다. 공개 `GET /papers`는 PostgreSQL만 조회하며 OpenAlex·Crossref·원문·LLM을 호출하지 않습니다.
- **0018**: 뉴스 `0017` 다음에서 기존 `papers.url`을 `canonical_url`로 승격하고 `paper_key/source_provider/external_id/doi/license*/venue`를 추가했습니다. `paper_issues`, `paper_issue_items`, `paper_period_rankings`와 published partial index를 계약 그대로 생성했습니다. 과거 월 순위를 현재 인용수로 평가할 수 있도록 `ranking_as_of >= period_start`이며, 논문 귀속은 `period_start..period_end`로 고정합니다.
- **공개 스냅샷**: week는 `paper_issues.status='published' AND deleted_at IS NULL`인 완전한 Top 5만 반환합니다. month/year는 version group의 status·기간·as-of·정책·발행시각이 전 행 동일하고, rank가 `1..N` 연속이며, 해당 발행시각까지 공개된 eligible weekly item 전체와 정확히 일치할 때만 노출합니다. 최신 version이 부분 발행/불완전하면 그 버전을 건너뛰고 직전 완전 published version을 선택하며, 명시 버전 조회는 404입니다. pagination은 완전성 검사 뒤 적용합니다.
- **content-as-code**: `_workspace/content/papers/{year}/{year}-W{ww}.json`은 canonical 메타·주간 rank·자체 한국어 TLDR을 소유하고, `rankings/{month|year}/{period_key}.v{ranking_version}.json`은 `paper_id` 참조와 immutable ranking basis를 소유합니다. loader는 기간별 `v1..vN` 연속성과 경로/version 일치를 검증하고 과거 스냅샷 파일을 보존하되, 현재 주간 정본과 일치하는 active ranking만 DB import 대상으로 반환합니다.
- **불변 importer**: issue/period advisory+row lock 아래 `draft→in_review→approved→published` 순방향 전이만 허용합니다. 발행된 weekly/ranking은 저장된 전체 payload와 동일한 재import만 no-op이며 수정·강등·행 삭제/재생성을 거부합니다. 점수·인용 업데이트는 같은 기간의 `max(version)+1` 신규 ranking으로만 추가되고 과거 version은 유지됩니다. published 변경이 있을 때 필수 cache hook을 한 번 호출해 `/papers` tag/key를 무효화하며, commit은 호출자 소유입니다.
- **공개 캐시 안전장치**: 실제 Next/CDN purge provider가 연결되기 전까지 `GET /papers`는 `Cache-Control: no-store`를 반환합니다. 따라서 발행 직후 브라우저·중간 캐시의 stale 응답을 허용하지 않습니다. importer의 Redis invalidator hook은 발행 mutation 경계 증거와 향후 서버 캐시 도입 대비용으로 유지합니다.
- **발행 게이트**: 매주 정확히 5편, rank 1..5, TLDR 3..5 비어 있지 않은 문장, 전 기간 paper 중복 금지, `external_id`·`license_code`·주간/기간 선정 근거 비공백, canonical/license HTTPS(PDF 직접 링크 금지), license 확인시각, 2026-01-01 하한, 주차/기간 귀속을 검증합니다. ranking은 `paper-rank.v1`, 점수 0..100, 순위 연속성, `total_score DESC` 후 동점 `citation_count DESC → paper_published_at DESC → paper_id ASC`를 검증합니다. ranking 상태 이상 weekly 전체를 요구하므로 published 스냅샷은 published weekly만 참조합니다.
- **OpenAlex 편집 도구**: `scripts/papers_openalex.py candidates|metrics`가 arXiv source + AI/CV subfield + 날짜 필터로 CC0 후보/인용 스냅샷을 생성합니다. 산출물은 편집 입력이며 API read path와 분리됩니다.

### 실제 wire shape

`GET /papers?period=week&year=2027&week=1` → `PaperTrendResponse`:

```json
{
  "schema_version": "paper-trends.v1",
  "content_status": "published",
  "period": "week",
  "period_key": "2027-W01",
  "range": {"start": "2027-01-04", "end": "2027-01-10"},
  "ranking_version": null,
  "ranking_as_of": null,
  "items": [{"id": "arxiv:2701.00001", "weekly_rank": 1, "period_rank": null, "ranking_basis": null}],
  "total": 5,
  "page": 1,
  "page_size": 5,
  "updated_at": "review.published_at ISO-8601 datetime"
}
```

월/연은 같은 item에 `period_rank`와 `{citation_count,metrics_source,citation_checked_at,venue_tier,venue_score,influence_score,editorial_score,total_score,policy_version,rationale}`를 채우고 `ranking_version/ranking_as_of`를 반환합니다. `updated_at`은 week=`paper_issues.published_at`, month/year=`paper_period_rankings.published_at`이며 완전성 검사 대상입니다. 실제 응답에는 item의 title/authors/venue/paper_published_at/source/issue_key/weekly_rationale/tldr/related_lesson 전 필드가 포함되며 abstract는 노출하지 않습니다. 모든 200 응답은 CDN purge 연동 전까지 `Cache-Control: no-store`입니다.

### 검증 증거

- `pytest tests/test_paper_content.py`: **15 passed** — JSON schema/gate, versioned 경로 보존, lifecycle, 필수 문자열/HTTPS, ranking policy/tie-break, query validation, OpenAlex MockTransport.
- `SSENBAI_TEST_DB=ssenbai_test_papers_qa2 pytest tests/test_papers_api.py`: **10 passed** — 실제 PostgreSQL→FastAPI wire, published no-op/불변성, v2 추가와 v1 보존, partial 최신 version 폴백, pagination/version, cache hook과 week/month `no-store` header, unpublished 404, 422 error code.
- 전용 빈 DB `alembic upgrade head`: Paper 단독 브랜치에서 **0001→0017 성공**; 통합 브랜치에서는 뉴스 `0017` 뒤 Paper `0018→0019→0020` 단일 head로 재배치했습니다.
- 실제 `_workspace/content` loader: **paper issues 31**, ranking snapshots **8**(월 7 + 연 1), ranking items 합계 **310** 정상 검증.
- 격리 DB 전체 backend pytest: **192 passed**(기존 회귀 없음; JWT 개발 키 길이 경고만 존재).

### 로컬 검수 API (2026-08-03)

- 프로덕션 기본값은 기존처럼 `published`만 노출한다.
- `SSENBAI_PAPER_INCLUDE_IN_REVIEW=true`일 때만 주간·월간·연간의 완전한 `in_review`/`approved`
  DB 스냅샷을 반환하며, 응답 `content_status`와 UI 검수 배너에 실제 상태를 보존한다.
- `init.sh`는 로컬 검수를 위해 이 플래그를 백엔드 프로세스에만 주입한다. 발행 상태 변경이나
  frontend fixture 폴백은 하지 않는다.

## F-PAPER-001 후속 — 한글 제목·구조화 TLDR 계약 (2026-08-02)

- `paper-trends.v1`에 원제 `title`을 보존하면서 자체 한국어 `title_ko`를 필수로 추가했습니다.
- TLDR은 길이 3..5 자유 배열에서 정확히 4개로 강화했고 위치 의미를
  `문제·배경 → 핵심 접근 → 실험·결과 → 의미·활용`으로 고정했습니다.
- 통합 migration 0019는 `papers.title_ko NOT NULL`을 추가하고 기존 행은 원제로 안전 백필합니다. 기존 3/5단 review 행은
  4단 호환 형태로 옮긴 뒤 `paper_issue_items.tldr_lines` 길이 CHECK를 `=4`로 강화합니다.
- content loader/importer signature와 Core API serializer, Pydantic 입력·출력, frontend runtime validator,
  fixture compiler가 같은 additive 계약을 사용합니다. 내부 weekly/period rank snapshot은 유지합니다.
- 검증: Paper 단독 브랜치 PostgreSQL migration PASS 후 통합 브랜치에서 뉴스 `0017` + Paper `0018→0019→0020` 단일 head와 뉴스·Paper DB↔API **67 passed**,
  31주·155편 모두 `title_ko`와 4단 TLDR, fixture 75응답 compile/check PASS.
- 전체 `alembic check`에는 Paper와 무관한 기존 `news_items` ORM↔마이그레이션 드리프트가 남아 있습니다.
  Paper 0018/0019/0020 테이블·컬럼·제약과 통합 테스트에는 이상이 없습니다.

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

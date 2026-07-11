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
| `GET /lessons/{lesson_id}/visualizations` | viz.v1 index 문서(visualizations/index.json 동형). 없으면 404 `VIZ_NOT_FOUND`. 가시성 가드는 레슨과 동일. |
| `GET /lessons/{lesson_id}/visualizations/{viz_id}` | 자체완결 HTML 에셋(text/html, DB `lessons.viz_assets` — 0006). 부모가 `sandbox="allow-scripts"` iframe(srcDoc)으로 렌더. 응답 CSP 헤더 = index의 `sandbox.csp`. 없으면 404 `VIZ_NOT_FOUND`. 시드 게이트: 외부 네트워크 참조·allow-same-origin 금지. `type:"frames"` 항목은 이 엔드포인트를 쓰지 않는다(HTML 아님 — 아래 assets 참조). |
| `GET /lessons/{lesson_id}/visualizations/assets/{path}` **[향후 — frames 에셋 서빙, 2026-07-07 스펙만 확정]** | `type:"frames"`(content-schema §6.1) 프레임/클립 바이너리 서빙. `path` = index 상대 경로(예: `frames/{viz_id}/{state_id}.webp`). content-type은 확장자 기반(`image/webp`·`image/png`·`video/webm`·`video/mp4` — 그 외 확장자 404), **path traversal 가드 필수**(`..`·절대경로 거부), `Cache-Control: public, max-age=…` 캐시 헤더. 프론트는 `VizBundle.assetBaseUrl` 해석 구조라 mock(public/ 정적 서빙)→API 전환 시 무변경. MVP는 mock 모드로 검증. |
| `GET /news` | news 문서 `{schema_version, items:[NewsItem]}` |

lesson_id 형식: `"{track}.{slug}"` (예: `cv.image-classifier-cnn`).

**커리큘럼 자유 접근 정책(2026-07-06)**: `LessonRef.prerequisites`는 **권장 선행(표시용)** 메타데이터다. 서버·클라이언트 어느 쪽도 이를 근거로 레슨 접근을 잠그지 않는다(접근 가드는 발행 상태 `published`뿐). AI 백그라운드가 있는 학습자는 원하는 레슨만 골라 학습할 수 있다. 문제 난이도 easy→medium→hard **시스템 순차 졸업은 별개 축으로 유지**된다(§3·§4).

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
| `GET /me/progress` 🔒 | `{completed_lessons: string[], cell_states: {"{lesson_id}::{cell_id}": {framework, difficulty, correct_at}}, section_states: {"{lesson_id}::{section_id}": {status: "studying"\|"completed", updated_at}}}` |
| `PUT /me/progress` 🔒 | body 유니온(필드 조합으로 판별): **셀 갱신** `{lesson_id, cell_id, framework, difficulty, correct: true}` → user_cell_state upsert(멱등) + retention_metrics 방문 upsert + (레슨 전 코드셀 정답 시) progress.status='completed' / **섹션 갱신**(2026-07-05, 세부 목차 페이지) `{lesson_id, section_id, state: "studying"\|"completed"}` → user_section_state upsert(0007) — concept.sections에 없는 section_id는 404 `SECTION_NOT_FOUND`, `studying`은 completed를 강등하지 않음(업그레이드 전용), retention 방문 upsert 동일, **개념 전용 레슨은 모든 섹션 completed 시 progress.status='completed'** → 204 |

## 5. RBAC (F-AUTH-001)

역할: `learner | instructor | org_admin | super_admin`. 권한 매트릭스(발췌, `domains/auth/permissions.py` 정본):

| 리소스.행위 | learner | instructor | org_admin | super_admin |
|---|---|---|---|---|
| curriculum.read / lesson.read(published) | ✅ | ✅ | ✅ | ✅ |
| lesson.read_unpublished | ❌ | ✅ | ✅ | ✅ |
| content.edit (F-CONTENT-001, §7) | ❌ | ✅ | ✅ | ✅ |
| validate.execute / progress.write(자신) | ✅ | ✅ | ✅ | ✅ |
| classes.manage | ❌ | ✅ | ✅ | ✅ |
| org.manage | ❌ | ❌ | ✅ | ✅ |
| admin.console (`GET /admin/ping`) | ❌ | ❌ | ❌ | ✅ |

위반 시 403 `{"error":{"code":"FORBIDDEN",...}}`.

## 6. 데모 시드 (scripts/seed.py)

- 사용자: `learner@ssenbai.dev`(learner) / `instructor@ssenbai.dev`(instructor) / `admin@ssenbai.dev`(super_admin), 비밀번호 env `SEED_PASSWORD`(기본 `ssenbai-dev`).
- 콘텐츠: `_workspace/content/curriculum.json` 전체 + `cv/image-classifier-cnn` 레슨(published, content_version=1).
- 시드는 멱등(재실행 안전)이며 적재 후 직렬화 왕복 무손실(deep-diff==0)을 자체 assert.
- **인라인 편집과의 정합(§7·D7)**: 편집 저장은 DB와 `_workspace/content/{track}/{slug}/concept.json`을 **동시 갱신(dual-write)**하므로 재시드는 편집분을 그대로 재-임포트한다(유실 창 0). git 파일 = 내구 소스, DB = 서빙 캐시. 내보내기 직렬화는 이 왕복 무손실 규약(키 순서·optional 키 생략 동형·2-스페이스·`ensure_ascii=false`·末尾 개행)을 따른다.

## 7. 콘텐츠 인라인 편집 (F-CONTENT-001 — 슬라이스1)

관리콘솔 권한 사용자가 학습 페이지에서 개념 산문을 직접 편집·저장한다. 결정 근거·범위 경계는 `decision-inline-editor.md`.

### 7.1 저장 엔드포인트

`PUT /lessons/{lesson_key}/concept` 🔒 (권한 `content.edit` = instructor/org_admin/super_admin)

- **body = `ConceptEditRequest`**(shared-types 정본):
```jsonc
{
  "concept": { "schema_version": "concept.v1", "sections": [ /* ConceptDoc 전체 */ ] },
  "expected_updated_at": "2026-07-07T04:12:33.120Z"   // 선택 — 낙관적 잠금(advisory)
}
```
  전체 문서 교체(PUT). 섹션 단위 PATCH는 2차.
- **200 = `ConceptEditResponse`**:
```jsonc
{
  "lesson_id": "math.linear-algebra-numerics",
  "status": "in_review",           // 편집으로 상태 불변(발행은 별도 흐름)
  "content_version": 1,            // 편집은 미증분 — 발행 시에만 ++
  "updated_at": "2026-07-07T04:15:02.880Z",  // 다음 저장의 expected_updated_at
  "concept": { "schema_version": "concept.v1", "sections": [ /* 저장된 문서 에코 */ ] }
}
```
- **부수효과**: (a) `lessons.concept` 갱신 + `lessons.updated_by`=편집자·`updated_at`=now, (b) `_workspace/content/{track}/{slug}/concept.json` 원자적 재작성(dual-write, D7), (c) `audit_logs`(action=`content_edited`, resource=`lesson:{lesson_id}`, detail=`{content_version}`). content_version·status·content_versions 이력은 **불변**(발행 경계 소유).
- **오류**:
  - 404 `LESSON_NOT_FOUND` — 레슨 부재 또는 편집자에게 비가시(가시성 가드 = `get_visible_lesson`, 미발행 열람 권한 필요).
  - 403 `FORBIDDEN` — `content.edit` 미보유(learner).
  - 409 `EDIT_FORBIDDEN_STATUS` — 상태가 `published`·`approved`(편집 가능 = `draft`·`in_review`만). detail에 현재 status 포함.
  - 409 `EDIT_CONFLICT` — `expected_updated_at` 제공됐고 `lessons.updated_at`과 불일치(다른 세션이 먼저 저장). 응답 detail에 현재 `updated_at` 포함(클라이언트 재조회 후 재시도).
  - 422 `CONCEPT_INVALID` — 아래 서버 최소 단언(§7.2) 위반. detail에 위반 항목·섹션 id.
  - 500/507 `CONTENT_EXPORT_FAILED` — git 파일 내보내기 실패(DB 트랜잭션 롤백, 저장 원자성 보장).

### 7.2 서버 최소 검증 (422 `CONCEPT_INVALID` — 부패 방지만, 품질 게이트는 발행에 위임)

1. `schema_version == "concept.v1"`.
2. `sections` 비어있지 않은 배열, 각 원소 `id`(문서 내 유일)·`title` 존재.
3. 본문 존재(content-schema §8-2): 섹션마다 `body.flow` 비어있지 않음 **또는** `body.body_md` 비어있지 않음 **또는** `depth.easy`+`depth.master` 존재.
4. flow-레거시 배타(§8-13-1): `body.flow` 있는 섹션에 `body.body_md`(직속)·`body.media`·`summary`·`code_illustration` 공존 금지.
5. flow 블록 형식(§8-13 구조만): 각 블록 `type ∈ {text,visual,formula,code}`; `text.body_md`·`visual.body_md` 비어있지 않음; `formula.katex`·`code.code` 문자열 존재.

**발행에 위임(저장 시 미검사)**: KaTeX 파서 통과·Python AST 파싱·`visual.viz` index 실재·어체(~습니다체)·문장 수. content-pipeline 발행 게이트(+사람 검수)가 소유.

### 7.3 왕복 무손실 (WYSIWYG ↔ markdown+KaTeX) — 프론트 계약

- **1차(줄바꿈·텍스트·볼드)**: 볼드=`**..**`, 문단=`\n\n`, 강제 줄바꿈=`  \n`(렌더러가 `<br>` 렌더 — remark-breaks/gfm 하드브레이크 필수). 수식`$..$`·코드스팬·링크·이미지·원시HTML은 **원자 보호 토큰**으로 동결(문자 편집 불가, 원본 문자열 복원). 안전 노드만 포함한 필드=WYSIWYG, 그 외=원시 마크다운 소스 모드 폴백. 불변식: 미편집 필드는 `serialize(parse(x))==x`, 위배 시 소스 모드(조용한 재작성 금지).
- **편집 대상 필드**: flow `text.body_md`·`visual.body_md`·`code.explanation_md`·`formula.note`·`formula.plain`, 레거시 `body.body_md`, `summary.one_liner`·`summary.narrative.*_md`. **비대상(1차 잠금)**: `formula.katex`·`code.code`·`visual.viz`(구조/원본 수식).
- **2차(폰트 크기·색·정렬) 저장 표현**(계약만, 구현 유예): `data-*` 기반 제한 인라인 HTML — 색 `<span data-color="…">`, 크기 `<span data-size="…">`, 정렬 `<p data-align="…">`(값=design.md 토큰 enum). rehype-raw + 엄격 허용목록 sanitizer(태그 span/p·속성 data-color/size/align만). 원시 hex/`style=`/`<font>` 반려(디자인 시스템 hex 금지 정합). 1차 원자 토큰이 이 스팬을 자동 보호 → 무마이그레이션 전방호환.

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
| `GET /news` | `news.v2` 문서. 수동 큐레이션 발행분을 `week_start DESC, rank ASC`로 반환(아래 §2.1). |
| `GET /papers` | Paper 경향 주간 5편·월간/연간 편집 순위 envelope. 상세 §9. |

lesson_id 형식: `"{track}.{slug}"` (예: `cv.image-classifier-cnn`).

### Tech 뉴스 공개 계약 (`news.v2`, F-NEWS-001)

`GET /news`는 `{schema_version:"news.v2", items: NewsItemV2[]}`를 반환한다. 각 항목은
`id`, `week_start`, `rank`, `tags`, `title`, `tldr`, `source_name`, `original_url`,
`source_published_at`만 포함한다. `tldr`는 독립적으로 작성한 **3~5개의 핵심 포인트**이며,
각 값은 비어 있지 않은 문자열이다. 응답은 `week_start DESC, rank ASC` 순서이고 주차당
rank 1~10을 정확히 한 번씩 포함한다. `original_url`은 HTTPS 공식 원문 landing만 허용한다.

**관련 개념 같이보기(2026-07-21)**: lesson.v1 `metadata.related_lessons`(선택, `[{lesson_id, note?}]`, content-schema §2)는 이 챕터의 배경 개념을 설명하는 다른 챕터(주로 타 교과목)를 가리킨다. 부재 시 키 생략. 프론트는 이 목록을 학습 페이지 드롭다운으로 노출하고, 선택 시 대상 챕터의 `GET /lessons/{id}/concept`를 노트북 영역 탭으로 렌더한다(발행 가드는 기존과 동일 — 미발행 대상은 검수 권한 토큰 필요).

**커리큘럼 자유 접근 정책(2026-07-06)**: `LessonRef.prerequisites`는 **권장 선행(표시용)** 메타데이터다. 서버·클라이언트 어느 쪽도 이를 근거로 레슨 접근을 잠그지 않는다(접근 가드는 발행 상태 `published`뿐). AI 백그라운드가 있는 학습자는 원하는 레슨만 골라 학습할 수 있다. 문제 난이도 easy→medium→hard **시스템 순차 졸업은 별개 축으로 유지**된다(§3·§4).

### 2.1 Tech News MVP v2 (F-NEWS-001)

`GET /news`는 인증 없이 호출할 수 있다. 서버는 수동 주간 항목 전체를 `week_start DESC, rank ASC`로 반환하며, 빈 저장소도 `200 {"schema_version":"news.v2","items":[]}`로 응답한다. 공개 item은 `id`, `week_start`, `rank`, `tags`, `title`, `tldr`, `source_name`, `original_url`, `source_published_at` 9키로 닫혀 있다. `tldr`는 3~5개, `rank`는 1..10, `tags`는 1..4개, `original_url`은 HTTPS다. 내부 편집 근거 `evidence_urls`는 canonical JSON에만 두고 DB·API·UI에는 노출하지 않는다. MVP에는 카테고리·난이도·연관 레슨 필터나 자동 수집이 없다.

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
- **[additive 2026-07-29] typed output** — `outputs[]` 원소는 판별 유니온 `CellOutputItem`
  (`stream|table|image|error`). 변형에 `outputs`가 저작돼 있으면 그대로 패스스루한다:
```jsonc
  "outputs": [
    {"type": "image", "src": "cell-sample-plot/pytorch-1.webp",
     "alt": "CIFAR-10 샘플 2×5 격자…", "width": 2000, "height": 800,
     "source": "src/cell-sample-plot.py"}
  ]
```
  `stream`/`error` 원소는 `{type,text}` 그대로라 기존 소비자가 깨지지 않는다.
  전체 규격·검증 단언·재현성 규율 = **`contracts/notebook-cell-outputs.md` 정본**.
- 404 `CELL_NOT_FOUND` / `VARIANT_NOT_FOUND`, 502 `ENGINE_UNAVAILABLE`(engine 다운/타임아웃 2s).
- 슬롯 판정 시맨틱(정본 = frontend/src/lib/verify.ts·cell.ts):
  - `normalize(s) = s.replace(/\s+/g," ").trim()` 후 완전 일치.
  - whole-cell 모드: slots가 1개이고 그 answer가 full_solution 전체와 같으면, drop 위치는
    block_split.blocks 순서(키 `cell#i`). 아니면 slots 순서(키 slot.id).
  - `outputs`는 correct일 때만 `resolveOutputs(variant, intentional_error)`:
    `variant.outputs`가 비어있지 않으면 그대로, 아니면 `static_output`이 비었으면 `[]`,
    아니면 `[{type: classifyOutput(...), text: static_output}]`.
    ⚠ **단방향 규칙이다** — `correct == false` → 항상 `[]`이지만, `correct == true`가 비어있지 않음을
    보장하지는 **않는다**. `static_output`이 공백뿐인 39변형(13셀)은 correct여도 `[]`다
    (구 엔진은 `[{"type":"stream","text":""}]`를 실어 보내고 FE가 뒤늦게 걸렀다 — 판정을 응답
    경계로 끌어올린 것. `contracts/notebook-cell-outputs.md` §3).
  - `classifyOutput` **(교정 2026-07-29 — 반환 `stream|error`)**: intentional_error→error;
    `"Traceback (most recent call last)"` 포함→error; 어떤 줄이
    `^\s*[A-Za-z_][A-Za-z0-9_]*(Error|Exception|Warning): ` 매칭→error; else stream.
    구 `"error"` 부분문자열 매칭(정상 출력 38변형 오탐)·`chart` 분기(6변형 placeholder 오라벨)·
    파이프 `table` 판정(5변형, 렌더는 어차피 `<pre>`)은 전부 폐기 — 진짜 표·그림은 저작된
    `outputs[]`로만 표현한다.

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

## 8. 진단(diagnostics)·퍼널 이벤트 (F-DIAG-001 — MVP Beta 핵심)

근거: 명세 §2.5(진단 명세)·§8(DB)·§10(API), content-schema §10(assessment.v1). 신규 도메인 `backend/app/domains/diagnostics/`. 채점 = **결정론(<100ms, LLM 0)** — 선택지 매칭, 별도 실행 엔진 불요. 비회원 진단 허용(익명 토큰), 가입 시 세션 귀속(claim). **정답(`correct`)·해설(`explanation_md`)은 세션 시작 응답에 절대 미포함** — 채점 완료 후 result에서만 노출.

> **프론트 mock 모드**: `DATA_SOURCE=mock`이면 프론트는 정적 문항 뱅크(`_workspace/content/assessments/diag-core-v1.json` 동형 픽스처)를 로드해 로컬 결정론 채점으로 동일 shape의 result를 생성한다(백엔드 없이 진단 퍼널 e2e 개발 가능). API 전환 시 shape 무변경.

### 8.1 익명 토큰 규약

- 비로그인 세션 시작 시에만 `anon_token`을 **1회 발급**(고엔트로피 불투명 토큰, 서버는 SHA-256 해시만 저장 — refresh 토큰 선례 `core/security.py`). 재조회 불가 — 프론트는 localStorage 보관.
- 익명 요청(제출·결과 조회·claim)은 `X-Diagnostic-Token: <anon_token>` 헤더로 전달. 해시 불일치 = 404(존재 은닉).

### 8.2 엔드포인트

| 메서드/경로 | 설명 |
|---|---|
| `POST /diagnostics/sessions` | 진단 세션 시작. **익명 허용**(OptionalUser). body `{bank?: string}`(기본 `"diag-core-v1"`). 201 = 세션+문항(리댁션). 가입자가 이미 completed/claimed 세션 보유 시 403 `DIAG_LIMIT_REACHED`(무료 진단 1회 — 명세 §2.5.2-4, 재진단은 Pro 후속). 익명은 IP 레이트리밋. 존재하지 않는 bank → 404 `BANK_NOT_FOUND`. |
| `POST /diagnostics/sessions/{sid}/responses` | 전 문항 **일괄 제출**·결정론 채점. 익명은 `X-Diagnostic-Token`. body `{answers:[{item_id, option_id}]}`. 채점 후 `diagnostic_sessions.result` JSONB 영속, 200 = result와 동일 shape(§8.3). 완료 세션 재제출 → 409 `SESSION_ALREADY_COMPLETED`. 문항 누락/미존재 item_id → 422 `ANSWERS_INVALID`. |
| `GET /diagnostics/sessions/{sid}/result` | 결과 조회(결과 페이지 <1s — result JSONB 단일 read). 접근 = 소유 user **또는** 토큰 해시 일치, 아니면 404 `SESSION_NOT_FOUND`(은닉). 미완료 세션 → 409 `SESSION_NOT_COMPLETED`. |
| `POST /diagnostics/sessions/{sid}/claim` 🔒 | 가입/로그인 직후 익명 세션을 계정에 귀속. body `{anon_token}`. 해시 검증 → `user_id` 귀속·`claimed_at` 기록·`anon_token_hash` 무효화(NULL). 해시 불일치 → 404 `SESSION_NOT_FOUND`. 유저가 이미 세션 보유 → 409 `DIAG_ALREADY_CLAIMED`. |
| `POST /events` | 퍼널 이벤트 적재. **익명 허용**. body `{event_type, anon_id?, session_id?, properties?:{}}`. 204. 잘못된 event_type → 422. 인증 시 user_id 자동 귀속. |

`event_type` enum(8종, 명세 §8·§9 퍼널 지표 정합): `diag_start | diag_complete | signup | recommended_chapter_start | roadmap_visit | chapter_complete | pro_cta_click | payment`

### 8.3 요청/응답 예시

**`POST /diagnostics/sessions`** → 201:
```jsonc
// req (비로그인)
{ "bank": "diag-core-v1" }
// res 201
{
  "session_id": "7f3c…-uuid",
  "anon_token": "dg_9f2a…",          // 비로그인만 1회 발급 — 로그인 세션은 null
  "items": [
    {
      "id": "a1b2…-uuid",            // diagnostic_items.id — answers.item_id로 회신
      "item_key": "diag-overfit-prompt-001",
      "item_type": "next_prompt_choice",
      "difficulty": "medium",
      "stem_md": "train 정확도 98%, validation 정확도 61%입니다. …",
      "stimulus": { "code": "…", "language": "python" },   // 없으면 null
      "options": [                    // correct·explanation_md 리댁션(절대 미포함)
        { "id": "a", "body_md": "정확도 더 높이는 코드 짜줘." },
        { "id": "b", "body_md": "train/validation 격차 기준으로 … 점검 체크리스트를 제시해줘." }
      ]
    }
    // … item_ids 순서 고정(diagnostic_sessions.item_ids)
  ]
}
```

**`POST /diagnostics/sessions/{sid}/responses`** (익명: `X-Diagnostic-Token: dg_9f2a…`) → 200 = result shape:
```jsonc
// req — 전 문항 일괄
{ "answers": [ { "item_id": "a1b2…-uuid", "option_id": "b" } /* … */ ] }
```

**`GET /diagnostics/sessions/{sid}/result`** → 200:
```jsonc
{
  "readiness_pct": 62,                       // round(100*정답/전체) — 균등 가중
  "areas": [                                 // 6영역 고정(item_type 그룹별 정답률)
    { "item_type": "math_model_link",      "label": "수학-모델 연결",    "correct": 3, "total": 5, "pct": 60 },
    { "item_type": "code_reading",         "label": "코드 읽기",         "correct": 4, "total": 5, "pct": 80 },
    { "item_type": "data_eval_judgment",   "label": "데이터·평가 판단",  "correct": 2, "total": 4, "pct": 50 },
    { "item_type": "ai_code_verification", "label": "AI 코드 검증",      "correct": 3, "total": 4, "pct": 75 },
    { "item_type": "next_prompt_choice",   "label": "다음 프롬프트 선택","correct": 2, "total": 4, "pct": 50 },
    { "item_type": "pipeline_judgment",    "label": "실무 파이프라인 판단", "correct": 2, "total": 4, "pct": 50 }
  ],
  "review": [                                // 문항별 리뷰(해설은 여기서 최초 노출)
    {
      "item_id": "a1b2…-uuid",
      "item_type": "next_prompt_choice",
      "stem_md": "…",
      "correct": false,
      "chosen_option":  { "id": "a", "body_md": "…", "explanation_md": "원인 진단 없이 …" },  // 왜 아닌지
      "correct_option": { "id": "b", "body_md": "…" },
      "explanation_md": "…",                 // 종합 해설
      "gap_tag": "data leakage",             // 오답 문항의 뱅크 gap_tag 문안(부재 시 concept_tags[0] 폴백, 정답이면 null)
      "recommended_lesson": { "lesson_id": "ml.evaluation-validation", "title": "평가와 검증" }  // binds_lesson 폴백 매핑, 없으면 null
    }
  ],
  "recommended_start": { "lesson_id": "math.linear-algebra-numerics", "title": "선형대수와 수치", "track": "math", "level": "L1" },  // 전부 정답이면 null
  "claimed": false,                          // user 귀속 여부(가입 유도 UI 분기)
  "completed_at": "2026-07-13T02:11:05.000Z"
}
```

**`POST /diagnostics/sessions/{sid}/claim`** 🔒 → 200:
```jsonc
// req
{ "anon_token": "dg_9f2a…" }
// res — result와 동일 shape(claimed: true 반영). 이후 이 세션은 user 소유로만 접근.
```

**`POST /events`** → 204:
```jsonc
{ "event_type": "diag_complete", "anon_id": "fp_3c1d…", "session_id": "7f3c…-uuid",
  "properties": { "readiness_pct": 62 } }
```

### 8.4 채점·추천 규칙 (결정론 — backend 정본)

- `readiness_pct = round(100 * 정답 수 / 전체 문항 수)` — **균등 가중**. 영역별 가중치·점수 구간은 명세 §17 열린 결정(오답 데이터로 보정 예정)이라 MVP는 균등 가중 채택.
- `areas[].pct` = 해당 `item_type` 그룹의 `round(100 * correct / total)`. 뱅크에 없는 유형은 `total: 0, pct: 0`으로 6영역 고정 반환.
- `recommended_start` = **오답 문항들의 `binds_lesson`**(부재 시 폴백: `concept_tags` → `lessons.key_concepts` 매칭으로 레슨 유도) 후보 중 **커리큘럼 순서 최선두**(Track.position → Course.position → Lesson.position). 전부 정답이면 `null` 허용 — 프론트는 커리큘럼 첫 레슨 폴백.
- `review[].gap_tag` = 오답 문항의 **뱅크 `gap_tag` 문안**("행렬곱 shape", "data leakage" 등 — 부재 시 `concept_tags[0]` 폴백). 정답 문항은 null. `review[].recommended_lesson` = 해당 문항의 binds_lesson(폴백 동일).
- **추천 후보 = 학습 가능한 레슨만**: `recommended_lesson`·`recommended_start` 후보(binds_lesson·concept_tags 폴백 모두)는 문항 서빙 게이트와 동일한 lessons.status 필터(`published`, 개발 플래그 시 `in_review` 포함)를 통과한 레슨으로 제한한다 — draft 스텁 레슨은 콘텐츠가 없어 항상 제외. 매칭되는 학습 가능 레슨이 없으면 `recommended_lesson: null`(프론트는 /curriculum 폴백).

### 8.5 에러 코드 (진단)

| 코드 | HTTP | 조건 |
|---|---|---|
| `DIAG_LIMIT_REACHED` | 403 | 가입자가 completed/claimed 세션 이미 보유(Free 1회) |
| `BANK_NOT_FOUND` | 404 | 존재하지 않는 bank slug |
| `SESSION_NOT_FOUND` | 404 | 세션 부재 **또는** 접근 불일치(소유 user 아님·토큰 해시 불일치 — 존재 은닉) |
| `SESSION_ALREADY_COMPLETED` | 409 | 완료 세션에 재제출 |
| `SESSION_NOT_COMPLETED` | 409 | 미완료 세션 result 조회 |
| `DIAG_ALREADY_CLAIMED` | 409 | claim 시 유저가 이미 진단 세션 보유 |
| `ANSWERS_INVALID` | 422 | answers 누락/미존재 item_id/중복 |
| `RATE_LIMITED` | 429 | 익명 세션 시작 IP 레이트리밋 초과 |

### 8.6 관리 콘솔 진단 문항 (F-CONTENT-001 검수 큐 슬라이스, 2026-07-13)

관리 콘솔 검수·발행 API. **RBAC = `content.edit`(instructor/org_admin/super_admin)** — 인라인 콘텐츠 편집(§7)과 동일 가드. 발행 전용 상위 권한은 permissions.py에 부재하여 published 전이도 동일 권한(도입 시 이 항만 교체). 무토큰 401 `UNAUTHORIZED`, learner 403 `FORBIDDEN`.

| 엔드포인트 | 설명 |
|---|---|
| `GET /admin/diagnostics/items` 🔒 | 검수 큐 목록 — **상태 무관 전체**, `item_key` 오름차순. 쿼리: `status?`(enum)·`item_type?`(enum)·`q?`(stem_md 부분 검색, 대소문자 무시). **관리자 뷰**: options에 `correct`·`explanation_md` 포함(학습자 세션 리댁션 스키마와 별도 out 모델 — 재사용 금지). |
| `PUT /admin/diagnostics/items/{item_key}/status` 🔒 | 상태 전이. body `{"status": "..."}`. 응답 200 `{"item_key", "status"}`. |

**목록 응답 shape** (200):

```json
{ "items": [ { "id": "uuid", "item_key": "diag-…-001", "item_type": "…", "difficulty": "…",
  "status": "in_review", "usage": ["diagnostic"], "concept_tags": ["…"], "gap_tag": "…"|null,
  "binds_lesson": "…"|null, "stem_md": "…", "stimulus": {…}|null, "answer_format": "single_choice",
  "options": [ {"id":"a","body_md":"…","correct":true|false,"explanation_md":"…"} ],
  "explanation_md": "…", "content_version": 1, "updated_at": "…Z" } ] }
```

**상태 전이 맵** (content-pipeline 상태머신 — 전이 맵 외 전부 409 `INVALID_STATUS_TRANSITION`, detail `{from, to}`):

```
전진: draft→in_review→approved→published · 반려: in_review|approved→draft · 회수: published→draft
```

**git dual-write**: 전이 성공 시 `_workspace/content/assessments/diag-core-v1.json`의 해당 `id` 항목 `status`를 동기 갱신(원자적 재작성, 키 순서·직렬화 규약 보존 → status 한 줄만 diff). 파일 또는 항목 부재(draft-parts 병렬 저작분)는 **스킵 + 경고 로그**(DB 전이는 수행). 파일 쓰기 실패는 DB 롤백 + 507 `CONTENT_EXPORT_FAILED`(§7 concept 편집과 동일 규약). `draft-parts/` 등 다른 파일은 절대 수정하지 않는다. 전이는 `audit_logs`(`diagnostic_item.status_changed`, detail `{from,to}`) 적재.

**에러 코드 (§8.6)**: `ITEM_NOT_FOUND`(404 — 미존재 item_key) · `INVALID_STATUS_TRANSITION`(409) · `CONTENT_EXPORT_FAILED`(507)

### 8.7 진단 재설계 — 모드·랜덤 출제·로드맵·로그인 게이트 (F-DIAG-002, 2026-08-04 사용자 확정)

§8.1~§8.6의 익명 토큰·엔드포인트 골격은 그대로 두고, **출제 방식·결과 shape·열람 게이트**를 확장한다. 아래가 충돌 시 정본이다.

#### 8.7.1 과목 레지스트리 (backend 정본 — `diagnostics/subjects.py`)

| key | label | 상세 진단 | 문항 출처 |
|---|---|---|---|
| `math` | 수학 for 인공지능 | ✅ | `_workspace/content/math/*/assessment.json` |
| `ml` | 기계학습 | ✅ | `_workspace/content/ml/*/assessment.json` |
| `dl` | 딥러닝 | ✗ | `assessments/mvp-subjects/deep-learning.json` |
| `llm` | LLM 에이전트 | ✗ | `assessments/mvp-subjects/llm-agent.json` |
| `mlops` | 배포·운영 | ✗ | `assessments/mvp-subjects/mlops.json` |

- **MVP 학습 가능 교과목 = `math`·`ml`**(레슨 본문이 저작된 트랙). `detail_enabled=true`인 과목만 과목별 상세 진단을 제공한다. 나머지 3과목은 전체 진단에서만 출제된다.
- 문항의 `subject`는 시드 시각에 산출해 `diagnostic_items.subject`에 적재한다 — `binds_lesson`의 트랙 접두사, 부재 시 `concept_tags[0]`의 접두사.

#### 8.7.2 진단 모드 (`scope` × `length`)

- `scope`: `"full"`(5과목 종합) | 과목 key(`detail_enabled` 과목만 — `math`·`ml`). 그 외 → 422 `DIAG_SCOPE_INVALID`.
- `length`: `15` | `30`. 그 외 → 422 `DIAG_LENGTH_INVALID`.
- **출제 풀** = `status IN (서빙 게이트)` **AND** `answer_format IN ('single_choice','true_false','block_placement')` **AND** `subject = …`. `usage`는 거르지 않는다 — 레슨 점검 문항과 진단 뱅크가 하나의 풀이다(사용자 확정: "전체 문제를 골고루 랜덤으로").
- **표집 = 2단 층화 라운드로빈**(2026-08-05 사용자 지적 반영): 과목 몫을 **`item_type`별 통**으로 먼저 나눠 라운드로빈하고, 각 유형 통 안에서 다시 `binds_lesson`(부재 시 `concept_tags[0]`) 그룹을 라운드로빈한다. 장만 층화하면 풀 구성이 그대로 유형 분포가 되어(ml은 개념 확인 257 vs 수학-모델 연결 4) 개념 문항만 잔뜩 나온다. 최종 출제 순서는 섞는다.
- **전체 진단 배분**: `length`를 문항이 있는 과목 수로 균등 분할하고 나머지는 풀이 큰 과목부터 1문항씩 얹는다. 어떤 과목의 실제 풀이 몫보다 작으면 그 부족분을 남은 과목에 재배분한다(총 문항 수 보장). 풀 총합이 `length`에 못 미치면 있는 만큼 출제하고 세션 `item_count`에 실제 수를 기록한다.
- 세션은 `scope`·`item_count`를 함께 저장한다(이력 목록·결과 헤더 표기용).
- **무료 1회 제한 폐지**(사용자 확정 2026-08-04): `DIAG_LIMIT_REACHED`·`DIAG_ALREADY_CLAIMED`는 더 이상 발생하지 않는다. 전환 지렛대는 응시 횟수가 아니라 §8.7.4 **열람 게이트**다. 로그인 사용자는 진단을 반복 응시하고 이력이 누적된다.

#### 8.7.3 결과 확장 필드 (§8.3 shape에 추가 — 기존 필드 전부 유지)

```jsonc
{
  "…": "readiness_pct·areas·review·recommended_start·claimed·completed_at (§8.3 그대로)",
  "scope": "full",                  // 진단 모드
  "scope_label": "전체 진단",
  "item_count": 15,
  "subjects": [                     // 과목별 점수(출제된 과목만, 레지스트리 순서)
    { "subject": "math", "label": "수학 for 인공지능", "correct": 2, "total": 3, "pct": 67 }
  ],
  "strengths": [                    // 잘한 부분 — 그룹 pct ≥ 70 & total ≥ 2, pct 내림차순 최대 4
    { "key": "math.optimization", "label": "최적화", "subject": "math",
      "correct": 3, "total": 3, "pct": 100 }
  ],
  "weaknesses": [                   // 부족한 부분 — 그룹 pct < 70, pct 오름차순 최대 5(동률은 오답 수 우선)
    { "key": "ml.splits-baselines-leakage", "label": "분할·기준선·누수", "subject": "ml",
      "correct": 0, "total": 2, "pct": 0 }
  ],
  "roadmap": [                      // 추천 학습 로드맵(규칙 기반, LLM 0) — 최대 5단계
    { "step": 1, "lesson_id": "math.data-representation", "title": "데이터의 수학적 표현",
      "track": "math", "subject": "math", "level": "L1", "wrong_count": 2,
      "gap_tags": ["행렬곱 shape", "cosine similarity"],
      "reason": "오답 2개가 이 장의 개념에서 나왔습니다 — 행렬곱 shape, cosine similarity" }
  ],
  "locked": true,                   // 비귀속(익명) 세션이면 true — 아래 필드가 가려져 있음
  "locked_fields": ["review.wrong.explanation", "review.wrong.correct_option", "roadmap"],
  "locked_counts": { "explanations": 6, "roadmap_steps": 3 }  // 모자이크 자리 수(잠금일 때만)
}
```

**그룹 라벨(`strengths`/`weaknesses`/`roadmap`)** — 그룹 키가 실존 레슨이면 그 레슨 제목, 아니면 `gap_tag`·`concept_tags[0]`의 뒷마디를 사람이 읽는 문안으로 쓴다.

**로드맵 산출 규칙(결정론)**
1. 오답 문항을 `recommended_lesson`(§8.4 규칙 그대로 — 학습 가능한 레슨만)으로 묶는다.
2. 매칭 레슨이 없는 오답(예: `dl`·`llm`·`mlops`)은 `subject` 단위로 한 덩어리로 묶고 `lesson_id: null`로 둔다 — 프론트는 `/curriculum` 폴백 + "학습 콘텐츠 준비 중" 표기.
3. 오답 수 내림차순 → 동률이면 커리큘럼 순서(Track.position→Course.position→Lesson.position) 오름차순으로 정렬해 최대 5단계.
4. `recommended_start` = 로드맵 1단계의 레슨(레슨 없는 덩어리만 남으면 `null`).
5. 전부 정답이면 `roadmap: []`, `recommended_start: null`.

#### 8.7.7 블록 배치 문항 (2026-08-05)

진단도 실습과 같은 캔버스(CodeSkeleton + BlockPalette)로 코드 블록 배치를 출제한다.
ml의 "코드 읽기" 189문항 중 188개가 블록 배치라, 이걸 빼면 유형 하나가 통째로 사라진다.

**세션 문항 리댁션** — 실습은 `full_solution`에서 정답 문자열을 찾아 빈칸을 그리지만,
진단에서 그 입력을 그대로 주면 devtools에 정답이 노출된다. 그래서 서버가 가려서 보낸다:

```jsonc
"answer_format": "block_placement",
"block_placement": {
  "masked_solution": "…정답 자리가 token으로 치환된 코드…",
  "slots": [ { "id": "s1", "token": "<자리 표식>", "note": "…" } ],   // answer 없음
  "blocks": ["…정답 블록과 오답 블록을 **서버가 섞어** 합친 팔레트…"],
  "has_distractors": true
}
```

프론트는 `token`을 `expected`로 넘겨 빈칸 위치를 찾는다(실습과 같은 순차 스캔).

**응답·채점** — `answers[]` 원소가 `{item_id, slot_values: {slot_id: 배치한 블록}}`이 된다
(선택형은 기존 `option_id`). 슬롯을 **전부** 정확히 맞혀야 정답이고, 하나라도 비면 422
`ANSWERS_INVALID`. 즉시 채점하지 않는다 — 진단은 마지막에 일괄 채점한다.

**리뷰** — `review[].block_review = {slots:[{slot_id, placed, correct, answer?, note?}],
solution, static_output}`. 잠금(§8.7.4) 시 오답 문항에서는 `answer`·`note`·`solution`·
`static_output`이 빠지고 슬롯별 정오만 남는다 — 맞힌 문항은 정답 코드를 공개한다.

#### 8.7.4 열람 게이트 (모자이크 — 서버 리댁션)

- 게이트 기준은 **세션 귀속 여부**(`claimed` = `user_id IS NOT NULL`). 비로그인 세션은 잠금, 로그인 상태로 시작했거나 claim한 세션은 해제.
- **잠금 시 서버가 지운다**(프론트 블러만으로는 devtools에서 보인다):
  - `review[].correct == false` 항목의 `chosen_option.explanation_md`·`explanation_md`·`correct_option` → 제거
  - `roadmap` → `[]`, `recommended_start` → `null`
- **잠금 시에도 공개**: `readiness_pct`·`areas`·`subjects`·`strengths`·`weaknesses`·문항별 정오답(`correct`)·`stem_md`·`chosen_option.body_md`·`gap_tag`. 정답 문항의 해설은 공개한다(맞힌 것의 근거는 무료 가치).
- `locked_counts`로 프론트가 **가려진 개수만큼** 모자이크 자리를 렌더한다.
- claim 성공 응답과 이후 결과 조회는 잠금 해제된 전체 shape이다.

#### 8.7.5 추가 엔드포인트

| 메서드/경로 | 설명 |
|---|---|
| `GET /diagnostics/subjects` | 인트로 화면용 풀 가용성. 비인증. 200 `{"subjects":[{"subject","label","detail_enabled","available":int,"lengths":[15,30]}],"full":{"available":int,"lengths":[15,30]}}`. `lengths`는 풀이 감당 가능한 길이만(부족하면 제외 — 프론트는 해당 버튼 비활성). |
| `POST /diagnostics/sessions` | body `{scope?: "full", length?: 15}`(기본 `full`/`15`). `bank`은 하위호환으로 받되 무시. 201 shape에 `scope`·`item_count` 추가. |
| `GET /me/diagnoses` 🔒 | 로그인 계정의 진단 이력. 완료 세션만, `completed_at` 내림차순. 200 `{"items":[{"session_id","scope","scope_label","item_count","readiness_pct","weakest_subject":{"subject","label","pct"}|null,"completed_at"}],"total":int}`. |

#### 8.7.6 에러 코드 (§8.5 갱신)

| 코드 | HTTP | 조건 |
|---|---|---|
| `DIAG_SCOPE_INVALID` | 422 | 미등록 scope 또는 `detail_enabled=false` 과목의 상세 진단 요청 |
| `DIAG_LENGTH_INVALID` | 422 | `length ∉ {15, 30}` |
| `DIAG_POOL_EMPTY` | 404 | 해당 scope의 출제 가능 문항이 0개 |
| ~~`DIAG_LIMIT_REACHED`~~ | — | **폐지**(무료 1회 제한 해제) |
| ~~`DIAG_ALREADY_CLAIMED`~~ | — | **폐지**(계정당 다중 세션 허용) |

## 9. Paper 경향 (F-PAPER-001)

`GET /papers` — 비인증 공개 읽기. 과제 분석용 `POST /analysis/competition`(F-RAG-001)과 별도다.

프로덕션 기본값은 `published`만 반환한다. 로컬 검수 서버는
`SSENBAI_PAPER_INCLUDE_IN_REVIEW=true`를 명시한 경우에만 DB의 완전한 `in_review`·`approved`
스냅샷도 반환하며, 이때 `content_status`에 실제 상태를 보존한다. 이 플래그는 발행 상태를
변경하지 않고 외부 메타데이터나 fixture로 우회하지도 않는다.

### 9.1 쿼리

| `period` | 필수 기간 파라미터 | 정렬·페이지 규칙 |
|---|---|---|
| `week` | `year`+`week`를 함께 주거나 둘 다 생략. 생략 시 최신 published 이슈 | 정확히 5편, `weekly_rank ASC`. `page=1`, `page_size=5` 고정 |
| `month` | `year`(>=2026), `month`(1..12) | 최신 published 월간 순위 버전의 `period_rank ASC`; `page` 기본 1, `page_size` 기본 20·최대 100 |
| `year` | `year`(>=2026) | 최신 published 연간 순위 버전의 `period_rank ASC`; `page` 기본 1, `page_size` 기본 20·최대 100 |

- `period` 기본값은 `week`다. `month` 조회에 `week`, `year` 조회에 `month|week`처럼 의미 없는
  조합은 422 `INVALID_PAPER_PERIOD`다.
- 기간 귀속 기준은 최초 공개일 `papers.first_public_at`이다. 공식 출판일이 나중에 보강되어도 이미 발행한
  주간 이슈 귀속과 순위 snapshot은 이동하지 않는다. 공개 데이터 하한은 `2026-01-01`이다.
- 첫 부분 주는 `period_key="2026-W01"`, `start="2026-01-01"`, `end="2026-01-04"`다.
  이후 ISO 주는 월요일~일요일이다.
- 월간·연간은 해당 기간의 **발행된 주간 선정 논문 전체**를 순위 스냅샷에 포함한다. 현재 진행 중인
  월·년은 `ranking_as_of`까지의 최신 published 스냅샷을 사용하며, 페이지네이션 중 버전이 섞이지
  않도록 첫 응답의 `ranking_version`을 후속 페이지 쿼리에 전달한다. `ranking_version`은 월·년에만
  허용하는 선택 파라미터이며 생략 시 최신 published 버전, 지정 시 해당 published 버전을 조회한다.

### 9.2 200 응답 (`PaperTrendResponse`, snake_case)

후속 확장 wire는 `paper-trends.v2`다. 수집 provenance를 뜻하던 v1 `source`와 화면 publication을
분리해 `identifiers`, `primary_publication`, `alternate_links`로 반환한다. v2 cutover는 API·mock·FE를
같은 배포에서 전환하며, v1/v2 필드를 섞은 응답은 금지한다.

```jsonc
{
  "schema_version": "paper-trends.v2",
  "content_status": "published",
  "period": "month",
  "period_key": "2026-07",
  "range": {"start": "2026-07-01", "end": "2026-07-31"},
  "ranking_version": 4,
  "ranking_as_of": "2026-07-26",
  "items": [
    {
      "id": "arxiv:2607.12345",
      "title": "Example Paper",
      "title_ko": "예시 논문",
      "authors": ["A. Author", "B. Author"],
      "paper_published_at": "2026-07-21",
      "identifiers": {
        "doi": "10.5555/example.2026.1",
        "openalex_id": "W1234567890",
        "arxiv_id": "2607.12345"
      },
      "primary_publication": {
        "publication_type": "conference",
        "review_status": "peer_reviewed",
        "venue": "ICML 2026",
        "publisher": "PMLR",
        "publication_date": "2026-07-25",
        "doi": "10.5555/example.2026.1",
        "landing_url": "https://proceedings.mlr.press/v000/example.html",
        "landing_url_kind": "official",
        "access_status": "open_access",
        "license_code": "CC-BY-4.0",
        "license_url": "https://creativecommons.org/licenses/by/4.0/",
        "license_checked_at": "2026-07-26T03:00:00Z",
        "metadata_source": "crossref",
        "metadata_checked_at": "2026-07-26T03:00:00Z",
        "review_evidence_url": "https://proceedings.mlr.press/v000/example.html"
      },
      "alternate_links": [
        {
          "kind": "arxiv",
          "label": "arXiv 무료 원문",
          "url": "https://arxiv.org/abs/2607.12345",
          "access_status": "free",
          "license_code": null,
          "license_url": null,
          "license_checked_at": null
        }
      ],
      "issue_key": "2026-W30",
      "weekly_rank": 2,
      "weekly_rationale": "학습 비용을 크게 줄이면서 재현 결과가 명확합니다.",
      "period_rank": 1,
      "ranking_basis": {
        "citation_count": 42,
        "metrics_source": "openalex",
        "citation_checked_at": "2026-07-26T00:00:00Z",
        "venue_tier": "A*",
        "venue_score": 90,
        "influence_score": 94,
        "editorial_score": 96,
        "total_score": 94.4,
        "policy_version": "paper-rank.v1",
        "rationale": "후속 연구와 실무 적용 가능성을 함께 평가했습니다."
      },
      "tldr": [
        "기존 방법은 대규모 모델 학습에 많은 계산 자원이 필요해 제한된 환경에서 적용하기 어렵습니다.",
        "연구진은 불필요한 연산을 줄이는 새로운 학습 절차를 설계했습니다.",
        "대표 벤치마크에서 기존 성능을 유지하면서 학습 비용을 낮췄습니다.",
        "따라서 제한된 자원에서도 대규모 모델을 다룰 가능성을 넓혔습니다."
      ],
      "related_lesson": null
    }
  ],
  "total": 23,
  "page": 1,
  "page_size": 20,
  "updated_at": "2026-07-27T01:00:00Z"
}
```

- `id`는 불변 `papers.paper_key`다. 기존 값이 `arxiv:*`여도 대표 출판물의 종류나 링크를 뜻하지 않는다.
  `identifiers`는 정규화 DOI/OpenAlex/arXiv hard ID다. CVF/PMLR/ACL Anthology처럼 DOI 없이
  공식 proceedings landing으로 확인되는 publisher 후보는 세 식별자가 모두 null일 수 있다.
- `paper_published_at`은 최초 공개일이라 이슈 귀속과 호환된다. `primary_publication.publication_date`는
  심사 완료 출판판 날짜로 더 늦거나 null일 수 있다.
- `primary_publication`은 정확히 하나다. 검증된 학회/저널 출판물이 있으면 그 공식 landing을 사용하고,
  없으면 arXiv preprint를 대표로 쓴다. OpenAlex/Crossref 레코드 URL은 대표 원문 landing이 될 수 없다.
- 대표 출판물 선택 순서는 `공식 journal/conference landing > 검증된 DOI resolver > arXiv preprint landing`이다.
  `landing_url_kind=doi_resolver`는 resolver가 실제 공식 출판물로 연결됨을 확인한 임시 fallback이다.
- `publication_type`은 `journal|conference|preprint|other`, `review_status`는
  `peer_reviewed|preprint|unknown`이다. `peer_reviewed`에는 `review_evidence_url`이 필수이며, DOI 존재나
  venue 이름만으로 승격하지 않는다. preprint는 `publication_type=preprint`와 `review_status=preprint`를
  함께 사용한다.
- `alternate_links`는 0개 이상이며 대표 `landing_url`과 중복할 수 없다. peer-reviewed 출판물에 arXiv가
  있으면 `kind=arxiv`, `access_status=free` 링크를 반드시 포함한다. OpenAlex/Crossref 링크는 원문이 아니라
  감사용 메타데이터 링크다.
- UI 라벨 매핑은 고정한다: `journal→Journal`, `conference→Conference`, `preprint→Preprint`,
  `other→Other`; `peer_reviewed→Peer-reviewed`, `unknown→Review status unverified`.
  `preprint/preprint`는 `Preprint` 하나만 표시하고 journal/conference는 `Peer-reviewed`와 함께 표시한다.
- `title_ko`와 `tldr`는 자체 작성 한국어다. `tldr`는 정확히 **4개**이며 위치 순서는
  **문제·배경 → 핵심 접근 → 실험·결과 → 의미·활용**으로 고정한다. 각 단락은 독립된 단어 나열이
  아니라 앞뒤 맥락이 이어지는 1~2문장으로 작성한다. 원문 abstract의 장문 번역·복제를 응답에 싣지 않는다.
- `period=week`일 때 `period_rank=null`, `ranking_basis=null`, `ranking_version=null`,
  `ranking_as_of=null`이다. 주간 순위 근거는 `weekly_rationale`로 분리한다.
- `period=month|year`는 `paper_period_rankings`에 저장한 해당 버전의 근거 스냅샷을 그대로 반환한다.
  현재 `papers`의 citation 값으로 과거 순위를 재계산하지 않는다.
- `weekly_rank`, `period_rank`, `ranking_basis`는 편집 결정과 버전 재현을 위한 호환 필드다. 공개 UI는
  숫자 순번·순위·점수 배지를 표시하지 않으며 기간별 선정 목록과 텍스트 선정 맥락만 보여준다.
- 종료된 과거 기간의 순위도 최신 인용 지표로 새 버전을 만들 수 있어 `ranking_as_of`는
  `range.end` 이후일 수 있다. 응답은 해당 버전이 실제로 산정된 날짜와 함께 고정된다.
- `updated_at`은 공개 응답에서는 해당 source 문서의 `review.published_at`과 같은 발행 시각이다.
  로컬 비발행 미리보기는 출처·지표 확인 시각을 임시 갱신 시각으로 사용한다.
- 모든 publication/link URL은 HTTPS landing이다. PDF 직접 URL은 금지한다. `access_status=free`는 무료
  접근 상태이지 재배포 허가가 아니다. 라이선스를 별도 검증하지 못했으면 `license_code`·`license_url`·
  `license_checked_at`을 모두 null로 반환하며 `unknown` 같은 가짜 라이선스를 만들지 않는다. PDF·HTML
  원문·표·그림 바이너리는 이 API가 프록시하거나 저장하지 않는다.
- 공개 조회는 주간 이슈와 기간순위가 모두 `published`인 현재 버전만 반환한다.
- `content_status`는 응답 스냅샷의 라이프사이클 상태다. 공개 Core API 응답은 항상
  `published`이며, 로컬 mock에서 비발행 콘텐츠를 명시적으로 미리 볼 때만 다른 상태를 사용한다.
- 캐시: 실제 edge purge provider가 연결되기 전까지 API와 프론트 데이터 요청 모두
  `Cache-Control: no-store`/`cache: "no-store"`로 응답 캐시를 우회한다. 발행 성공 시
  서버 캐시 무효화 훅도 실행하며, 향후 edge tag purge가 연결된 뒤에만 공개 캐시로 전환한다.

### 9.3 오류·발행 게이트

| 코드 | HTTP | 조건 |
|---|---:|---|
| `INVALID_PAPER_PERIOD` | 422 | period별 year/month/week 조합·범위 위반 또는 2026년 이전 요청 |
| `INVALID_PAGINATION` | 422 | page<1, 월·년 page_size 범위 위반, 주간 고정 페이지 규칙 위반 |
| `PAPER_PERIOD_NOT_FOUND` | 404 | 요청 기간에 published 이슈/순위 스냅샷이 없음 |
| `PAPER_ISSUE_INCOMPLETE` | 409 | 발행 전이 시 weekly_rank 1..5가 정확히 한 편씩 존재하지 않음 |
| `PAPER_IDENTITY_CONFLICT` | 409 | DOI/OpenAlex/arXiv hard ID가 서로 다른 canonical paper를 가리켜 자동 병합 중단 |
| `PAPER_CONTENT_INVALID` | 422 | 대표 출판물/심사 근거·한글 제목·4단 TLDR 위반, 기간/논문 중복 |

주간 이슈 발행은 단일 DB 트랜잭션에서 다음 순서로 수행한다: 행 잠금 → 항목 수·순위·기간·identity
active 여부·대표 출판물·심사 근거·보조 링크·TLDR 자동 게이트 → 사람 승인 확인 →
`content_version++` 및 `status=published` → 캐시 무효화.
월간·연간 순위도 `(period, period_start, content_version)` 한 묶음을 같은 트랜잭션으로 발행하며,
해당 시점까지 기간에 속한 published 주간 항목이 정확히 한 번씩 포함되어야 한다.

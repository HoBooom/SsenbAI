# SsenbAI 아키텍처 계약 (MVP P0 — 핵심 학습 루프)

> 정본. 변경 시 api-spec.md·db-schema.sql·shared-types.md와 함께 갱신하고 관련 구현자에게 통지한다.

## 1. 컴포넌트와 경계

```
┌─────────────┐  HTTP(JSON)   ┌──────────────────┐  HTTP(JSON)  ┌─────────────────┐
│  frontend    │ ────────────▶ │  backend          │ ───────────▶ │  engine          │
│  Next.js 15  │  :8000        │  Core API         │  :8100       │  블록 검증 엔진   │
│  (localhost  │               │  FastAPI          │              │  FastAPI(순수)   │
│   :3000)     │               │  PostgreSQL/Redis │              │  DB·Redis 무접근 │
└─────────────┘               └──────────────────┘              └─────────────────┘
                                    │        │
                              ┌─────▼──┐ ┌───▼────┐
                              │Postgres│ │ Redis  │
                              │ :5433  │ │ :6379  │
                              │pgvector│ │streams │
                              └────────┘ └────────┘
```

- **backend (Core API, 포트 8000)** — 인증/RBAC, 커리큘럼·레슨 직렬화, 진도, Paper 경향 조회,
  검증 프록시. 모듈러 모놀리식:
  `app/domains/{auth,users,curriculum,papers,progress,billing,classes,execution_proxy,ops}`.
- **engine (블록 검증 엔진, 포트 8100)** — 독립 서비스. **DB·Redis·LLM 무접근 순수 결정론 함수 서비스.**
  Core가 DB에서 cell variant를 로드해 `variant + placements`를 통째로 전달하고, engine은 슬롯 매칭
  판정만 반환한다. 상태 없음 → <100ms NFR·결정론 테스트 자명, 향후 AI 컴파일러(F-CORE-001)로
  교체 시 이 경계가 그대로 유지된다.
- **frontend (Next.js)** — `src/lib/api.ts`가 유일한 데이터 진입점.
  `NEXT_PUBLIC_DATA_SOURCE=mock|api` 스위치로 픽스처/실 API 전환(shape 동일).

## 2. 블록 검증 한 번의 여정 (명세 §1.3의 MVP 형태)

1. FE: 학습자가 블록 배치 → `POST {API}/notebooks/{lesson_id}/cells/{cell_id}/validate`
   (Bearer access 토큰, body: framework/difficulty/placements).
2. backend `execution_proxy`: 인증 → `cell_variants` 단일 행 조회((cell, framework, difficulty) UNIQUE)
   → engine `POST :8100/validate`에 `{cell_id, difficulty, framework, intentional_error, variant, placements}` 전달(타임아웃 2s).
3. engine: 결정론 슬롯 매칭(frontend `verify.ts`/`cell.ts` 시맨틱과 동일) → `BlockVerifyResponse` 반환.
4. backend: 응답 패스스루(+ 정답 시 `user_cell_state` upsert는 FE의 `PUT /me/progress` 별도 호출).
5. FE: slot_results 렌더, correct && reveal_on_complete 정책에 따라 static_output 표시.

## 3. 인증·세션

- access JWT 15분(claims: `sub`(user uuid), `role`, `jti`), HS256, `SECRET_KEY` env.
- refresh: 불투명 토큰(`{jti}.{secret}`, secret=`token_urlsafe(48)`), **SHA-256 해시만**
  `sessions.refresh_token_hash`에 저장(세션 단위 회전 — 다중 기기·OAuth 지원, 0002).
  고엔트로피 랜덤이라 bcrypt 불필요·72바이트 제한 회피. `auth_identities.refresh_token_hash`는 사용 중단.
- 소셜 로그인(F-AUTH-002): authorization code flow — Core가 confidential client(secret 서버 보관),
  state는 Redis TTL 600s 일회성, 토큰쌍은 FE `/oauth/callback`에 **URL fragment**로 전달(서버 로그 비노출).
  회전형 — `/auth/refresh` 성공 시 새 쌍 발급+해시 교체, **구 refresh 재사용 감지 시 해당 유저 세션 전체 무효화**.
- MVP 토큰 보관: FE localStorage(계약상 허용, 하드닝 후속). CORS: `http://localhost:3000` 허용.

## 4. 환경·포트 (로컬 개발)

| 서비스 | 기동 | 포트 |
|---|---|---|
| postgres | docker compose (`pgvector/pgvector:pg15`) | **5433**→5432 (5432는 타 프로젝트 점유) |
| redis | docker compose (`redis:7-alpine`) | 6379 (env `REDIS_PORT` 오버라이드) |
| backend | 로컬 uvicorn | 8000 |
| engine | 로컬 uvicorn | 8100 |
| frontend | npm run dev | 3000 |

DSN 등 설정은 `backend/.env`(pydantic-settings) 일원화. DB: `ssenbai`/`ssenbai`/`ssenbai`.

## 5. 비-목표 (MVP에서 하지 않는 것)

- LLM 시뮬레이션·골든 캐시·SIMULATE 라우팅([향후] F-CORE-001), WSS 스트리밍(F-CORE-003),
  REAL 셀 샌드박스(F-EXEC-001), CI/CD(F-INFRA-004).
- slots 정답의 응답 리댁션(안티치트): MVP는 FE 프로토타입과 동일 shape 유지(slots.answer 포함 직렬화).
  서버 셔플+리댁션은 후속 하드닝 항목.

## 6. Paper 경향 페이지 경계 (F-PAPER-001)

Paper 경향은 공개 읽기용 **편집 큐레이션**이며, 과제 입력을 받아 벡터 검색·LLM 분석을 수행하는
`F-RAG-001`과 분리한다. 두 기능은 canonical `papers`만 공유한다.

```
OpenAlex/Crossref/arXiv observations ─▶ paper_ingestion_records (수집 ID·후보 상태)
                                           │ hard-ID reconcile
                                           ▼
                                   papers (canonical work)
                                     │              │
                                     │              ├─ paper_identifiers (DOI/OpenAlex/arXiv)
                                     │              ├─ paper_publications (화면 대표 출판물)
                                     │              └─ paper_links (arXiv 무료 원문 등 보조 링크)
                                     ▼
Author/git weekly issue ─▶ schema·rights gate ─▶ human review ─▶ Core API/Postgres
                                                                  │
frontend /papers ◀──────── GET /papers (week|month|year) ◀────────┘

[향후] Paper Analyzer/RAG ── read-only reference ──▶ canonical papers
```

- **Core API `papers` 모듈**이 canonical metadata, 대표 출판물, 보조 링크, 발행된 주간 이슈,
  월간·연간 순위 스냅샷을 조회한다. 학습자 요청 경로에서는 외부 메타데이터·원문 서비스 API나
  LLM을 호출하지 않는다.
- **수집 출처와 표시 출판물 분리**: `paper_ingestion_records(provider, external_id)`는 어떤 API 응답에서
  후보를 발견했는지 나타내는 provenance이며 화면 링크를 결정하지 않는다. `paper_publications.is_primary`
  행만 `primary_publication`으로 직렬화한다. 기존 `papers.paper_key`가 `arxiv:*`여도 불변 내부 키일 뿐,
  arXiv를 대표 출판물로 강제하지 않는다.
- **콘텐츠 진입점**은 주간 원본 `_workspace/content/papers/{year}/{week}.json`
  (예: `2026/2026-W01.json`)과 기간순위 원본
  `_workspace/content/papers/rankings/{month|year}/{period_key}.json`
  대신 버전 보존 파일 `{period_key}.v{ranking_version}.json`
  (예: `month/2026-01.v1.json`, `year/2026.v1.json`) 또는 향후 CMS다. 두 경로 모두
  `draft → in_review → approved → published`를 따르며 사람 100% 검수를 거친다.
- **mock/API seam 컴파일**: 결정론 sync/compile 스크립트가 위 원본 전체를 검증·정렬·중복 제거해
  `frontend/src/content/papers.json` 단일 catalog를 생성한다(생성 파일 직접 편집 금지). mock의
  `getPapers(query)`는 catalog를 week/month/year로 투영해 Core API와 동일한 `PaperTrendResponse`를
  반환하며, 백엔드 시드는 `_workspace/content/papers/` 원본을 읽는다. 로컬 mock과 명시적 개발 플래그
  `SSENBAI_PAPER_INCLUDE_IN_REVIEW=true`가 켜진 Core API는 사람 검수 전 콘텐츠도 미리 볼 수 있지만
  원본 `content_status`를 응답에 보존하고 화면에 비발행 미리보기 배너를 표시한다. 프로덕션 기본값의
  공개 Core API `content_status`는 항상 `published`다.
- **주간 발행 원자성**: `published` 전이 트랜잭션은 해당 이슈의 순위 1~5가 중복 없이 정확히
  5개인지 검증한다. 2026년 첫 이슈는 ISO `2026-W01`이지만 수집 창을 `2026-01-01..2026-01-04`로
  잘라 사용하고, 이후 주는 월요일~일요일 전체 창을 사용한다.
- **순위 분리**: `paper_issue_items.weekly_rank`는 그 주의 Top 5다. 월간·연간은
  `paper_period_rankings`의 별도 발행 스냅샷이며 citation count·venue tier·influence score·editorial
  score와 정책 버전을 함께 보존한다. 과거 순위를 현재 citation 값으로 재계산하지 않는다.
- **읽기 격리**: 공개 API는 `paper_issues.status='published'`와 기간순위의 최신 published
  `content_version`만 노출한다. draft/in_review/approved 이슈·순위는 공개 응답에서 제외한다.
- **대표 출판물 선택**: DOI와 공식 학회/저널 landing이 확인된 동료평가 `journal|conference` 출판물을
  대표로 둔다. 공식 조직/출판사 landing을 `landing_url`로 사용하고, 없을 때만 검증한 DOI resolver를
  임시 canonical로 허용한다. 검증된 동료평가 출판물이 없으면 arXiv landing을 `preprint` 대표로 둔다.
  OpenAlex/Crossref 레코드 페이지는 증거·메타데이터 링크이지 대표 원문 링크가 아니다. arXiv 버전이
  있으면 동료평가 출판 후에도 `alternate_links(kind=arxiv, access_status=free)`로 유지한다.
- **중복 병합**: DOI는 `doi:`/`https://doi.org/` 제거+URL decode+소문자, OpenAlex는 URL 제거+대문자
  `W…`, arXiv는 `arXiv:` 제거+소문자+`vN` suffix 제거 후 비교한다. DOI exact → OpenAlex Work ID exact
  → arXiv ID exact 순서의 hard key로 합친다. 하나라도 이미 서로 다른 canonical paper를 가리키면 자동
  병합하지 않고 `identity_conflict`로 격리한다. 제목·저자·연도 유사도는 후보 제안에만 쓰며 자동 병합
  키가 아니다. 병합 survivor는 `paper_issue_items` 등에서 참조 중인 가장 오래된 `papers.id/paper_key`로
  고정하고, 나머지는 `merged_into_id` tombstone으로 보존한다. `10.48550/arXiv.*` resolver DOI는 arXiv
  identifier의 alias로만 취급하며 peer-reviewed 출판 DOI나 `identifiers.doi`로 승격하지 않는다.
- **후보·지표 소스**: OpenAlex(CC0)와 Crossref 공개 서지 메타데이터를 사용한다. OpenAlex 후보 수집은
  기존 arXiv source 필터를 선택 모드로 유지하되, 기본 확장 모드는 AI/CV topic+발행일에 `journal`·
  `conference`·`preprint`를 포함하며 `primary_location.source=arXiv`를 필수 조건으로 두지 않는다.
  Crossref도 같은 기간의 journal article·proceedings article 후보를 수집한다. Semantic Scholar 데이터는
  상업 이용 expanded license가 확정되기 전 shipped citation/순위 소스로 사용하지 않는다. 모든 citation
  근거에는 `metrics_source`와 `citation_checked_at`을 남긴다.
- **심사 상태 근거**: `publication_type`과 `review_status`는 별도 필드다. arXiv 단독은
  `preprint/preprint`; 학회·저널명 문자열이나 DOI 존재만으로 `peer_reviewed`를 추론하지 않는다.
  공식 proceedings/journal landing과 출판 메타데이터를 대조하고 `review_evidence_url`을 저장한 경우에만
  `journal|conference/peer_reviewed`로 승격한다. 불충분하면 `review_status=unknown`이다.
- **저작권·출처 경계**: OpenAlex CC0와 Crossref의 재사용 가능한 서지 사실(식별자·제목·저자·venue·
  날짜·인용 지표)만 수집 snapshot에 보존한다. Crossref abstract는 별도 권리 확인 없이는 저장·번역·
  노출하지 않는다. `access_status=free`는 무료 열람 사실일 뿐 재배포 라이선스를 뜻하지 않으며,
  라이선스가 검증되지 않으면 `license_code/license_url=null`이다. PDF·HTML 원문·표·그림은 프록시,
  캐시, 재호스팅하지 않고 링크만 제공한다. `tldr`는 자체 한국어 정확히 4단으로 저작한다.
- **UI 상태 계약**: 모든 카드가 대표 출판물에서 `Journal|Conference|Preprint|Other`와
  `Peer-reviewed|Preprint|Review status unverified`를 결정론적으로 표시한다. journal/conference와
  peer-reviewed는 함께 표시하고, preprint/preprint의 중복 라벨은 `Preprint` 하나로 축약한다.
- **155편 migration/cutover**: (1) additive migration으로 수집·식별자·출판물·링크 테이블과
  `first_public_at`을 만들고 기존 `paper_key/id`, issue/ranking FK를 보존한다. (2) 기존 arXiv source를
  ingestion+identifier+preprint primary로 backfill한 뒤 OpenAlex/Crossref로 DOI·venue·review 근거를 보강해,
  공식 출판물이 확인된 행만 primary를 교체하고 arXiv를 alternate로 이동한다. (3) published item 전부가
  active canonical paper+대표 출판물을 갖는지 검증한 다음 API·mock fixture·FE를 `paper-trends.v2`로 원자
  전환한다. legacy `papers.source_* / doi / canonical_url / license_* / venue / published_at`은 한 릴리스
  read-only로 남긴 뒤 v1 사용량 0을 확인한 후 제거한다.
- **UI 재사용 범위**: `/news`의 최대 폭·필터 pill·카드 리듬·로딩 패턴을 참고하되,
  `NewsItem/news_items`와 Paper 타입·테이블을 합치지 않는다. Paper는 저자·식별자·주/월/년 순위·
  권리 메타데이터가 필요해 별도 도메인 계약을 유지한다.

**채택 근거**: 최신 논문은 인용 누적이 느려 단일 citation 정렬이 편향되므로, 인용·학회·영향도
근거를 스냅샷으로 남기면서 사람 편집 점수를 분리해 재현성과 설명 가능성을 확보한다.

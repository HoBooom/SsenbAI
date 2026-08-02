-- SsenbAI DB 스키마 정본 (사람이 읽는 DDL — 구현은 backend/alembic/versions/0001_initial.py)
-- 규약: id UUID DEFAULT gen_random_uuid(), created_at/updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
--       enum은 varchar + CHECK(마이그레이션 유연성), soft delete(deleted_at)는 표기된 테이블만.
-- 익스텐션: vector(pgvector), ltree, pgcrypto(gen_random_uuid).

CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS ltree;
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- ============ 사용자·인증 ============

CREATE TABLE users (
  id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  email               varchar(255) NOT NULL UNIQUE,
  name                varchar(120) NOT NULL DEFAULT '',
  role                varchar(20)  NOT NULL DEFAULT 'learner'
                      CHECK (role IN ('learner','instructor','org_admin','super_admin')),
  status              varchar(20)  NOT NULL DEFAULT 'active' CHECK (status IN ('active','suspended')),
  school              varchar(120),                    -- 0003 (F-ACCOUNT-002) 프로필: 학교
  phone               varchar(20),                     -- 0003 일반 가입 시 수집, OAuth는 마이페이지/결제 시(freemium 대비)
  email_notifications boolean NOT NULL DEFAULT true,   -- 0003 이메일 알림 수신
  marketing_opt_in    boolean NOT NULL DEFAULT false,  -- 0003 마케팅 수신 동의
  created_at          timestamptz NOT NULL DEFAULT now(),
  updated_at          timestamptz NOT NULL DEFAULT now(),
  deleted_at          timestamptz                      -- 탈퇴 = soft delete(+email 치환·identities 삭제·세션 revoke)
);

CREATE TABLE auth_identities (
  id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id             uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  provider            varchar(30) NOT NULL DEFAULT 'password',  -- password | google | ... (SSO 후속)
  provider_subject    varchar(255),
  password_hash       varchar(255),          -- bcrypt (provider='password')
  refresh_token_hash  varchar(255),          -- sha256(불투명 refresh — 고엔트로피라 bcrypt 불필요), 회전 시 교체
  refresh_expires_at  timestamptz,
  created_at          timestamptz NOT NULL DEFAULT now(),
  updated_at          timestamptz NOT NULL DEFAULT now(),
  UNIQUE (user_id, provider)
);

CREATE TABLE sessions (
  id                 uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id            uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  refresh_jti        varchar(64) NOT NULL UNIQUE,   -- refresh 식별자(재사용 감지)
  refresh_token_hash varchar(255),                  -- sha256(불투명 refresh) — 세션 단위 회전 (0002, OAuth 지원)
  expires_at         timestamptz NOT NULL,
  revoked_at         timestamptz,
  created_at         timestamptz NOT NULL DEFAULT now(),
  updated_at         timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX ix_sessions_user ON sessions(user_id);

-- ============ 구독·결제 (스키마만, 라우트는 P1) ============

CREATE TABLE plans (
  id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  code       varchar(40) NOT NULL UNIQUE,     -- free | pro_monthly | ...
  name       varchar(120) NOT NULL,
  price_krw  integer NOT NULL DEFAULT 0,
  period     varchar(10) NOT NULL DEFAULT 'month' CHECK (period IN ('month','year')),
  status     varchar(20) NOT NULL DEFAULT 'active' CHECK (status IN ('active','retired')),
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE subscriptions (
  id                    uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id               uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  plan_id               uuid NOT NULL REFERENCES plans(id),
  status                varchar(20) NOT NULL DEFAULT 'active'
                        CHECK (status IN ('active','past_due','canceled','expired')),
  current_period_start  timestamptz,
  current_period_end    timestamptz,
  pg_ref                varchar(255),
  created_at            timestamptz NOT NULL DEFAULT now(),
  updated_at            timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX ix_subscriptions_user ON subscriptions(user_id);

CREATE TABLE payments (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id         uuid NOT NULL REFERENCES users(id),
  subscription_id uuid REFERENCES subscriptions(id),
  amount          integer NOT NULL,
  currency        varchar(3) NOT NULL DEFAULT 'KRW',
  status          varchar(20) NOT NULL DEFAULT 'pending'
                  CHECK (status IN ('pending','paid','failed','refunded')),
  pg_ref          varchar(255),
  paid_at         timestamptz,
  created_at      timestamptz NOT NULL DEFAULT now(),
  updated_at      timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE webhook_events (            -- 결제 웹훅 멱등 처리(core-api-backend §4)
  id           uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  provider     varchar(30) NOT NULL,
  event_id     varchar(255) NOT NULL,
  payload      jsonb NOT NULL DEFAULT '{}',
  processed_at timestamptz,
  created_at   timestamptz NOT NULL DEFAULT now(),
  UNIQUE (provider, event_id)
);

-- ============ 커리큘럼·콘텐츠 ============

CREATE TABLE tracks (
  id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  track_key  varchar(20) NOT NULL UNIQUE,     -- ml | nlp | cv | math
  title      varchar(120) NOT NULL,
  position   integer NOT NULL DEFAULT 0,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE courses (                    -- curriculum.json의 level 단위(track×L1..L5)
  id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  track_id   uuid NOT NULL REFERENCES tracks(id) ON DELETE CASCADE,
  level      varchar(10) NOT NULL,            -- "L1".."L5"
  title      varchar(160) NOT NULL,
  position   integer NOT NULL DEFAULT 0,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (track_id, level)
);

CREATE TABLE lessons (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  course_id       uuid NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
  track_id        uuid NOT NULL REFERENCES tracks(id),
  lesson_id       varchar(120) NOT NULL UNIQUE,  -- "{track}.{slug}" (API 식별자)
  slug            varchar(100) NOT NULL,
  title           varchar(200) NOT NULL,
  description     text NOT NULL DEFAULT '',
  level           varchar(10) NOT NULL,
  position        integer NOT NULL DEFAULT 0,
  is_model_lesson boolean NOT NULL DEFAULT false,
  prerequisites   jsonb NOT NULL DEFAULT '[]',   -- ["{track}.{slug}" | "{slug}"] 권장 선행(표시용) — 접근 잠금에 사용하지 않음(커리큘럼 자유 접근 정책)
  tags            jsonb NOT NULL DEFAULT '[]',
  curriculum_tags jsonb,                          -- 0004 (F-CURR-001) 커리큘럼 표시용 정규 태그(math 태그 필터)
  key_concepts    jsonb,                          -- 0004 주요 개념 (math 챕터 행)
  ai_links        jsonb,                          -- 0004 AI 연결 (math 챕터 행)
  sub_topics      jsonb,                          -- 0005 세부 목차 [{title, summary}] (챕터 펼침 영역)
  status          varchar(20) NOT NULL DEFAULT 'draft'
                  CHECK (status IN ('draft','in_review','approved','published')),
  content_version integer NOT NULL DEFAULT 1,
  concept         jsonb,                          -- concept.v1 문서 통저장 (F-CONTENT-001 인라인 편집 = 이 컬럼 PUT 교체 + git dual-write)
  applied         jsonb,                          -- applied.v1 문서(모델 레슨만)
  viz_index       jsonb,                          -- visualizations/index.json
  updated_by      uuid REFERENCES users(id),      -- 0008 (F-CONTENT-001) 최근 편집자 귀속(콘솔 표시·감사)
  created_at      timestamptz NOT NULL DEFAULT now(),
  updated_at      timestamptz NOT NULL DEFAULT now(),  -- 0008: 인라인 편집 낙관적 잠금 토큰(expected_updated_at 비교 기준)
  deleted_at      timestamptz
);
CREATE INDEX ix_lessons_course ON lessons(course_id);
CREATE INDEX ix_lessons_status ON lessons(status);

CREATE TABLE notebooks (
  id             uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  lesson_id      uuid NOT NULL UNIQUE REFERENCES lessons(id) ON DELETE CASCADE,
  schema_version varchar(20) NOT NULL DEFAULT 'notebook.v1',
  created_at     timestamptz NOT NULL DEFAULT now(),
  -- 0013: 노트북 인라인 편집의 **개념과 분리된** 낙관적 잠금 토큰(notebook-inline-edit.md §2.5).
  -- PUT /lessons/{key}/notebook이 명시적으로 now로 전진시킨다(셀만 바뀌면 onupdate 미발화).
  updated_at     timestamptz NOT NULL DEFAULT now(),
  updated_by     uuid REFERENCES users(id)          -- 0013: 최근 편집자 귀속
);

CREATE TABLE cells (
  id                 uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  notebook_id        uuid NOT NULL REFERENCES notebooks(id) ON DELETE CASCADE,
  cell_key           varchar(80) NOT NULL,        -- "cell-train" (콘텐츠 스키마 id)
  type               varchar(10) NOT NULL CHECK (type IN ('code','markdown')),
  position           integer NOT NULL DEFAULT 0,
  source             text,                        -- markdown 셀 본문
  intentional_error  boolean NOT NULL DEFAULT false,
  learning_objective text,
  path               ltree NOT NULL,              -- "{track}.{slug}.{cell_key}" — 라벨은 [a-z0-9_]만: '-'→'_' 치환
  created_at         timestamptz NOT NULL DEFAULT now(),
  updated_at         timestamptz NOT NULL DEFAULT now(),
  deleted_at         timestamptz,
  UNIQUE (notebook_id, cell_key)
);
CREATE INDEX ix_cells_path ON cells USING GIST (path);

CREATE TABLE cell_variants (              -- (cell, framework, difficulty) 행 단위 정규화 — validate 단일 조회
  id                 uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  cell_id            uuid NOT NULL REFERENCES cells(id) ON DELETE CASCADE,
  framework          varchar(20) NOT NULL CHECK (framework IN ('numpy','pytorch','tensorflow')),
  difficulty         varchar(10) NOT NULL CHECK (difficulty IN ('easy','medium','hard')),
  full_solution      text NOT NULL,
  slots              jsonb NOT NULL,              -- [{id, answer}]
  block_split        jsonb NOT NULL,              -- {blocks: [..]}
  distractors        jsonb,                       -- medium만(정답 블록 수와 동수)
  static_output      text NOT NULL,              -- 평문 표현(불변·항상 필수) — outputs가 있어도 폴백/alt 소스로 유지
  -- [additive 2026-07-29] typed output — contracts/notebook-cell-outputs.md 정본.
  -- nullable + 백필 없음. 직렬화는 NULL이면 키 자체를 방출하지 않는다(distractors/hints와 동일)
  -- → 기존 1037 변형의 시드 왕복 deep_diff == 0 이 보존된다.
  -- 원소: {type:"stream"|"table"|"image"|"error", ...} 판별 유니온
  outputs            jsonb,
  reveal_on_complete boolean NOT NULL,
  hints              jsonb,
  created_at         timestamptz NOT NULL DEFAULT now(),
  updated_at         timestamptz NOT NULL DEFAULT now(),
  UNIQUE (cell_id, framework, difficulty)
);

CREATE TABLE golden_outputs (             -- [향후 고도화 — AI 컴파일러] 스키마만 선생성(레저 verification 3)
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  cell_id         uuid NOT NULL REFERENCES cells(id) ON DELETE CASCADE,
  cache_key       varchar(128) NOT NULL UNIQUE,   -- hash(normalize(code)+vks_digest+seed+difficulty+framework+content_version)
  status          varchar(20) NOT NULL DEFAULT 'draft'
                  CHECK (status IN ('draft','generated','verified','stale')),
  content_version integer NOT NULL,
  difficulty      varchar(10) NOT NULL CHECK (difficulty IN ('easy','medium','hard')),
  framework       varchar(20) NOT NULL CHECK (framework IN ('numpy','pytorch','tensorflow')),
  seed            integer NOT NULL DEFAULT 42,
  source          varchar(10) NOT NULL DEFAULT 'fixed' CHECK (source IN ('llm','rule','fixed')),
  content         jsonb NOT NULL DEFAULT '{}',
  reviewed_at     timestamptz,
  reviewer_id     uuid REFERENCES users(id),
  created_at      timestamptz NOT NULL DEFAULT now(),
  updated_at      timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE content_versions (           -- 발행 이력(content-pipeline)
  id           uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  lesson_id    uuid NOT NULL REFERENCES lessons(id) ON DELETE CASCADE,
  version      integer NOT NULL,
  status       varchar(20) NOT NULL CHECK (status IN ('draft','in_review','approved','published')),
  changelog    text NOT NULL DEFAULT '',
  published_at timestamptz,
  created_by   uuid REFERENCES users(id),
  created_at   timestamptz NOT NULL DEFAULT now(),
  UNIQUE (lesson_id, version)
);

CREATE TABLE review_tasks (               -- 사람 검수 큐(content-pipeline)
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  lesson_id       uuid NOT NULL REFERENCES lessons(id) ON DELETE CASCADE,
  content_version integer NOT NULL,
  status          varchar(24) NOT NULL DEFAULT 'pending'
                  CHECK (status IN ('pending','approved','changes_requested')),
  reviewer_id     uuid REFERENCES users(id),
  notes           text NOT NULL DEFAULT '',
  created_at      timestamptz NOT NULL DEFAULT now(),
  updated_at      timestamptz NOT NULL DEFAULT now()
);

-- ============ 학습 상태 ============

CREATE TABLE enrollments (
  id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id     uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  course_id   uuid NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
  status      varchar(20) NOT NULL DEFAULT 'active' CHECK (status IN ('active','completed','dropped')),
  enrolled_at timestamptz NOT NULL DEFAULT now(),
  created_at  timestamptz NOT NULL DEFAULT now(),
  updated_at  timestamptz NOT NULL DEFAULT now(),
  UNIQUE (user_id, course_id)
);

CREATE TABLE progress (
  id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id     uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  lesson_id   uuid NOT NULL REFERENCES lessons(id) ON DELETE CASCADE,
  status      varchar(20) NOT NULL DEFAULT 'started' CHECK (status IN ('started','completed')),
  score       numeric(5,2),
  last_run_at timestamptz,
  created_at  timestamptz NOT NULL DEFAULT now(),
  updated_at  timestamptz NOT NULL DEFAULT now(),
  UNIQUE (user_id, lesson_id)
);

CREATE TABLE user_cell_state (
  id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id     uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  cell_id     uuid NOT NULL REFERENCES cells(id) ON DELETE CASCADE,
  framework   varchar(20) NOT NULL CHECK (framework IN ('numpy','pytorch','tensorflow')),
  difficulty  varchar(10) NOT NULL CHECK (difficulty IN ('easy','medium','hard')),
  status      varchar(20) NOT NULL DEFAULT 'correct' CHECK (status IN ('attempted','correct')),
  attempts    integer NOT NULL DEFAULT 1,
  correct_at  timestamptz,
  last_run_at timestamptz NOT NULL DEFAULT now(),
  created_at  timestamptz NOT NULL DEFAULT now(),
  updated_at  timestamptz NOT NULL DEFAULT now(),
  UNIQUE (user_id, cell_id, framework, difficulty)
);

CREATE TABLE user_section_states (        -- 0007 — 세부 목차(개념 섹션) 진도(개념 전용 레슨)
  id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id     uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  lesson_id   uuid NOT NULL REFERENCES lessons(id) ON DELETE CASCADE,
  section_id  varchar(100) NOT NULL,      -- concept.sections[].id
  status      varchar(20) NOT NULL CHECK (status IN ('studying','completed')),  -- studying은 completed 강등 불가
  created_at  timestamptz NOT NULL DEFAULT now(),
  updated_at  timestamptz NOT NULL DEFAULT now(),
  UNIQUE (user_id, lesson_id, section_id)
);

CREATE TABLE retention_metrics (          -- [MVP] D1/D7·난이도 진행 깊이(게이트 지표)
  id                   uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id              uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  metric_date          date NOT NULL,
  visited              boolean NOT NULL DEFAULT true,
  max_difficulty_depth varchar(10) CHECK (max_difficulty_depth IN ('easy','medium','hard')),
  created_at           timestamptz NOT NULL DEFAULT now(),
  updated_at           timestamptz NOT NULL DEFAULT now(),
  UNIQUE (user_id, metric_date)
);

-- ============ 반·과제 (스키마만, 라우트는 P3) ============

CREATE TABLE classes (
  id            uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  instructor_id uuid NOT NULL REFERENCES users(id),
  name          varchar(160) NOT NULL,
  join_code     varchar(20) UNIQUE,
  created_at    timestamptz NOT NULL DEFAULT now(),
  updated_at    timestamptz NOT NULL DEFAULT now(),
  deleted_at    timestamptz
);

CREATE TABLE class_members (
  id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  class_id   uuid NOT NULL REFERENCES classes(id) ON DELETE CASCADE,
  user_id    uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  created_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (class_id, user_id)
);

CREATE TABLE assignments (
  id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  class_id   uuid NOT NULL REFERENCES classes(id) ON DELETE CASCADE,
  lesson_id  uuid NOT NULL REFERENCES lessons(id),
  title      varchar(200) NOT NULL,
  due_at     timestamptz,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE submissions (
  id            uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  assignment_id uuid NOT NULL REFERENCES assignments(id) ON DELETE CASCADE,
  user_id       uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  payload       jsonb NOT NULL DEFAULT '{}',
  submitted_at  timestamptz NOT NULL DEFAULT now(),
  created_at    timestamptz NOT NULL DEFAULT now(),
  updated_at    timestamptz NOT NULL DEFAULT now(),
  UNIQUE (assignment_id, user_id)
);

CREATE TABLE grades (
  id            uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  submission_id uuid NOT NULL UNIQUE REFERENCES submissions(id) ON DELETE CASCADE,
  grader_id     uuid REFERENCES users(id),
  score         numeric(5,2) NOT NULL,
  feedback      text NOT NULL DEFAULT '',
  graded_at     timestamptz NOT NULL DEFAULT now(),
  created_at    timestamptz NOT NULL DEFAULT now(),
  updated_at    timestamptz NOT NULL DEFAULT now()
);

-- ============ 빌더·RAG·뉴스·운영 (스키마만) ============

CREATE TABLE architectures (
  id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id    uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  name       varchar(160) NOT NULL,
  graph_json jsonb NOT NULL DEFAULT '{}',
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE predictions (
  id                uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  architecture_id   uuid NOT NULL REFERENCES architectures(id) ON DELETE CASCADE,
  predicted_metrics jsonb NOT NULL DEFAULT '{}',
  created_at        timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE papers (
  id                 uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  paper_key          varchar(180) NOT NULL UNIQUE, -- 불변 내부 키; 기존 arxiv:* 값도 display 우선순위 아님
  title              text NOT NULL,
  title_ko           text NOT NULL,                -- 학습자 화면 한글 제목; 원제 title도 함께 보존
  authors            jsonb NOT NULL DEFAULT '[]',
  abstract           text NOT NULL DEFAULT '',      -- 권리 확인된 내부 RAG 입력만; Paper 경향 API 미노출
  first_public_at    date,                         -- 주간 귀속 기준; 출판판 날짜와 분리
  summary            text NOT NULL DEFAULT '',      -- F-RAG-001 일반 분석 요약; 경향 TLDR와 분리
  identity_status    varchar(24) NOT NULL DEFAULT 'active'
                     CHECK (identity_status IN ('active','merged','identity_conflict')),
  merged_into_id     uuid REFERENCES papers(id) ON DELETE RESTRICT,
  created_at         timestamptz NOT NULL DEFAULT now(),
  updated_at         timestamptz NOT NULL DEFAULT now(),
  CHECK ((identity_status = 'merged' AND merged_into_id IS NOT NULL) OR
         (identity_status <> 'merged' AND merged_into_id IS NULL)),
  CHECK (merged_into_id IS NULL OR merged_into_id <> id)
);

-- 수집 API의 provenance/후보 상태. paper_id가 null인 non-arXiv journal/conference 후보도 보존한다.
-- metadata_snapshot에는 식별자·제목·저자·venue·날짜·인용수 등 서지 사실만 두며 원문/PDF/그림 및
-- 별도 권리 확인 없는 Crossref abstract는 저장하지 않는다.
CREATE TABLE paper_ingestion_records (
  id                    uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  provider              varchar(24) NOT NULL
                        CHECK (provider IN ('arxiv','openalex','crossref','publisher','manual','other')),
  external_id           varchar(255) NOT NULL,
  source_url            varchar(1000) NOT NULL,
  source_license_code   varchar(80),
  candidate_state       varchar(24) NOT NULL DEFAULT 'discovered'
                        CHECK (candidate_state IN ('discovered','matched','merged','rejected','identity_conflict')),
  paper_id              uuid REFERENCES papers(id) ON DELETE SET NULL,
  metadata_snapshot     jsonb NOT NULL DEFAULT '{}',
  fetched_at            timestamptz NOT NULL,
  identity_checked_at   timestamptz,
  created_at            timestamptz NOT NULL DEFAULT now(),
  updated_at            timestamptz NOT NULL DEFAULT now(),
  UNIQUE (provider, external_id),
  CHECK ((candidate_state IN ('matched','merged')) = (paper_id IS NOT NULL))
);

-- Canonical work identity의 hard keys. 정규화 규칙은 architecture.md §6이며 title fuzzy match는 금지한다.
CREATE TABLE paper_identifiers (
  id                    uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  paper_id              uuid NOT NULL REFERENCES papers(id) ON DELETE CASCADE,
  identifier_type       varchar(20) NOT NULL
                        CHECK (identifier_type IN ('doi','openalex','arxiv','publisher')),
  normalized_value      varchar(500) NOT NULL,
  source_record_id      uuid REFERENCES paper_ingestion_records(id) ON DELETE SET NULL,
  resolver_url          varchar(1000),
  verified_at           timestamptz NOT NULL,
  created_at            timestamptz NOT NULL DEFAULT now(),
  updated_at            timestamptz NOT NULL DEFAULT now(),
  UNIQUE (identifier_type, normalized_value),
  UNIQUE (paper_id, identifier_type, normalized_value)
);

-- 화면 대표 출판물. 수집 provider와 무관하며 paper당 is_primary=true가 최대 하나다.
CREATE TABLE paper_publications (
  id                           uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  paper_id                     uuid NOT NULL REFERENCES papers(id) ON DELETE CASCADE,
  source_record_id             uuid REFERENCES paper_ingestion_records(id) ON DELETE SET NULL,
  publication_type             varchar(20) NOT NULL
                               CHECK (publication_type IN ('journal','conference','preprint','other')),
  review_status                varchar(20) NOT NULL
                               CHECK (review_status IN ('peer_reviewed','preprint','unknown')),
  venue_name                   varchar(255),
  publisher_name               varchar(255),
  publication_date             date,
  doi_identifier_id            uuid REFERENCES paper_identifiers(id) ON DELETE SET NULL,
  landing_url                  varchar(1000) NOT NULL, -- 공식 학회/저널/출판사 landing; 없을 때 검증한 DOI resolver
  landing_url_kind             varchar(20) NOT NULL
                               CHECK (landing_url_kind IN ('official','doi_resolver','arxiv')),
  access_status               varchar(20) NOT NULL DEFAULT 'unknown'
                               CHECK (access_status IN ('free','open_access','subscription','unknown')),
  license_code                varchar(80),            -- null=재배포 권리 미확인; free와 동의어가 아님
  license_url                 varchar(1000),
  license_checked_at          timestamptz,
  metadata_source             varchar(24) NOT NULL
                              CHECK (metadata_source IN ('arxiv','openalex','crossref','publisher','manual','other')),
  metadata_checked_at         timestamptz NOT NULL,
  review_evidence_url         varchar(1000),
  is_primary                  boolean NOT NULL DEFAULT false,
  created_at                  timestamptz NOT NULL DEFAULT now(),
  updated_at                  timestamptz NOT NULL DEFAULT now(),
  CHECK ((publication_type = 'preprint') = (review_status = 'preprint')),
  CHECK (review_status <> 'peer_reviewed' OR
         (publication_type IN ('journal','conference') AND review_evidence_url IS NOT NULL)),
  CHECK ((landing_url_kind = 'arxiv') = (publication_type = 'preprint'))
);

CREATE UNIQUE INDEX uq_paper_publications_primary
  ON paper_publications (paper_id) WHERE is_primary;
CREATE UNIQUE INDEX uq_paper_publications_doi
  ON paper_publications (doi_identifier_id) WHERE doi_identifier_id IS NOT NULL;

-- 대표 landing 이외의 학습자/감사 링크. arXiv 무료 원문은 peer-reviewed 대표 출판 후에도 유지한다.
CREATE TABLE paper_links (
  id                    uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  paper_id              uuid NOT NULL REFERENCES papers(id) ON DELETE CASCADE,
  source_record_id      uuid REFERENCES paper_ingestion_records(id) ON DELETE SET NULL,
  link_kind             varchar(20) NOT NULL
                        CHECK (link_kind IN ('arxiv','publisher','repository','openalex','crossref','other')),
  label                 varchar(80) NOT NULL,
  url                   varchar(1000) NOT NULL,
  access_status         varchar(20) NOT NULL DEFAULT 'unknown'
                        CHECK (access_status IN ('free','open_access','subscription','unknown')),
  license_code          varchar(80),
  license_url           varchar(1000),
  license_checked_at    timestamptz,
  created_at            timestamptz NOT NULL DEFAULT now(),
  updated_at            timestamptz NOT NULL DEFAULT now(),
  UNIQUE (paper_id, url)
);

CREATE INDEX idx_paper_ingestion_candidates
  ON paper_ingestion_records (candidate_state, provider, fetched_at DESC);
CREATE INDEX idx_paper_identifiers_paper ON paper_identifiers (paper_id);
CREATE INDEX idx_paper_links_paper ON paper_links (paper_id, link_kind);

-- 기존 155편 migration: paper_key와 id를 바꾸지 않고 published_at→first_public_at을 복사한다.
-- 기존 source_provider/external_id/doi/canonical_url/license*/venue는 위 네 하위 테이블로 backfill한 뒤
-- paper-trends.v2 cutover까지 legacy read-only로 유지하고, v1 종료 migration에서만 제거한다.

-- F-PAPER-001: 매 ISO 주 5편을 한 단위로 검수·원자 발행한다.
-- 첫 부분주 2026-W01은 window_start=2026-01-01, window_end=2026-01-04다.
CREATE TABLE paper_issues (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  issue_key       varchar(10) NOT NULL UNIQUE,      -- YYYY-Www
  iso_year        smallint NOT NULL CHECK (iso_year >= 2026),
  iso_week        smallint NOT NULL CHECK (iso_week BETWEEN 1 AND 53),
  window_start    date NOT NULL CHECK (window_start >= DATE '2026-01-01'),
  window_end      date NOT NULL CHECK (window_end >= window_start),
  status          varchar(20) NOT NULL DEFAULT 'draft'
                  CHECK (status IN ('draft','in_review','approved','published')),
  content_version integer NOT NULL DEFAULT 0 CHECK (content_version >= 0), -- 최초 publish 시 1
  git_sha         varchar(64),
  created_by      uuid REFERENCES users(id),
  reviewed_by     uuid REFERENCES users(id),
  published_by    uuid REFERENCES users(id),
  reviewed_at     timestamptz,
  published_at    timestamptz,
  created_at      timestamptz NOT NULL DEFAULT now(),
  updated_at      timestamptz NOT NULL DEFAULT now(),
  deleted_at      timestamptz,
  UNIQUE (iso_year, iso_week),
  UNIQUE (window_start, window_end),
  CHECK ((status <> 'published') OR
         (content_version >= 1 AND reviewed_by IS NOT NULL AND reviewed_at IS NOT NULL AND published_at IS NOT NULL))
);

CREATE TABLE paper_issue_items (
  id                 uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  issue_id           uuid NOT NULL REFERENCES paper_issues(id) ON DELETE CASCADE,
  paper_id           uuid NOT NULL UNIQUE REFERENCES papers(id) ON DELETE RESTRICT,
  weekly_rank        smallint NOT NULL CHECK (weekly_rank BETWEEN 1 AND 5),
  weekly_rationale   text NOT NULL DEFAULT '',
  tldr_lines         jsonb NOT NULL,
  related_lesson     varchar(120),
  created_at         timestamptz NOT NULL DEFAULT now(),
  updated_at         timestamptz NOT NULL DEFAULT now(),
  UNIQUE (issue_id, weekly_rank),
  UNIQUE (issue_id, paper_id),
  CHECK (jsonb_typeof(tldr_lines) = 'array'),
  CHECK (jsonb_array_length(tldr_lines) = 4)        -- 문제·접근·결과·의미 고정 순서
);

-- 월간·연간 편집 순위는 weekly_rank와 분리된 버전 스냅샷이다.
-- 한 버전 묶음은 서비스가 트랜잭션으로 일괄 발행하며 최신 published 버전만 공개한다.
CREATE TABLE paper_period_rankings (
  id                        uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  period_type               varchar(10) NOT NULL CHECK (period_type IN ('month','year')),
  period_start              date NOT NULL CHECK (period_start >= DATE '2026-01-01'),
  period_end                date NOT NULL CHECK (period_end >= period_start),
  -- 종료된 과거 기간도 최신 인용 지표로 새 버전을 산정할 수 있으므로 period_end 이후를 허용한다.
  ranking_as_of             date NOT NULL CHECK (ranking_as_of >= period_start),
  content_version           integer NOT NULL CHECK (content_version >= 1),
  status                    varchar(20) NOT NULL DEFAULT 'draft'
                            CHECK (status IN ('draft','in_review','approved','published')),
  paper_issue_item_id       uuid NOT NULL REFERENCES paper_issue_items(id) ON DELETE CASCADE,
  rank_position             integer NOT NULL CHECK (rank_position >= 1),
  citation_count            integer NOT NULL DEFAULT 0 CHECK (citation_count >= 0),
  metrics_source            varchar(20) NOT NULL
                            CHECK (metrics_source IN ('openalex','crossref','arxiv','manual')),
  citation_checked_at       timestamptz NOT NULL,
  venue_tier                varchar(20) NOT NULL DEFAULT 'unranked',
  venue_score               numeric(5,2) NOT NULL CHECK (venue_score BETWEEN 0 AND 100),
  influence_score           numeric(5,2) NOT NULL CHECK (influence_score BETWEEN 0 AND 100),
  editorial_score           numeric(5,2) NOT NULL CHECK (editorial_score BETWEEN 0 AND 100),
  total_score               numeric(5,2) NOT NULL CHECK (total_score BETWEEN 0 AND 100),
  ranking_policy_version    varchar(40) NOT NULL,
  rationale                 text NOT NULL DEFAULT '',
  ranked_by                 uuid REFERENCES users(id),
  reviewed_by               uuid REFERENCES users(id),
  published_at              timestamptz,
  created_at                timestamptz NOT NULL DEFAULT now(),
  updated_at                timestamptz NOT NULL DEFAULT now(),
  UNIQUE (period_type, period_start, content_version, rank_position),
  UNIQUE (period_type, period_start, content_version, paper_issue_item_id),
  CHECK ((status <> 'published') OR (reviewed_by IS NOT NULL AND published_at IS NOT NULL))
);

CREATE INDEX idx_paper_issues_public
  ON paper_issues (window_start DESC) WHERE status = 'published' AND deleted_at IS NULL;
CREATE INDEX idx_paper_period_rankings_public
  ON paper_period_rankings (period_type, period_start, content_version DESC, rank_position)
  WHERE status = 'published';

CREATE TABLE paper_embeddings (
  id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  paper_id   uuid NOT NULL REFERENCES papers(id) ON DELETE CASCADE,
  chunk_idx  integer NOT NULL,
  chunk_text text NOT NULL,
  embedding  vector(1536),
  created_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (paper_id, chunk_idx)
);

CREATE TABLE analysis_reports (
  id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  paper_id   uuid NOT NULL REFERENCES papers(id) ON DELETE CASCADE,
  content    jsonb NOT NULL DEFAULT '{}',
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE news_items (
  id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  news_key            varchar(160) NOT NULL UNIQUE,
  week_start          date NOT NULL CHECK (extract(isodow FROM week_start) = 1),
  rank                smallint NOT NULL CHECK (rank BETWEEN 1 AND 10),
  tags                text[] NOT NULL CHECK (cardinality(tags) BETWEEN 1 AND 4),
  title               text NOT NULL CHECK (btrim(title) <> ''),
  tldr                text[] NOT NULL CHECK (cardinality(tldr) BETWEEN 3 AND 5),
  source_name         text NOT NULL CHECK (btrim(source_name) <> ''),
  original_url        text NOT NULL UNIQUE CHECK (original_url ~ '^https://'),
  source_published_at date NOT NULL,
  created_at          timestamptz NOT NULL DEFAULT now(),
  updated_at          timestamptz NOT NULL DEFAULT now(),
  CHECK (source_published_at BETWEEN week_start AND (week_start + 6)),
  UNIQUE (week_start, rank)
);

CREATE INDEX ix_news_items_week_rank ON news_items (week_start DESC, rank ASC);
-- evidence_urls는 canonical JSON 전용이며 DB·공개 API에 적재하지 않는다.

CREATE TABLE llm_usage_logs (             -- [향후 고도화] 비용 귀속 — 스키마만
  id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id    uuid REFERENCES users(id),
  cell_id    uuid REFERENCES cells(id),
  course_id  uuid REFERENCES courses(id),
  model      varchar(80) NOT NULL,
  tokens_in  integer NOT NULL DEFAULT 0,
  tokens_out integer NOT NULL DEFAULT 0,
  cost_usd   numeric(10,6) NOT NULL DEFAULT 0,
  cache_hit  boolean NOT NULL DEFAULT false,
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE audit_logs (
  id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  actor_id   uuid REFERENCES users(id),
  action     varchar(80) NOT NULL,
  resource   varchar(160) NOT NULL,
  detail     jsonb NOT NULL DEFAULT '{}',
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE experiments (
  id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  key        varchar(80) NOT NULL UNIQUE,
  name       varchar(200) NOT NULL,
  config     jsonb NOT NULL DEFAULT '{}',
  status     varchar(20) NOT NULL DEFAULT 'draft' CHECK (status IN ('draft','running','done')),
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);

-- ============ 진단·퍼널 (0010 — F-DIAG-001, 명세 §2.5/§8, content-schema §10 assessment.v1) ============
-- 채점 = 결정론(<100ms, LLM 0). 비회원 진단 → 가입 시 claim 귀속(anon_token은 SHA-256 해시만 저장 — refresh 토큰 선례).

CREATE TABLE diagnostic_items (           -- assessment.v1 문항 적재(진단 뱅크 + 레슨 퀴즈 겸용 — usage로 구분)
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  item_key        varchar(120) NOT NULL UNIQUE,  -- assessment.v1 items[].id (콘텐츠 정본 키)
  usage           jsonb NOT NULL DEFAULT '["diagnostic"]',  -- ["diagnostic" | "lesson_quiz"]
  item_type       varchar(40) NOT NULL
                  CHECK (item_type IN ('math_model_link','code_reading','data_eval_judgment',
                                       'ai_code_verification','next_prompt_choice','pipeline_judgment')),
  difficulty      varchar(10) NOT NULL CHECK (difficulty IN ('easy','medium','hard')),
  concept_tags    jsonb NOT NULL,                -- ["{track}.{concept-slug}", ...] 1개+ — 추천 챕터 매핑 근간
  gap_tag         varchar(80),                   -- 뱅크 gap_tag 문안("행렬곱 shape" 등) — 결과 review 노출용(부재 시 concept_tags[0] 폴백, additive 2026-07-13)
  binds_lesson    varchar(120),                  -- 추천 시작 챕터 명시(부재 시 concept_tags→lessons.key_concepts 폴백)
  stem_md         text NOT NULL,
  stimulus        jsonb,                         -- {code, language, intentional_error?} — 코드 읽기/검증형 제시 자료
  answer_format   varchar(20) NOT NULL
                  CHECK (answer_format IN ('single_choice','multi_choice','block_placement')),
  options         jsonb,                         -- [{id, body_md, correct, explanation_md}] — API 노출 시 correct·explanation_md 리댁션
  block_placement jsonb,                         -- answer_format=block_placement일 때(notebook.v1 변형 필드 재사용) — MVP 뱅크는 미사용
  explanation_md  text,                          -- 종합 해설(결과 페이지에서만 노출)
  status          varchar(20) NOT NULL DEFAULT 'draft'
                  CHECK (status IN ('draft','in_review','approved','published')),
  content_version integer NOT NULL DEFAULT 1,
  created_at      timestamptz NOT NULL DEFAULT now(),
  updated_at      timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX ix_diagnostic_items_status_type ON diagnostic_items(status, item_type);

CREATE TABLE diagnostic_sessions (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id         uuid REFERENCES users(id) ON DELETE CASCADE,  -- NULL = 익명(claim 전)
  anon_token_hash varchar(64) UNIQUE,            -- sha256(익명 토큰) — claim 시 NULL로 무효화(core/security.py refresh 선례)
  bank_slug       varchar(80) NOT NULL,          -- 기본 'diag-core-v1'
  item_ids        jsonb NOT NULL,                -- [diagnostic_items.id ...] 출제 순서 고정(문항 순서 재현)
  status          varchar(20) NOT NULL DEFAULT 'active' CHECK (status IN ('active','completed')),
  result          jsonb,                         -- 채점 결과 영속(result shape 통저장 — 결과 페이지 <1s 단일 read)
  started_at      timestamptz NOT NULL DEFAULT now(),
  completed_at    timestamptz,
  claimed_at      timestamptz,                   -- 가입 귀속 시각
  created_at      timestamptz NOT NULL DEFAULT now(),
  updated_at      timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX ix_diagnostic_sessions_user ON diagnostic_sessions(user_id, status);

CREATE TABLE diagnostic_responses (       -- 문항별 응답(문항 분석 — 오답률·변별도, 명세 §9)
  id               uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  session_id       uuid NOT NULL REFERENCES diagnostic_sessions(id) ON DELETE CASCADE,
  item_id          uuid NOT NULL REFERENCES diagnostic_items(id) ON DELETE CASCADE,
  chosen_option_id varchar(20) NOT NULL,
  is_correct       boolean NOT NULL,
  answered_at      timestamptz NOT NULL DEFAULT now(),
  UNIQUE (session_id, item_id)
);

CREATE TABLE funnel_events (              -- 퍼널 지표 근간(명세 §9 — 로드맵→진단→가입→학습→Pro 전환 실측)
  id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  event_type varchar(40) NOT NULL
             CHECK (event_type IN ('diag_start','diag_complete','signup','recommended_chapter_start',
                                   'roadmap_visit','chapter_complete','pro_cta_click','payment')),
  user_id    uuid REFERENCES users(id) ON DELETE SET NULL,  -- 익명 이벤트는 NULL
  anon_id    varchar(64),                 -- 익명 핑거프린트(가입 전후 퍼널 연결)
  session_id uuid,                        -- 진단 세션 연관(FK 아님 — 이벤트는 세션 삭제와 독립 보존)
  properties jsonb NOT NULL DEFAULT '{}',
  created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX ix_funnel_events_type_time ON funnel_events(event_type, created_at);
CREATE INDEX ix_funnel_events_user ON funnel_events(user_id);

-- [향후 — Paid MVP] user_concept_state(오답 개념 상태)·review_queue(취약점 복습 큐, 명세 §2.5.2-3/§8)는
-- Pro 실력 점검·복습 큐 착수 시 정의한다. MVP는 결과 JSONB(review[].gap_tag)로 충분.

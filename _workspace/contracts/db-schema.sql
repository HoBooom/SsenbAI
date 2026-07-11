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
  updated_at     timestamptz NOT NULL DEFAULT now()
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
  static_output      text NOT NULL,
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
  id           uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  title        text NOT NULL,
  authors      jsonb NOT NULL DEFAULT '[]',
  abstract     text NOT NULL DEFAULT '',
  url          varchar(500),
  published_at date,
  summary      text NOT NULL DEFAULT '',
  created_at   timestamptz NOT NULL DEFAULT now(),
  updated_at   timestamptz NOT NULL DEFAULT now()
);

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
  id             uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  news_key       varchar(80) NOT NULL UNIQUE,   -- 콘텐츠 픽스처 id
  category       varchar(20) NOT NULL CHECK (category IN ('research','industry','policy','oss')),
  level          varchar(20) NOT NULL,
  title          text NOT NULL,
  summary        text NOT NULL DEFAULT '',
  source         varchar(200) NOT NULL DEFAULT '',
  date           date NOT NULL,
  related_lesson varchar(120),
  created_at     timestamptz NOT NULL DEFAULT now(),
  updated_at     timestamptz NOT NULL DEFAULT now()
);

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

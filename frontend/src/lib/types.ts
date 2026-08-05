/**
 * TS types mirroring docs/content-schema.md + the future verify API.
 *
 * These shapes are the contract seam: the mock api.ts returns exactly these,
 * and the future REST backend MUST return the same shapes so the swap is a
 * one-layer change. Components depend on these types, never on raw fixtures.
 */

/* ---------- curriculum.json (§7) ---------- */

export type TrackId = "ml" | "nlp" | "cv" | "math";
export type ContentStatus = "draft" | "in_review" | "approved" | "published";

export interface LessonRef {
  slug: string;
  title: string;
  is_model_lesson: boolean;
  prerequisites: string[]; // "{track}.{slug}" or same-track "{slug}" — 권장 선행(표시용), 접근 잠금 아님
  status: ContentStatus;
  /** Short learner-facing description (curriculum chapter row). */
  description?: string;
  /** 커리큘럼 표시용 선택 필드(F-CURR-001, math 트랙): 정규 태그 — 태그 필터 대상. */
  tags?: string[];
  /** 주요 개념 (math 트랙 챕터 행에 칩으로 표시). */
  key_concepts?: string[];
  /** AI 연결 — 이 수학이 쓰이는 AI 응용 (math 트랙). */
  ai_links?: string[];
  /** 세부 목차 — 챕터 하위 항목(제목+친절한 1~2문장 개요). 펼침 영역에 렌더. */
  /** section_id는 concept.sections[i].id — 세부 목차 페이지(/lessons/{id}/s/{n})·진도 키 매핑 */
  sub_topics?: { title: string; summary: string; section_id?: string }[];
}

export interface Level {
  level: string; // "L1".."L5"
  title: string;
  lessons: LessonRef[];
}

export interface Track {
  id: TrackId;
  title: string;
  levels: Level[];
}

export interface Curriculum {
  schema_version: string;
  tracks: Track[];
}

/* ---------- lesson.json (§2) ---------- */

/** "관련 개념 같이보기" 관계(content-schema §2) — 저작 콘텐츠가 실재하는 레슨만 가리킨다. */
export interface RelatedLessonRef {
  lesson_id: string; // "{track}.{slug}" 정규형
  note?: string; // 드롭다운에 보이는 한 줄 이유
}

export interface LessonMetadata {
  track: TrackId;
  level: string;
  title: string;
  slug: string;
  prerequisites: string[];
  /** 관련 개념 챕터(선택, 2026-07-21) — prerequisites(학습 순서)와 별개 축 */
  related_lessons?: RelatedLessonRef[];
  tags: string[];
  is_model_lesson: boolean;
  content_version: number;
  status: ContentStatus;
  /**
   * 낙관적 잠금 토큰(F-CONTENT-001, shared-types §인라인 편집). 선택 — 콘솔/편집기만
   * 사용, 학습자 렌더 무관. 백엔드가 노출 전이면 undefined(그러면 잠금 미적용).
   */
  updated_at?: string;
}

export interface Lesson {
  schema_version: string;
  lesson_id: string; // "{track}.{slug}"
  metadata: LessonMetadata;
  manifest: Record<string, string>;
}

/* ---------- viz.v1 (visualizations/index.json, content-schema §6) ---------- */

export interface VizSandbox {
  /**
   * @deprecated 2026-07-30 — 렌더러가 `sandbox="allow-scripts"`를 리터럴로 적는다.
   * 값은 읽히지 않는다. `allow-same-origin` 금지는 유효(contracts/viz-sandbox-csp.md §5).
   */
  iframe_attrs: string;
  /**
   * @deprecated 2026-07-30 — **무시된다(non-authoritative).** 유효 CSP는 렌더러가 단독
   * 소유한다(`VisualizationFrame.tsx` `baseCsp()`). 콘텐츠 136건 무변경을 위해 필드만 남긴다.
   * 신규 저작 시 적지 않는다(contracts/viz-sandbox-csp.md §2·§5).
   */
  csp?: string;
  /** SSR·로딩 중 높이 힌트. 로드 후 iframe body 실측 높이로 자동 조절한다. */
  max_height_px?: number;
}

/** frames 타입 상태 하나 — 미리 렌더된 프레임(이미지) + 상태 버튼 라벨 (content-schema §6.1) */
export interface VizFrameState {
  id: string;
  /** 상태 버튼 텍스트 — states 2개 이상이면 필수. 한국어(2026-07-28 전환) */
  label?: string;
  /** index.json 기준 상대 경로 (예: "frames/{viz_id}/{state_id}.webp") */
  frame: string;
  alt: string;
  /** [additive 2026-07-28] 영어 원문 보존 — 글로벌 버전용. **렌더하지 않는다**(§6.1) */
  label_en?: string;
  alt_en?: string;
  /** [additive 2026-07-16] 상태 내부 세부 스텝 — 상태 버튼 **윗줄**에 작은 step
   *  버튼으로 렌더(예: CPU step 20→21→22 = 한 스텝에 정확히 한 칸).
   *  frame은 steps[0].frame과 동일(미지원 렌더러 폴백). */
  steps?: VizFrameStep[];
}

/** frames 상태의 세부 스텝 하나 — 상태 버튼 위에 놓이는 작은 진행 버튼 */
export interface VizFrameStep {
  id: string;
  label: string;
  frame: string;
  /** 생략 시 상태의 alt 사용 */
  alt?: string;
  /** 영어 원문 보존(미렌더) — VizFrameState와 동일 규약 */
  label_en?: string;
  alt_en?: string;
}

/** 상태쌍별 짧은 전환 클립(선택) — 없으면 즉시 교체 */
export interface VizFrameClip {
  from: string;
  to: string;
  asset: string; // .webm | .mp4 상대 경로
}

/** type:"frames" 사전 렌더 프레임 상태 시각자료 (2026-07-07, math 신규 표준) */
export interface VizFrames {
  default_state: string;
  states: VizFrameState[];
  clips?: VizFrameClip[];
  /** "16:9" 등 — 프레임 로드 전 박스 확보(레이아웃 시프트 방지) */
  aspect_ratio?: string;
  /** Manim/matplotlib 소스 경로 (예: "src/{viz_id}.py") — 재렌더 재현용 메타 */
  source?: string;
  renderer?: "manim" | "matplotlib";
}

export interface VizItem {
  id: string;
  title: string;
  /** 영어 제목 보존(미렌더) — 글로벌 버전용(§6.1, 2026-07-28) */
  title_en?: string;
  /** self-contained html 파일명 — html 계열 타입에서만 존재(frames는 미사용) */
  asset?: string;
  type: "interactive" | "animation" | "plot" | "frames";
  bound_section: string;
  params?: Record<string, unknown>;
  /** html 계열 타입에서만 필수(frames는 정적 이미지 — 샌드박스 불요) */
  sandbox?: VizSandbox;
  design_tokens?: string;
  /** type:"frames"일 때 필수 */
  frames?: VizFrames;
}

export interface VizIndexDoc {
  schema_version: "viz.v1";
  items: VizItem[];
}

/** index + 에셋 HTML 문자열(srcDoc 렌더용) 묶음 */
export interface VizBundle {
  index: VizIndexDoc;
  assets: Record<string, string>;
  /** frames 이미지/클립 상대 경로 해석 베이스 (mock="/content/{track}/{slug}/visualizations", API=assets 엔드포인트) */
  assetBaseUrl?: string;
}

/* ---------- concept.json (§3) ---------- */

export type Depth = "easy" | "master";

export interface ConceptDepthBody {
  body_md: string;
  katex?: boolean;
  citations?: string[];
  media?: string[];
}

/**
 * [시각→설명] 교차 블록 흐름의 블록 1개 (content-schema §3.2, 2026-07-07 — math 신규 표준).
 * flow가 존재하는 섹션은 flow가 렌더 정본이며 레거시 필드(body_md·media·summary·code_illustration)를 렌더하지 않는다.
 */
/** collapse 안에 들어갈 수 있는 블록 — 접기 중첩은 금지(깊이 1, content-schema §3.2) */
export type ConceptFlowLeafBlock =
  | { type: "text"; body_md: string }
  | { type: "visual"; viz: string; body_md: string; caption?: string }
  | ({ type: "formula" } & ConceptFormula)
  | {
      type: "code";
      language?: "python";
      framework?: "numpy";
      code: string;
      explanation_md: string;
      static_output?: string;
    };

export type ConceptFlowBlock =
  | ConceptFlowLeafBlock
  /**
   * 접기 영역(2026-07-28) — 심화·보충·긴 유도처럼 매번 읽을 필요 없는 묶음을 접어 둔다.
   * 접힌 내용을 읽지 않아도 절의 학습 목표에 도달할 수 있어야 한다(핵심 개념 접기 금지).
   */
  | {
      type: "collapse";
      title: string;
      /** 기본 펼침 여부 — 생략 시 false(접힘) */
      default_open?: boolean;
      blocks: ConceptFlowLeafBlock[];
    };

export interface ConceptBody {
  /** 레거시 단일 산문 본문 — flow 존재 시 사용 금지(배타, §8-13-1) */
  body_md?: string;
  katex?: boolean;
  citations?: string[];
  /** 레거시 — flow 존재 시 사용 금지(visual 블록으로 이관) */
  media?: string[];
  /** math 신규 저작 본문 — 존재 시 렌더 정본(레거시 body_md/media 무시) */
  flow?: ConceptFlowBlock[];
}

export interface ConceptFormula {
  katex: string;
  /** 표 좌측 항목명 — 예: "곱의 전치", "차원 정리" (없으면 "공식") */
  label?: string;
  /** 공식에 등장하는 변수 설명 — 공식 바로 아래 작은 폰트로 렌더 (예: U: m×m 직교행렬) */
  vars?: ConceptSymbol[];
  /** 공식 한 줄 해석 — 구 단위로 짧게 (§3.1 개념서 원칙) */
  note?: string;
  /** "쉽게 말하면" 일상어 직역 — 예: A^{-1}A=I → "되돌리기 × 변환 = 원래 상태" */
  plain?: string;
  /** 핵심 포인트 — "point!" 붉은 강조 한 구 (예: "순서가 뒤집힘") */
  point?: string;
}

export interface ConceptSymbol {
  sym: string;
  meaning: string;
}

/**
 * What·Why·When·How 서사형 정리 카드(§3.1 `summary.narrative`, 2026-07-06 신설, 파일럿: 수학 챕터2 §1·§2).
 * 존재 시 렌더러는 표형(grid) 대신 서사형 세로 흐름으로 렌더한다.
 * 산문(*_md)은 markdown+KaTeX(수식 조각은 $...$ 래핑), 5필드 모두 필수.
 */
export interface ConceptNarrative {
  /** What? — 무엇인지, 1~3문장 */
  what_md: string;
  /** What 산문 아래 중앙 display로 렌더할 대표 공식 1~2개 (formulas와 동일 구조, katex 순수식) */
  what_formulas?: ConceptFormula[];
  /** Why? — 왜 배우는지·이름의 유래·공식이 이렇게 생길 수밖에 없는 이유 */
  why_md: string;
  /** When? — 대표 사용 장면 2~4개 (md 목록 허용, AI/ML 맥락 우선) */
  when_md: string;
  /** How? — 유도·도출 스케치(엄밀 증명 아님, 논리 흐름) */
  how_md: string;
  /** 간략 정리 — 전체를 1~3줄로 압축한 마무리 */
  recap_md: string;
}

export interface ConceptSummary {
  one_liner: string;
  formulas?: ConceptFormula[];
  /** 필수 조건·주의점 — 짧은 구, 0~3개 (§3.1 개념서 원칙) */
  cautions?: string[];
  symbols?: ConceptSymbol[];
  media?: string; // 대표 시각자료 viz id (단일) — 데이터에만 보존, 정리 카드에서는 미렌더(섹션 본문 시각자료와 중복, 2026-07-06)
  /** 존재 시 서사형 카드 렌더(표형 행 미렌더), 부재 시 기존 표형 폴백. one_liner는 여전히 필수(목록·메타·폴백용). */
  narrative?: ConceptNarrative;
}

export interface ConceptCodeIllustration {
  language: "python";
  framework: "numpy";
  code: string;
  explanation_md: string;
  static_output?: string;
}

export interface ConceptSection {
  id: string;
  title: string;
  /** MVP math concept-only sections use a single learner-facing body. */
  body?: ConceptBody;
  /** Legacy/non-math lessons may still expose Easy/Master depth bodies. */
  depth?: Record<Depth, ConceptDepthBody>;
  binds_cells?: string[];
  /** 섹션 상단 정리 카드(한줄정리·핵심 공식·기호표·대표 시각자료). depth 무관 항상 표시. */
  summary?: ConceptSummary;
  /** 읽기 전용 예시 코드 셀(NumPy). depth 무관 항상 표시. */
  code_illustration?: ConceptCodeIllustration;
  /** 비로그인 열람 게이트(2026-08-05) — 서버가 본문을 지운 절. 제목만 남는다. */
  locked?: boolean;
}

export interface ConceptDoc {
  schema_version: string;
  sections: ConceptSection[];
  /** 비로그인에게 일부 절 본문이 지워졌음(2026-08-05). 화면이 안내를 그리는 신호. */
  locked?: boolean;
  locked_section_ids?: string[];
}

/* -------- 콘텐츠 인라인 편집 (F-CONTENT-001 슬라이스1, api-spec §7 / shared-types) -------- */

export type LessonStatus = ContentStatus;

/** PUT /lessons/{lesson_key}/concept 요청 — 전체 문서 교체(PUT). */
export interface ConceptEditRequest {
  concept: ConceptDoc;
  /** 선택 — 낙관적 잠금(advisory). lesson.metadata.updated_at / 직전 응답 updated_at */
  expected_updated_at?: string;
}

/** 200 응답 — 편집으로 status·content_version 불변(발행 경계 소유). */
export interface ConceptEditResponse {
  lesson_id: string;
  status: LessonStatus;
  content_version: number;
  /** 다음 저장의 expected_updated_at 토큰 */
  updated_at: string;
  concept: ConceptDoc;
}

/* ---------- notebook.json (§4) ---------- */

export type Difficulty = "easy" | "medium" | "hard";

/** 등록 스택 enum — content-schema §4.0. 미등록 스택은 게이트 반려. */
export type Stack =
  | "python"
  | "numpy"
  | "pandas"
  | "sql"
  | "matplotlib"
  | "seaborn"
  | "sklearn"
  | "xgboost"
  | "pytorch"
  | "torchvision"
  | "transformers"
  | "openai_compat_api"
  | "diffusers"
  | "gymnasium"
  | "dockerfile"
  | "yaml"
  | "cli"
  | "onnx"
  | "cpp"
  /** 보존 전용 — 신규 저작 금지(content-schema §4.0). archived_implementations[]에만 등장한다. */
  | "tensorflow";

/** practice = 실무(기본, 3변형 필수) / scratch = 원리(easy·medium 2변형 허용) */
export type ImplementationRole = "practice" | "scratch";

export interface Slot {
  id: string;
  answer: string;
  /**
   * [additive] 이 빈칸이 왜 그 답인지 한 줄 설명.
   * 점검 문제에서 채점 뒤 **정답 코드 셀**의 해당 줄에 `# ← …` 주석으로 붙는다.
   * 실습 셀에서는 읽지 않는다(문제 풀이 중 정답이 새면 안 되므로 채점 후에만 쓴다).
   */
  note?: string;
}

export interface BlockSplit {
  blocks: string[];
}

export interface CellVariant {
  full_solution: string;
  slots: Slot[];
  block_split: BlockSplit;
  distractors?: string[]; // medium only
  /** 불변 — 항상 필수(평문 표현·폴백·alt 소스). contracts/notebook-cell-outputs.md D1 */
  static_output: string;
  /**
   * [additive 2026-07-29] 구조화 출력(content-schema §4.5).
   * 존재하면 **렌더 정본**, 부재면 static_output 폴백 — 정규화는 `resolveOutputs` 한 곳에서만.
   */
  outputs?: CellOutputItem[];
  reveal_on_complete: boolean;
  hints?: string[];
}

/**
 * 코드 셀의 구현 1개. hard는 선택(§4.2 — role:"scratch"는 easy·medium 2변형 허용).
 * hard 부재 시 서빙은 medium 폴백(resolveVariant).
 */
export interface Implementation {
  stack: Stack;
  role: ImplementationRole;
  variants: {
    easy: CellVariant;
    medium: CellVariant;
    hard?: CellVariant;
  };
}

export interface MarkdownCell {
  id: string;
  type: "markdown";
  source: string;
}

export interface CodeCell {
  id: string;
  type: "code";
  intentional_error: boolean;
  learning_objective: string;
  /** 1개 이상. 배열 순서 = 탭 표시 순서(§4.0). 길이 1이면 탭 없음. */
  implementations: Implementation[];
  /**
   * 렌더하지 않고 보존만 하는 구현(이관 유예분). 렌더러는 이 필드를 읽지 않는다.
   * 부재가 기본 — 빈 배열로 저작하지 않는다.
   */
  archived_implementations?: Implementation[];
}

export type NotebookCell = MarkdownCell | CodeCell;

export interface Notebook {
  schema_version: string;
  cells: NotebookCell[];
  /**
   * 낙관적 잠금 토큰(`notebooks.updated_at`) — **편집자에게만** 노출되는 필드라
   * optional이다(계약 notebook-inline-edit §2.5 D-A/D-D). 학습자 응답·git 파일에는
   * 없다. PUT 요청 본문에 실어 보내지 않는다(`putNotebook`이 제거).
   */
  updated_at?: string;
}

/* -------- 노트북 인라인 편집 (F-CONTENT-001 슬라이스4, notebook-inline-edit §2) -------- */

/** PUT /lessons/{lesson_key}/notebook 요청 — 전체 문서 교체(PUT). */
export interface NotebookEditRequest {
  notebook: Notebook;
  /** 선택 — 낙관적 잠금(advisory). 개념과 **독립 토큰**: notebooks.updated_at (§2.5) */
  expected_updated_at?: string;
}

/** 200 응답 — status·content_version은 레슨 값이며 편집으로 불변(§2.3). */
export interface NotebookEditResponse {
  lesson_id: string;
  status: LessonStatus;
  content_version: number;
  /** 다음 저장의 expected_updated_at 토큰(= notebooks.updated_at) */
  updated_at: string;
  /** 요청 에코가 아니라 저장 후 재조립된 정준 문서(§4.3) */
  notebook: Notebook;
}

/* ---------- applied.json (§5) ---------- */

export interface ArchNode {
  id: string;
  label: string;
  type: string;
  shape: number[];
}

export interface ArchEdge {
  from: string;
  to: string;
}

export interface Architecture {
  format: string;
  nodes: ArchNode[];
  edges: ArchEdge[];
  mermaid?: string;
  svg_cache?: string;
}

export interface AppliedDoc {
  schema_version: string;
  applied_example: {
    problem_statement: string;
    dataset: {
      name: string;
      description: string;
      source: string;
      license: string;
      splits: Record<string, number>;
    };
    pipeline: { step: string; desc: string; ref_cells?: string[] }[];
    expected_outcome: { metric: string; realistic_range: [number, number] };
    references: string[];
  };
  architecture: Architecture;
}

/* ---------- news.v2 (F-NEWS-001, public weekly feed) ---------- */

export type NewsTldr =
  | [string, string, string]
  | [string, string, string, string]
  | [string, string, string, string, string];

export interface NewsItemV2 {
  id: string;
  week_start: string;
  rank: number;
  tags: string[];
  title: string;
  tldr: NewsTldr;
  source_name: string;
  original_url: string;
  source_published_at: string;
}

export interface NewsDocV2 {
  schema_version: "news.v2";
  items: NewsItemV2[];
}

/* ---------- legacy news.v1 types ---------- */

export type NewsCategory = "research" | "industry" | "policy" | "oss";

export interface NewsItem {
  id: string;
  category: NewsCategory;
  level: string; // "입문" | "중급" | "심화"
  title: string;
  summary: string;
  source: string;
  date: string;
  /** lesson id to jump to ("관련 레슨"); null → link to curriculum ("자세히"). */
  related_lesson: string | null;
}

export interface NewsDoc {
  schema_version: string;
  items: NewsItem[];
}

/* ---------- Paper 경향 (GET /papers — paper-trends.v2) ---------- */

export type PaperPeriod = "week" | "month" | "year";

export type PaperSourceProvider =
  | "arxiv"
  | "openalex"
  | "crossref"
  | "publisher"
  | "manual"
  | "other";

export type PaperPublicationType = "journal" | "conference" | "preprint" | "other";
export type PaperReviewStatus = "peer_reviewed" | "preprint" | "unknown";
export type PaperAccessStatus = "free" | "open_access" | "subscription" | "unknown";
export type PaperLinkKind =
  | "arxiv"
  | "publisher"
  | "repository"
  | "openalex"
  | "crossref"
  | "other";

export interface PaperIdentifiers {
  doi: string | null;
  openalex_id: string | null;
  arxiv_id: string | null;
}

export interface PaperPrimaryPublication {
  publication_type: PaperPublicationType;
  review_status: PaperReviewStatus;
  venue: string | null;
  publisher: string | null;
  publication_date: string | null;
  doi: string | null;
  landing_url: string;
  landing_url_kind: "official" | "doi_resolver" | "arxiv";
  access_status: PaperAccessStatus;
  license_code: string | null;
  license_url: string | null;
  license_checked_at: string | null;
  metadata_source: PaperSourceProvider;
  metadata_checked_at: string;
  review_evidence_url: string | null;
}

export interface PaperAlternateLink {
  kind: PaperLinkKind;
  label: string;
  url: string;
  access_status: PaperAccessStatus;
  license_code: string | null;
  license_url: string | null;
  license_checked_at: string | null;
}

export interface PaperRankingBasis {
  citation_count: number;
  metrics_source: "openalex" | "crossref" | "arxiv" | "manual";
  citation_checked_at: string;
  venue_tier: string;
  venue_score: number;
  influence_score: number;
  editorial_score: number;
  total_score: number;
  policy_version: string;
  rationale: string;
}

export interface PaperTrendItem {
  id: string;
  title: string;
  title_ko: string;
  authors: string[];
  paper_published_at: string;
  identifiers: PaperIdentifiers;
  primary_publication: PaperPrimaryPublication;
  alternate_links: PaperAlternateLink[];
  issue_key: string;
  weekly_rank: 1 | 2 | 3 | 4 | 5;
  weekly_rationale: string;
  period_rank: number | null;
  ranking_basis: PaperRankingBasis | null;
  tldr: [string, string, string, string];
  related_lesson: string | null;
}

export interface PaperTrendResponse {
  schema_version: "paper-trends.v2";
  content_status: "draft" | "in_review" | "approved" | "published";
  period: PaperPeriod;
  period_key: string;
  range: { start: string; end: string };
  ranking_version: number | null;
  ranking_as_of: string | null;
  items: PaperTrendItem[];
  total: number;
  page: number;
  page_size: number;
  updated_at: string;
}

/** Query accepted by GET /papers. Page size is deliberately fixed by this UI. */
export interface PaperTrendQuery {
  period?: PaperPeriod;
  year?: number;
  month?: number;
  week?: number;
  page?: number;
  ranking_version?: number;
}

/* ---------- 셀 출력(typed) — content-schema §4.5 / contracts/notebook-cell-outputs.md ---------- */

/**
 * FE/Engine 내부 타입(콘텐츠 스키마 필드가 아니다).
 * `chart` 제거·`image` 추가 — 계약 §6.3.
 */
export type OutputType = "stream" | "table" | "image" | "error";

/** 표 셀 값 — JSON 원시형만(중첩 객체 금지) */
export type TableCellValue = string | number | boolean | null;

export interface StreamOutput {
  type: "stream";
  text: string;
}

export interface ErrorOutput {
  type: "error";
  text: string;
  /** 예: "ValueError" */
  ename?: string;
  evalue?: string;
}

export interface TableOutput {
  type: "table";
  columns: string[];
  /** 각 행의 길이 == columns.length (게이트 V20) */
  rows: TableCellValue[][];
  /** pandas 인덱스 라벨 — 있으면 좌측 인덱스 열 렌더. 길이 == rows.length */
  index?: string[];
  /** 열별 dtype — 표 하단 메타 줄. 길이 == columns.length */
  dtypes?: string[];
  /** 표 아래 회색 메타 줄(예: "3 rows × 3 columns") */
  caption?: string;
  /** 생략된 행 표시(예: "… 995 rows") */
  truncated?: { rows_total: number; cols_total?: number };
}

/**
 * 저작 시점에 확정된 정적 그림(matplotlib 실제 렌더의 래스터).
 * `src`·`source`는 레슨 `outputs/` 기준 상대 경로 — base는 lessonId에서 파생한다
 * (`outputsBase(lessonId)`). 문서에 base URL을 싣지 않는다(시드 왕복 보존, D10).
 */
export interface ImageOutput {
  type: "image";
  /** 예: "cell-sample-plot/pytorch-1.webp" (.webp | .png) */
  src: string;
  /** 접근성 필수 — 빈 문자열 반려. 레거시 static_output 서술문이 여기로 승계된다. */
  alt: string;
  /** 내재 픽셀 — <img width height>로 레이아웃 박스 예약(CLS 0) */
  width: number;
  height: number;
  /** 재현 소스 — 예: "src/cell-sample-plot.py" (커밋 필수) */
  source: string;
  caption?: string;
}

export type CellOutputItem = StreamOutput | TableOutput | ImageOutput | ErrorOutput;

/* ---------- verify API (mirrors future POST /notebooks/{id}/cells/{cid}/verify) ---------- */

export interface VerifyRequest {
  notebook_id: string;
  cell_id: string;
  stack: Stack;
  difficulty: Difficulty;
  /** ordered block values placed by the learner, one per drop position */
  placements: string[];
}

export interface SlotResult {
  slot_id: string;
  placed: string | null;
  correct: boolean;
}

/**
 * @deprecated `StreamOutput | ErrorOutput`으로 흡수됨(계약 §8 — 구조 동형).
 * 레거시 소비자 호환용 별칭. 신규 코드는 `CellOutputItem`을 쓴다.
 */
export type VerifyOutput = StreamOutput | ErrorOutput;

export interface BlockVerifyResponse {
  cell_id: string;
  difficulty: Difficulty;
  stack: Stack;
  correct: boolean;
  slot_results: SlotResult[];
  /** correct일 때만 비어있지 않음. 레거시 변형이면 [{type:"stream"|"error", text}] */
  outputs: CellOutputItem[];
  reveal_on_complete: boolean;
  meta: {
    deterministic: true;
    llm_cost_usd: 0;
  };
}

/* ---------- progress (GET/PUT /me/progress — shared-types.md) ---------- */

export type SectionProgressStatus = "studying" | "completed";

export interface ProgressDoc {
  /** lesson_id[] */
  completed_lessons: string[];
  /** key = "{lesson_id}::{cell_id}" */
  cell_states: Record<
    string,
    { stack: Stack; difficulty: Difficulty; correct_at: string }
  >;
  /** key = "{lesson_id}::{section_id}" — 세부 목차(섹션) 진도(개념 전용 레슨) */
  section_states?: Record<string, { status: SectionProgressStatus; updated_at: string }>;
  /**
   * key = "{lesson_id}::{section_id}" — 절 점검 문제 **최고** 성적(0025).
   *
   * `section_states`가 "열어 봤는가"라면 이쪽은 "소화했는가"다. 진행 도트의
   * 노랑/초록이 여기서 갈린다.
   */
  section_quiz?: Record<string, { total: number; correct: number; updated_at: string }>;
}

/** PUT /me/progress/quiz — 한 레슨의 절별 채점 결과(절 점검·장 점검 공통). */
export interface SectionQuizUpdate {
  lesson_id: string;
  sections: { section_id: string; total: number; correct: number }[];
}

/** PUT /me/progress 섹션 갱신 변형 — studying은 completed를 강등하지 않음 */
export interface SectionProgressUpdate {
  lesson_id: string;
  section_id: string;
  state: SectionProgressStatus;
}

export interface ProgressUpdate {
  lesson_id: string;
  cell_id: string;
  stack: Stack;
  difficulty: Difficulty;
  correct: true;
}

/* ---------- 진단(diagnostics) — F-DIAG-001 (shared-types.md · api-spec §8) ----------
   문항 리댁션 원칙: 세션 시작 응답의 DiagnosisItem.options에는 correct·explanation_md가
   절대 없다 — 해설은 DiagnosisResult.review에서만 노출. */

export type DiagnosticItemType =
  | "math_model_link"        // 수학-모델 연결
  | "code_reading"           // 코드 읽기
  | "data_eval_judgment"     // 데이터·평가 판단
  | "ai_code_verification"   // AI 코드 검증
  | "next_prompt_choice"     // 다음 프롬프트 선택
  | "pipeline_judgment"      // 실무 파이프라인 판단
  | "concept_check";         // 개념 이해 확인 (F-QUIZ-001 — 섹션 점검 문제)

/** 진단 6유형(결과 페이지 areas 고정 순서). concept_check는 레슨 퀴즈 전용이라 제외한다. */
export const DIAGNOSTIC_AREA_TYPES: DiagnosticItemType[] = [
  "math_model_link",
  "code_reading",
  "data_eval_judgment",
  "ai_code_verification",
  "next_prompt_choice",
  "pipeline_judgment",
];

export type AnswerFormat =
  | "single_choice"
  | "multi_choice"
  | "block_placement"
  | "true_false";           // OX — options는 id "o"/"x" 두 개 고정

/* F-DIAG-002 (api-spec §8.7) — 진단 모드. scope는 "full" 또는 detail_enabled 과목 key. */
export type DiagnosisScope = string;            // "full" | DiagnosisSubjectKey
export type DiagnosisLength = 15 | 30;
export type DiagnosisSubjectKey = "math" | "ml" | "dl" | "llm" | "mlops";

/** GET /diagnostics/subjects 원소 — 인트로 화면의 카드·길이 버튼 가용성 근거(서버 제공). */
export interface DiagnosisSubjectInfo {
  subject: DiagnosisSubjectKey;
  label: string;                                // 한글 과목명(프론트 하드코딩 금지)
  detail_enabled: boolean;                      // 과목별 상세 진단 제공 여부 = MVP 학습 가능 교과목
  available: number;                            // 출제 가능 문항 수
  lengths: DiagnosisLength[];                   // 풀이 감당하는 길이만 — 그 외는 버튼 비활성
}

export interface DiagnosisSubjectsResponse {    // GET /diagnostics/subjects
  subjects: DiagnosisSubjectInfo[];
  full: { available: number; lengths: DiagnosisLength[] };
}

/** 정답을 지운 블록 배치(§8.7.7) — 세션 문항에 실려도 답이 새지 않는다.
    `masked_solution`은 정답 자리가 `token`으로 치환된 코드이고, `blocks`는 정답·오답
    블록을 서버가 섞어 합친 팔레트다(배열 순서로 정답을 유추할 수 없다). */
export interface RedactedBlockPlacement {
  masked_solution: string;
  slots: { id: string; token: string; note?: string | null }[];
  blocks: string[];
  has_distractors: boolean;
}

export interface DiagnosisItem {                // 세션 시작 응답 문항(리댁션됨)
  id: string;                                   // diagnostic_items.id(UUID) — DiagnosisAnswer.item_id로 회신
  item_key: string;                             // assessment.v1 items[].id
  item_type: DiagnosticItemType;
  difficulty: Difficulty;                       // "easy" | "medium" | "hard" (기존 타입 재사용)
  stem_md: string;                              // markdown+KaTeX $..$
  stimulus: { code: string; language: string; intentional_error?: boolean } | null;
  answer_format: AnswerFormat;
  options: { id: string; body_md: string }[];   // correct·explanation_md 미포함(리댁션)
  block_placement?: RedactedBlockPlacement | null;  // answer_format=block_placement일 때만
}

export interface DiagnosisSession {             // POST /diagnostics/sessions → 201
  session_id: string;
  anon_token: string | null;                    // 비로그인만 1회 발급 — localStorage 보관, 이후 X-Diagnostic-Token 헤더
  scope: DiagnosisScope;                        // 요청한 모드(서버 확정값)
  scope_label: string;                          // "전체 진단" | "수학 for 인공지능 상세 진단"
  item_count: number;                           // 실제 출제 수(풀 부족 시 요청 length보다 작을 수 있다)
  items: DiagnosisItem[];                       // 출제 순서 고정(sessions.item_ids)
}

export interface DiagnosisAnswer {              // POST …/responses 요청 원소(전 문항 일괄)
  item_id: string;
  /** 선택형(single_choice·true_false) */
  option_id?: string;
  /** 블록 배치 — 슬롯 id → 배치한 블록 문자열(§8.7.7) */
  slot_values?: Record<string, string>;
}

export interface DiagnosisAreaScore {           // 6영역 고정(뱅크에 없는 유형은 total:0, pct:0)
  item_type: DiagnosticItemType;
  label: string;                                // 한글 영역명(서버 제공 — 프론트 하드코딩 금지)
  correct: number;
  total: number;
  pct: number;                                  // round(100*correct/total)
}

/** 블록 배치 문항의 리뷰 — 슬롯별 배치·정오. 잠금 시 answer·note·solution이 빠진다. */
export interface DiagnosisBlockReview {
  slots: {
    slot_id: string;
    placed: string | null;
    correct: boolean;
    answer?: string;
    note?: string;
  }[];
  solution: string | null;                      // 완성 코드(= 정답) — 잠금 시 null
  static_output: string | null;
}

export interface DiagnosisReviewItem {          // 문항별 리뷰 — 해설 최초 노출 지점
  item_id: string;
  item_type: DiagnosticItemType;
  answer_format: AnswerFormat;
  stem_md: string;
  correct: boolean;
  block_review: DiagnosisBlockReview | null;    // 블록 배치 문항일 때만
  /** 오답이면 "왜 아닌지". 잠금(locked) 시 오답 문항은 explanation_md가 없다(서버 리댁션). */
  chosen_option: { id: string; body_md: string; explanation_md?: string };
  /** 잠금 시 오답 문항에서는 통째로 없다(서버 리댁션 — api-spec §8.7.4). */
  correct_option?: { id: string; body_md: string };
  explanation_md?: string;                      // 종합 해설(잠금 시 오답 문항은 부재)
  gap_tag: string | null;                       // 오답 문항의 뱅크 gap_tag 문안(부재 시 concept_tags[0] 폴백), 정답이면 null
  recommended_lesson: { lesson_id: string; title: string } | null;  // 학습 가능한 레슨만(draft 스텁 제외 — 없으면 null)
}

/** 과목별 점수(F-DIAG-002) — 출제된 과목만, 레지스트리 순서. */
export interface DiagnosisSubjectScore {
  subject: DiagnosisSubjectKey;
  label: string;
  correct: number;
  total: number;
  pct: number;
}

/** 강점·약점 그룹(F-DIAG-002) — 레슨(장) 단위 묶음, 라벨은 서버 제공. */
export interface DiagnosisGroupScore {
  key: string;                                  // 레슨 id 또는 개념 그룹 키
  label: string;
  subject: DiagnosisSubjectKey;
  correct: number;
  total: number;
  pct: number;
}

/** 추천 학습 로드맵 단계(F-DIAG-002) — 규칙 기반 산출(LLM 호출 없음). */
export interface DiagnosisRoadmapStep {
  step: number;                                 // 1부터
  lesson_id: string | null;                     // null = 학습 콘텐츠 미저작(프론트 /curriculum 폴백)
  title: string;
  track: string | null;
  subject: DiagnosisSubjectKey;
  level: string | null;
  wrong_count: number;
  gap_tags: string[];
  reason: string;                               // "오답 2개가 이 장의 개념에서 나왔습니다 — …"
}

export interface DiagnosisResult {              // GET …/result = POST …/responses 응답 = claim 응답
  readiness_pct: number;                        // round(100*정답/전체) 균등 가중(영역 가중치는 열린 결정 — 명세 §17)
  areas: DiagnosisAreaScore[];                  // 항상 6원소
  review: DiagnosisReviewItem[];
  recommended_start: { lesson_id: string; title: string; track: string; level: string } | null;
                                                // 로드맵 1단계의 레슨. 잠금 시 null(리댁션).
  claimed: boolean;                             // user 귀속 여부(가입 유도 UI 분기)
  completed_at: string;
  /* ---- F-DIAG-002 확장(api-spec §8.7.3) ---- */
  scope: DiagnosisScope;
  scope_label: string;
  item_count: number;
  subjects: DiagnosisSubjectScore[];
  strengths: DiagnosisGroupScore[];             // pct ≥ 70 & total ≥ 2, 내림차순 최대 4
  weaknesses: DiagnosisGroupScore[];            // pct < 70, 오름차순 최대 5
  roadmap: DiagnosisRoadmapStep[];              // 잠금 시 [] (리댁션)
  locked: boolean;                              // 비귀속 세션 = true → 오답 해설·로드맵 모자이크
  locked_fields: string[];
  locked_counts: { explanations: number; roadmap_steps: number };  // 모자이크 자리 수
}

/** GET /me/diagnoses 원소 — 계정별 진단 이력(F-DIAG-002). */
export interface DiagnosisHistoryEntry {
  session_id: string;
  scope: DiagnosisScope;
  scope_label: string;
  item_count: number;
  readiness_pct: number;
  weakest_subject: { subject: DiagnosisSubjectKey; label: string; pct: number } | null;
  completed_at: string;
}

/** 진단 문항 관리(검수 콘솔) — GET /admin/diagnostics/items 원소.
    비리댁션: 학습자 세션과 달리 correct·explanation_md를 포함한다(관리 역할 전용). */
export interface AdminDiagnosticItem {
  id: string;                                   // diagnostic_items.id(UUID)
  item_key: string;                             // assessment.v1 items[].id — 상태 전이 경로 키
  item_type: DiagnosticItemType;
  difficulty: Difficulty;
  status: ContentStatus;                        // draft → in_review → approved → published
  usage: string[];                              // 예: ["diagnostic"]
  concept_tags: string[];
  gap_tag: string | null;
  binds_lesson: string | null;
  bound_section: string | null;                 // lesson_quiz — concept.json sections[].id
  stem_md: string;                              // markdown+KaTeX $..$
  stimulus: { code: string; language: string; intentional_error?: boolean } | null;
  answer_format: AnswerFormat;
  options: { id: string; body_md: string; correct: boolean; explanation_md: string }[];
  explanation_md: string;                       // 종합 해설
  hint_md: string | null;                       // 있을 때만 모달에 힌트 버튼
  viz_ref: string | null;                       // 섹션 시각자료 재사용(viz.v1 items[].id)
  content_version: number;
  updated_at: string;
}

/* ---------- 섹션 점검 문제(레슨 퀴즈) — F-QUIZ-001
   계약: _workspace/contracts/decision-section-quiz.md §5.
   진단과 달리 리댁션하지 않는다 — "문항마다 즉시 정답 공개"가 확정 사양이라
   클라이언트가 결정론으로 그대로 판정한다(제출 왕복 없음). */

export interface QuizOption {
  id: string;
  body_md: string;
  correct: boolean;
  explanation_md: string | null;                // 오답은 필수(시드 게이트 18), 정답은 근거
}

export interface QuizItem {
  item_key: string;
  item_type: DiagnosticItemType;
  difficulty: Difficulty;
  answer_format: AnswerFormat;
  concept_tags: string[];
  stem_md: string;
  stimulus: { code: string; language: string; intentional_error?: boolean } | null;
  options: QuizOption[];
  /**
   * `answer_format === "block_placement"`일 때만 존재(assessment.v1 §10).
   * 실습 셀의 `full_solution`·`slots`·`block_split`·`distractors`를 그대로 재사용하므로
   * 배치·채점 경로도 실습(`lib/cell.ts`)과 같은 것을 쓴다 — 두 벌로 만들면 판정이 갈린다.
   */
  block_placement: QuizBlockPlacement | null;
  explanation_md: string | null;                // 종합 해설
  hint_md: string | null;
  viz_ref: string | null;
}

/** 문항용 블록 배치 — notebook.v1 변형의 부분집합. */
export interface QuizBlockPlacement {
  full_solution: string;
  slots: Slot[];
  block_split: BlockSplit;
  distractors?: string[];
  /**
   * [additive] 정답 코드를 실제로 실행한 출력. 채점 후 정답 코드 아래에 함께 보여 준다.
   * 실습(study→problem)이 하던 "빈칸을 채우면 실행 결과가 열린다"를 점검 문제가 흡수하기
   * 위한 필드다. 코드가 단독 실행되지 않아 출력을 확정할 수 없으면 비워 둔다 —
   * 실행하지 않은 값을 지어내 붙이면 학습자가 틀린 결과를 외운다.
   */
  static_output?: string;
}

/** GET /lessons/{id}/quiz — 발행분만. 문항 없는 섹션은 키 자체가 없다. */
export interface LessonQuiz {
  schema_version: "lesson-quiz.v1";
  lesson_id: string;
  sections: Record<string, QuizItem[]>;
  /** 비로그인이라 잠긴 절의 문항이 빠졌다(2026-08-06) — "아직 없는 절"과 구분한다. */
  locked?: boolean;
}

export type FunnelEventType =                   // POST /events — 명세 §9 퍼널 지표 8종
  | "diag_start" | "diag_complete" | "signup" | "recommended_chapter_start"
  | "roadmap_visit" | "chapter_complete" | "pro_cta_click" | "payment";

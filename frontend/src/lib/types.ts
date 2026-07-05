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
  prerequisites: string[]; // "{track}.{slug}" or same-track "{slug}"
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
  sub_topics?: { title: string; summary: string }[];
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

export interface LessonMetadata {
  track: TrackId;
  level: string;
  title: string;
  slug: string;
  prerequisites: string[];
  tags: string[];
  is_model_lesson: boolean;
  content_version: number;
  status: ContentStatus;
}

export interface Lesson {
  schema_version: string;
  lesson_id: string; // "{track}.{slug}"
  metadata: LessonMetadata;
  manifest: Record<string, string>;
}

/* ---------- concept.json (§3) ---------- */

export type Depth = "easy" | "master";

export interface ConceptDepthBody {
  body_md: string;
  katex?: boolean;
  citations?: string[];
  media?: string[];
}

export interface ConceptSection {
  id: string;
  title: string;
  depth: Record<Depth, ConceptDepthBody>;
  binds_cells?: string[];
}

export interface ConceptDoc {
  schema_version: string;
  sections: ConceptSection[];
}

/* ---------- notebook.json (§4) ---------- */

export type Difficulty = "easy" | "medium" | "hard";
export type Framework = "numpy" | "pytorch" | "tensorflow";

export interface Slot {
  id: string;
  answer: string;
}

export interface BlockSplit {
  blocks: string[];
}

export interface CellVariant {
  full_solution: string;
  slots: Slot[];
  block_split: BlockSplit;
  distractors?: string[]; // medium only
  static_output: string;
  reveal_on_complete: boolean;
  hints?: string[];
}

export interface FrameworkVariants {
  variants: Record<Difficulty, CellVariant>;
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
  frameworks: Record<Framework, FrameworkVariants>;
}

export type NotebookCell = MarkdownCell | CodeCell;

export interface Notebook {
  schema_version: string;
  cells: NotebookCell[];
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

/* ---------- news.json (marketing / AI news feed) ---------- */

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

/* ---------- verify API (mirrors future POST /notebooks/{id}/cells/{cid}/verify) ---------- */

export type OutputType = "stream" | "table" | "chart" | "error";

export interface VerifyRequest {
  notebook_id: string;
  cell_id: string;
  framework: Framework;
  difficulty: Difficulty;
  /** ordered block values placed by the learner, one per drop position */
  placements: string[];
}

export interface SlotResult {
  slot_id: string;
  placed: string | null;
  correct: boolean;
}

export interface VerifyOutput {
  type: OutputType;
  text: string;
}

export interface BlockVerifyResponse {
  cell_id: string;
  difficulty: Difficulty;
  framework: Framework;
  correct: boolean;
  slot_results: SlotResult[];
  outputs: VerifyOutput[];
  reveal_on_complete: boolean;
  meta: {
    deterministic: true;
    llm_cost_usd: 0;
  };
}

/* ---------- progress (GET/PUT /me/progress — shared-types.md) ---------- */

export interface ProgressDoc {
  /** lesson_id[] */
  completed_lessons: string[];
  /** key = "{lesson_id}::{cell_id}" */
  cell_states: Record<
    string,
    { framework: Framework; difficulty: Difficulty; correct_at: string }
  >;
}

export interface ProgressUpdate {
  lesson_id: string;
  cell_id: string;
  framework: Framework;
  difficulty: Difficulty;
  correct: true;
}

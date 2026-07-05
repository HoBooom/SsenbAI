/**
 * THE single data entry point. Components import ONLY from here.
 *
 * Data-source switch (lib/config.ts): NEXT_PUBLIC_DATA_SOURCE
 *   "mock" (default) — local fixtures from src/content/ + lib/verify (kept as-is).
 *   "api"            — Core API (api-spec.md):
 *     getCurriculum()  -> GET  /curriculum
 *     getLesson(id)    -> GET  /lessons/{id}                 (404 → null)
 *     getConcept(id)   -> GET  /lessons/{id}/concept         (404 → null)
 *     getNotebook(id)  -> GET  /lessons/{id}/notebook        (404 → null)
 *     getApplied(id)   -> GET  /lessons/{id}/applied         (404 → null)
 *     getNews()        -> GET  /news
 *     verifyCell(req)  -> POST /notebooks/{id}/cells/{cid}/validate  (🔒 Bearer)
 *     getProgress()    -> GET  /me/progress                  (🔒; 미로그인/오류 → 빈 문서)
 *     putProgress(u)   -> PUT  /me/progress                  (🔒; 실패는 조용히 무시)
 *
 * Function signatures and return types are identical in both modes.
 * Content GETs are server-component-safe (absolute base URL, no auth);
 * verifyCell/getProgress/putProgress are client-only (localStorage token).
 * API responses are shape-checked at the boundary (no blind `as T` casting).
 */
import type {
  AppliedDoc,
  BlockVerifyResponse,
  CodeCell,
  ConceptDoc,
  Curriculum,
  Lesson,
  NewsDoc,
  Notebook,
  ProgressDoc,
  ProgressUpdate,
  VerifyRequest,
} from "./types";
import { verifyPlacement } from "./verify";
import { API_BASE_URL, DATA_SOURCE } from "./config";
import { authFetch, getAccessToken } from "./auth";

import curriculumJson from "@/content/curriculum.json";
import newsJson from "@/content/news.json";
import cnnLesson from "@/content/cv/image-classifier-cnn/lesson.json";
import cnnConcept from "@/content/cv/image-classifier-cnn/concept.json";
import cnnNotebook from "@/content/cv/image-classifier-cnn/notebook.json";
import cnnApplied from "@/content/cv/image-classifier-cnn/applied.json";
import mathDataRepLesson from "@/content/math/data-representation/lesson.json";
import mathDataRepConcept from "@/content/math/data-representation/concept.json";
import mathLinAlgLesson from "@/content/math/linear-algebra-numerics/lesson.json";
import mathLinAlgConcept from "@/content/math/linear-algebra-numerics/concept.json";
import mathDiffLesson from "@/content/math/functions-and-differentiation/lesson.json";
import mathDiffConcept from "@/content/math/functions-and-differentiation/concept.json";
import mathOptLesson from "@/content/math/optimization/lesson.json";
import mathOptConcept from "@/content/math/optimization/concept.json";

const IS_API = DATA_SOURCE === "api";

/* ---------------------------------------------------------------- fetch */

const JSON_HEADERS = { "content-type": "application/json" };

/** Parses the api-spec error envelope `{error:{code,message}}` into an Error. */
async function readError(res: Response): Promise<Error> {
  let msg = `HTTP ${res.status}`;
  try {
    const data: unknown = await res.json();
    const err = (data as { error?: { code?: string; message?: string } })?.error;
    if (err?.code) msg = `${err.code}: ${err.message ?? ""}`.trim();
  } catch {
    /* non-JSON error body */
  }
  return new Error(msg);
}

function isObj(d: unknown): d is Record<string, unknown> {
  return typeof d === "object" && d !== null;
}

/**
 * GET a content document from the Core API. 404 → null; other errors throw.
 * `check` validates the actual response shape at the boundary (경계면 검증) —
 * a mismatch fails loudly instead of leaking a wrong shape into components.
 */
async function getDoc<T>(
  path: string,
  what: string,
  check: (d: unknown) => boolean
): Promise<T | null> {
  // 발행 콘텐츠는 content_version 갱신 전까지 불변 → 60초 재검증 캐시로 페이지 간
  // 이동을 즉시 응답으로 만든다(Link prefetch도 이 캐시를 활용). 진도/검증 등
  // 사용자별 호출은 이 헬퍼를 쓰지 않는다.
  const res = await fetch(`${API_BASE_URL}${path}`, { next: { revalidate: 60 } });
  if (res.status === 404) return null;
  if (!res.ok) throw await readError(res);
  const data: unknown = await res.json();
  if (!check(data)) {
    throw new Error(`API 응답 shape 불일치: ${what} (GET ${path})`);
  }
  return data as T;
}

/* ------------------------------------------------------- mock fixtures */

/** Lessons that have authored content (others are curriculum stubs only). */
interface LessonBundle {
  lesson: Lesson;
  concept: ConceptDoc;
  /** null = 개념 전용 레슨(수학 트랙 등, content-schema §3) */
  notebook: Notebook | null;
  applied: AppliedDoc | null;
}

const BUNDLES: Record<string, LessonBundle> = {
  "cv.image-classifier-cnn": {
    lesson: cnnLesson as unknown as Lesson,
    concept: cnnConcept as unknown as ConceptDoc,
    notebook: cnnNotebook as unknown as Notebook,
    applied: cnnApplied as unknown as AppliedDoc,
  },
  // 수학 트랙 — 개념 전용 레슨(notebook 없음, content-schema §3). 발행 전(in_review).
  "math.data-representation": {
    lesson: mathDataRepLesson as unknown as Lesson,
    concept: mathDataRepConcept as unknown as ConceptDoc,
    notebook: null,
    applied: null,
  },
  "math.linear-algebra-numerics": {
    lesson: mathLinAlgLesson as unknown as Lesson,
    concept: mathLinAlgConcept as unknown as ConceptDoc,
    notebook: null,
    applied: null,
  },
  "math.functions-and-differentiation": {
    lesson: mathDiffLesson as unknown as Lesson,
    concept: mathDiffConcept as unknown as ConceptDoc,
    notebook: null,
    applied: null,
  },
  "math.optimization": {
    lesson: mathOptLesson as unknown as Lesson,
    concept: mathOptConcept as unknown as ConceptDoc,
    notebook: null,
    applied: null,
  },
};

/**
 * Mock learner progress for prerequisite locking (mock mode only — api mode
 * uses GET /me/progress via getProgress()). Chosen so the reference lesson is
 * unlocked and a few downstream lessons remain locked (gating UI demo).
 */
export const MOCK_COMPLETED: ReadonlySet<string> = new Set([
  "ml.python-numpy-foundations",
  "ml.tensors-autograd",
  "ml.linear-regression",
  "ml.logistic-regression",
  "ml.mlp-from-scratch",
  "ml.training-loop-optimization",
  "cv.image-tensors-basics",
  "cv.cnn-fundamentals",
  "nlp.text-preprocessing-tokenization",
]);

/** Lessons that have authored content and are therefore openable. */
export function hasContent(lessonId: string): boolean {
  return lessonId in BUNDLES;
}

/* --------------------------------------------------- content documents */

export async function getCurriculum(): Promise<Curriculum> {
  if (IS_API) {
    const doc = await getDoc<Curriculum>(
      "/curriculum",
      "curriculum.v1",
      (d) => isObj(d) && Array.isArray(d.tracks)
    );
    if (!doc) throw new Error("GET /curriculum returned 404");
    return doc;
  }
  return curriculumJson as unknown as Curriculum;
}

/** GET /news — AI news feed (marketing/reference). */
export async function getNews(): Promise<NewsDoc> {
  if (IS_API) {
    const doc = await getDoc<NewsDoc>(
      "/news",
      "news",
      (d) => isObj(d) && Array.isArray(d.items)
    );
    if (!doc) throw new Error("GET /news returned 404");
    return doc;
  }
  return newsJson as unknown as NewsDoc;
}

export async function getLesson(lessonId: string): Promise<Lesson | null> {
  if (IS_API) {
    return getDoc<Lesson>(
      `/lessons/${encodeURIComponent(lessonId)}`,
      "lesson.v1",
      (d) => isObj(d) && typeof d.lesson_id === "string" && isObj(d.metadata)
    );
  }
  return BUNDLES[lessonId]?.lesson ?? null;
}

export async function getConcept(lessonId: string): Promise<ConceptDoc | null> {
  if (IS_API) {
    return getDoc<ConceptDoc>(
      `/lessons/${encodeURIComponent(lessonId)}/concept`,
      "concept.v1",
      (d) => isObj(d) && Array.isArray(d.sections)
    );
  }
  return BUNDLES[lessonId]?.concept ?? null;
}

export async function getNotebook(lessonId: string): Promise<Notebook | null> {
  if (IS_API) {
    return getDoc<Notebook>(
      `/lessons/${encodeURIComponent(lessonId)}/notebook`,
      "notebook.v1",
      (d) => isObj(d) && Array.isArray(d.cells)
    );
  }
  return BUNDLES[lessonId]?.notebook ?? null;
}

export async function getApplied(lessonId: string): Promise<AppliedDoc | null> {
  if (IS_API) {
    return getDoc<AppliedDoc>(
      `/lessons/${encodeURIComponent(lessonId)}/applied`,
      "applied.v1",
      (d) => isObj(d) && isObj(d.applied_example)
    );
  }
  return BUNDLES[lessonId]?.applied ?? null;
}

/* -------------------------------------------------------------- verify */

function isVerifyResponse(d: unknown): d is BlockVerifyResponse {
  return (
    isObj(d) &&
    typeof d.cell_id === "string" &&
    typeof d.correct === "boolean" &&
    Array.isArray(d.slot_results) &&
    Array.isArray(d.outputs) &&
    typeof d.reveal_on_complete === "boolean" &&
    isObj(d.meta)
  );
}

/**
 * Deterministic block verification (slot matching, no execution/LLM).
 * api mode: POST /notebooks/{id}/cells/{cid}/validate (🔒 client-only).
 * mock mode: local verifyPlacement — same BlockVerifyResponse contract.
 */
export async function verifyCell(
  req: VerifyRequest
): Promise<BlockVerifyResponse> {
  if (IS_API) {
    const path = `/notebooks/${encodeURIComponent(req.notebook_id)}/cells/${encodeURIComponent(req.cell_id)}/validate`;
    const res = await authFetch(`${API_BASE_URL}${path}`, {
      method: "POST",
      headers: JSON_HEADERS,
      body: JSON.stringify(req),
    });
    if (!res.ok) throw await readError(res);
    const data: unknown = await res.json();
    if (!isVerifyResponse(data)) {
      throw new Error(`API 응답 shape 불일치: BlockVerifyResponse (POST ${path})`);
    }
    return data;
  }

  const bundle = BUNDLES[req.notebook_id];
  if (!bundle?.notebook) throw new Error(`unknown notebook: ${req.notebook_id}`);

  const cell = bundle.notebook.cells.find(
    (c) => c.id === req.cell_id && c.type === "code"
  ) as CodeCell | undefined;
  if (!cell) throw new Error(`unknown code cell: ${req.cell_id}`);

  const variant = cell.frameworks[req.framework].variants[req.difficulty];

  return verifyPlacement({
    cellId: req.cell_id,
    difficulty: req.difficulty,
    framework: req.framework,
    variant,
    intentionalError: cell.intentional_error,
    placements: req.placements,
  });
}

/* ------------------------------------------------------------ progress */

function emptyProgress(): ProgressDoc {
  return { completed_lessons: [], cell_states: {} };
}

function isProgressDoc(d: unknown): d is ProgressDoc {
  return isObj(d) && Array.isArray(d.completed_lessons) && isObj(d.cell_states);
}

/**
 * GET /me/progress (🔒). Never throws: 비로그인/서버 렌더/오류는 모두 빈
 * 진도 문서로 강등된다(잠금 UI는 "완료 없음"으로 동작).
 * mock mode: MOCK_COMPLETED를 ProgressDoc 형태로 변환해 반환.
 */
export async function getProgress(): Promise<ProgressDoc> {
  if (!IS_API) {
    return { completed_lessons: [...MOCK_COMPLETED], cell_states: {} };
  }
  if (!getAccessToken()) return emptyProgress();
  try {
    const res = await authFetch(`${API_BASE_URL}/me/progress`);
    if (!res.ok) return emptyProgress();
    const data: unknown = await res.json();
    if (!isProgressDoc(data)) return emptyProgress();
    return data;
  } catch {
    return emptyProgress();
  }
}

/**
 * PUT /me/progress (🔒, 멱등 upsert). api 모드에서만 동작하며 실패는 조용히
 * 무시한다(학습 흐름을 막지 않음). mock 모드/비로그인 → no-op.
 */
export async function putProgress(update: ProgressUpdate): Promise<void> {
  if (!IS_API || !getAccessToken()) return;
  try {
    await authFetch(`${API_BASE_URL}/me/progress`, {
      method: "PUT",
      headers: JSON_HEADERS,
      body: JSON.stringify(update),
    });
  } catch {
    /* silent — progress sync is best-effort */
  }
}

/**
 * THE single data entry point. Components import ONLY from here.
 *
 * Today these functions return local fixtures from src/content/. Their
 * signatures and return shapes equal the future REST API, so the backend
 * swap is a one-layer change (replace bodies with `fetch`, keep types).
 *
 * Future mapping:
 *   getCurriculum() -> GET /curriculum
 *   getLesson(id)   -> GET /lessons/{id}
 *   getConcept(id)  -> GET /lessons/{id}/concept
 *   getNotebook(id) -> GET /lessons/{id}/notebook
 *   getApplied(id)  -> GET /lessons/{id}/applied
 *   verifyCell(req) -> POST /notebooks/{id}/cells/{cid}/verify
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
  VerifyRequest,
} from "./types";
import { verifyPlacement } from "./verify";

import curriculumJson from "@/content/curriculum.json";
import newsJson from "@/content/news.json";
import cnnLesson from "@/content/cv/image-classifier-cnn/lesson.json";
import cnnConcept from "@/content/cv/image-classifier-cnn/concept.json";
import cnnNotebook from "@/content/cv/image-classifier-cnn/notebook.json";
import cnnApplied from "@/content/cv/image-classifier-cnn/applied.json";

/** Lessons that have authored content (others are curriculum stubs only). */
interface LessonBundle {
  lesson: Lesson;
  concept: ConceptDoc;
  notebook: Notebook;
  applied: AppliedDoc | null;
}

const BUNDLES: Record<string, LessonBundle> = {
  "cv.image-classifier-cnn": {
    lesson: cnnLesson as unknown as Lesson,
    concept: cnnConcept as unknown as ConceptDoc,
    notebook: cnnNotebook as unknown as Notebook,
    applied: cnnApplied as unknown as AppliedDoc,
  },
};

/**
 * Mock learner progress for prerequisite locking. In production this comes
 * from GET /me/progress. Chosen so the reference lesson is unlocked and a few
 * downstream lessons remain locked (to demonstrate the gating UI).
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

export async function getCurriculum(): Promise<Curriculum> {
  return curriculumJson as unknown as Curriculum;
}

/** GET /news — AI news feed (marketing/reference). */
export async function getNews(): Promise<NewsDoc> {
  return newsJson as unknown as NewsDoc;
}

export async function getLesson(lessonId: string): Promise<Lesson | null> {
  return BUNDLES[lessonId]?.lesson ?? null;
}

export async function getConcept(lessonId: string): Promise<ConceptDoc | null> {
  return BUNDLES[lessonId]?.concept ?? null;
}

export async function getNotebook(lessonId: string): Promise<Notebook | null> {
  return BUNDLES[lessonId]?.notebook ?? null;
}

export async function getApplied(lessonId: string): Promise<AppliedDoc | null> {
  return BUNDLES[lessonId]?.applied ?? null;
}

/**
 * Deterministic block verification. Synchronous semantics (no execution,
 * no LLM) — mirrors the MVP synchronous verify endpoint.
 */
export async function verifyCell(
  req: VerifyRequest
): Promise<BlockVerifyResponse> {
  const bundle = BUNDLES[req.notebook_id];
  if (!bundle) throw new Error(`unknown notebook: ${req.notebook_id}`);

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

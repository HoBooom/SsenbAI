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
 *     getPapers(query) -> GET  /papers
 *     verifyCell(req)  -> POST /notebooks/{id}/cells/{cid}/validate  (🔒 Bearer)
 *     getProgress()    -> GET  /me/progress                  (🔒; 미로그인/오류 → 빈 문서)
 *     putProgress(u)   -> PUT  /me/progress                  (🔒; 실패는 조용히 무시)
 *
 * Function signatures and return types are identical in both modes.
 * Content GETs are server-component-safe (absolute base URL, no auth);
 * verifyCell/getProgress/putProgress are client-only (localStorage token).
 * 그래서 서버 렌더가 받는 콘텐츠는 **언제나 비로그인 응답**이다. 비로그인 열람
 * 게이트(2026-08-05) 이후로는 그것만으로 부족해, 클라이언트가 자기 토큰으로 다시
 * 받는 보정 경로를 둔다 — refetchLessonDocsAuthed / getLessonQuizAuthed.
 * API responses are shape-checked at the boundary (no blind `as T` casting).
 */
import type {
  AdminDiagnosticItem,
  AppliedDoc,
  BlockVerifyResponse,
  CodeCell,
  ConceptDoc,
  ConceptEditResponse,
  ContentStatus,
  Curriculum,
  DiagnosisAnswer,
  DiagnosisHistoryEntry,
  DiagnosisLength,
  DiagnosisResult,
  DiagnosisScope,
  DiagnosisSession,
  DiagnosisSubjectsResponse,
  DiagnosticItemType,
  Difficulty,
  FunnelEventType,
  Lesson,
  LessonQuiz,
  NewsDocV2,
  NewsItemV2,
  Notebook,
  NotebookEditResponse,
  PaperAlternateLink,
  PaperIdentifiers,
  PaperPrimaryPublication,
  PaperRankingBasis,
  PaperTrendItem,
  PaperTrendQuery,
  PaperTrendResponse,
  ProgressDoc,
  ProgressUpdate,
  QuizItem,
  SectionProgressUpdate,
  SectionQuizUpdate,
  VerifyRequest,
  VizBundle,
  VizIndexDoc,
} from "./types";
import { verifyPlacement } from "./verify";
import { resolveVariant } from "./cell";
import { API_BASE_URL, DATA_SOURCE } from "./config";
import { authFetch, getAccessToken, getStoredUser } from "./auth";

import { LESSON_QUIZZES } from "@/content/lesson-quizzes";
import curriculumJson from "@/content/curriculum.json";
import newsJson from "@/content/news.json";
import papersJson from "@/content/papers.json";
import cnnLesson from "@/content/cv/image-classifier-cnn/lesson.json";
import cnnConcept from "@/content/cv/image-classifier-cnn/concept.json";
import cnnNotebook from "@/content/cv/image-classifier-cnn/notebook.json";
import cnnApplied from "@/content/cv/image-classifier-cnn/applied.json";
import cnnViz from "@/content/cv/image-classifier-cnn/visualizations/index.json";
import { VIZ_ASSETS as cnnVizAssets } from "@/content/cv/image-classifier-cnn/visualizations/assets";
import mathDataRepLesson from "@/content/math/data-representation/lesson.json";
import mathDataRepConcept from "@/content/math/data-representation/concept.json";
import mathDataRepViz from "@/content/math/data-representation/visualizations/index.json";
import { VIZ_ASSETS as mathDataRepVizAssets } from "@/content/math/data-representation/visualizations/assets";
import mathLinAlgLesson from "@/content/math/linear-algebra-numerics/lesson.json";
import mathLinAlgConcept from "@/content/math/linear-algebra-numerics/concept.json";
import mathLinAlgViz from "@/content/math/linear-algebra-numerics/visualizations/index.json";
import { VIZ_ASSETS as mathLinAlgVizAssets } from "@/content/math/linear-algebra-numerics/visualizations/assets";
import mathDiffLesson from "@/content/math/functions-and-differentiation/lesson.json";
import mathDiffConcept from "@/content/math/functions-and-differentiation/concept.json";
import mathDiffViz from "@/content/math/functions-and-differentiation/visualizations/index.json";
import { VIZ_ASSETS as mathDiffVizAssets } from "@/content/math/functions-and-differentiation/visualizations/assets";
import mathOptLesson from "@/content/math/optimization/lesson.json";
import mathOptConcept from "@/content/math/optimization/concept.json";
import mathOptViz from "@/content/math/optimization/visualizations/index.json";
import { VIZ_ASSETS as mathOptVizAssets } from "@/content/math/optimization/visualizations/assets";
import mathProbLesson from "@/content/math/probability-statistics/lesson.json";
import mathProbConcept from "@/content/math/probability-statistics/concept.json";
import mathProbViz from "@/content/math/probability-statistics/visualizations/index.json";
import { VIZ_ASSETS as mathProbVizAssets } from "@/content/math/probability-statistics/visualizations/assets";
import mathInfoLossLesson from "@/content/math/information-theory-loss/lesson.json";
import mathInfoLossConcept from "@/content/math/information-theory-loss/concept.json";
import mathInfoLossViz from "@/content/math/information-theory-loss/visualizations/index.json";
import { VIZ_ASSETS as mathInfoLossVizAssets } from "@/content/math/information-theory-loss/visualizations/assets";
import mathLinalgDimLesson from "@/content/math/advanced-linalg-dimreduction/lesson.json";
import mathLinalgDimConcept from "@/content/math/advanced-linalg-dimreduction/concept.json";
import mathLinalgDimViz from "@/content/math/advanced-linalg-dimreduction/visualizations/index.json";
import { VIZ_ASSETS as mathLinalgDimVizAssets } from "@/content/math/advanced-linalg-dimreduction/visualizations/assets";
import mathTransformerLesson from "@/content/math/transformer-math/lesson.json";
import mathTransformerConcept from "@/content/math/transformer-math/concept.json";
import mathTransformerViz from "@/content/math/transformer-math/visualizations/index.json";
import { VIZ_ASSETS as mathTransformerVizAssets } from "@/content/math/transformer-math/visualizations/assets";
import mathGenAiLesson from "@/content/math/generative-ai-math/lesson.json";
import mathGenAiConcept from "@/content/math/generative-ai-math/concept.json";
import mathGenAiViz from "@/content/math/generative-ai-math/visualizations/index.json";
import { VIZ_ASSETS as mathGenAiVizAssets } from "@/content/math/generative-ai-math/visualizations/assets";
import mathRlLesson from "@/content/math/rl-preference-optimization/lesson.json";
import mathRlConcept from "@/content/math/rl-preference-optimization/concept.json";
import mathRlViz from "@/content/math/rl-preference-optimization/visualizations/index.json";
import { VIZ_ASSETS as mathRlVizAssets } from "@/content/math/rl-preference-optimization/visualizations/assets";
import mathGeneralizationLesson from "@/content/math/generalization-high-dim/lesson.json";
import mathGeneralizationConcept from "@/content/math/generalization-high-dim/concept.json";
import mathGeneralizationViz from "@/content/math/generalization-high-dim/visualizations/index.json";
import { VIZ_ASSETS as mathGeneralizationVizAssets } from "@/content/math/generalization-high-dim/visualizations/assets";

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

/**
 * Structured api-spec error `{error:{code,message,detail?}}` — carries the
 * machine code + detail so callers (인라인 편집기) can branch on EDIT_CONFLICT /
 * EDIT_FORBIDDEN_STATUS / CONCEPT_INVALID and show a precise message.
 */
export class ApiError extends Error {
  readonly status: number;
  readonly code: string;
  readonly detail: unknown;
  constructor(status: number, code: string, message: string, detail: unknown) {
    super(message || code || `HTTP ${status}`);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
    this.detail = detail;
  }
}

async function readApiError(res: Response): Promise<ApiError> {
  let code = "";
  let message = "";
  let detail: unknown = undefined;
  try {
    const data: unknown = await res.json();
    const err = (data as {
      error?: { code?: string; message?: string; detail?: unknown };
    })?.error;
    if (err) {
      code = err.code ?? "";
      message = err.message ?? "";
      detail = err.detail;
    }
  } catch {
    /* non-JSON error body */
  }
  return new ApiError(res.status, code, message, detail);
}

function isObj(d: unknown): d is Record<string, unknown> {
  return typeof d === "object" && d !== null;
}

function hasExactKeys(d: Record<string, unknown>, keys: readonly string[]): boolean {
  const actual = Object.keys(d);
  return actual.length === keys.length && keys.every((key) => Object.hasOwn(d, key));
}

function isNonEmptyString(d: unknown): d is string {
  return typeof d === "string" && d.trim().length > 0;
}

function isIsoDate(d: unknown): d is string {
  if (typeof d !== "string" || !/^\d{4}-\d{2}-\d{2}$/.test(d)) return false;
  const parsed = new Date(`${d}T00:00:00Z`);
  return !Number.isNaN(parsed.getTime()) && parsed.toISOString().slice(0, 10) === d;
}

function isIsoDateTime(d: unknown): d is string {
  return (
    typeof d === "string" &&
    /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$/.test(d) &&
    !Number.isNaN(Date.parse(d))
  );
}

function isHttpsUrl(d: unknown): d is string {
  if (typeof d !== "string") return false;
  try {
    return new URL(d).protocol === "https:";
  } catch {
    return false;
  }
}

const NEWS_ITEM_KEYS = [
  "id",
  "week_start",
  "rank",
  "tags",
  "title",
  "tldr",
  "source_name",
  "original_url",
  "source_published_at",
] as const;

function isNewsItemV2(d: unknown): d is NewsItemV2 {
  if (!isObj(d) || !hasExactKeys(d, NEWS_ITEM_KEYS)) return false;
  if (!isIsoDate(d.week_start) || !isIsoDate(d.source_published_at)) return false;

  const weekStart = Date.parse(`${d.week_start}T00:00:00Z`);
  const publishedAt = Date.parse(`${d.source_published_at}T00:00:00Z`);
  if (new Date(weekStart).getUTCDay() !== 1) return false;
  if (publishedAt < weekStart || publishedAt > weekStart + 6 * 86_400_000) return false;

  return (
    isNonEmptyString(d.id) &&
    Number.isInteger(d.rank) &&
    Number(d.rank) >= 1 &&
    Number(d.rank) <= 10 &&
    Array.isArray(d.tags) &&
    d.tags.length >= 1 &&
    d.tags.length <= 4 &&
    d.tags.every(isNonEmptyString) &&
    new Set(d.tags).size === d.tags.length &&
    isNonEmptyString(d.title) &&
    Array.isArray(d.tldr) &&
    d.tldr.length >= 3 &&
    d.tldr.length <= 5 &&
    d.tldr.every(isNonEmptyString) &&
    isNonEmptyString(d.source_name) &&
    isHttpsUrl(d.original_url)
  );
}

function isNewsDocV2(d: unknown): d is NewsDocV2 {
  return (
    isObj(d) &&
    hasExactKeys(d, ["schema_version", "items"]) &&
    d.schema_version === "news.v2" &&
    Array.isArray(d.items) &&
    d.items.every(isNewsItemV2)
  );
}

function assertCompleteNewsWeeks(doc: NewsDocV2, source: string): NewsDocV2 {
  const ids = new Set<string>();
  const urls = new Set<string>();
  const weeks = new Map<string, NewsItemV2[]>();

  for (const item of doc.items) {
    if (ids.has(item.id)) throw new Error(`${source}: duplicate news id ${item.id}`);
    if (urls.has(item.original_url)) throw new Error(`${source}: duplicate news URL ${item.original_url}`);
    ids.add(item.id);
    urls.add(item.original_url);
    const week = weeks.get(item.week_start) ?? [];
    week.push(item);
    weeks.set(item.week_start, week);
  }

  for (const [weekStart, items] of weeks) {
    const ranks = new Set(items.map((item) => item.rank));
    if (items.length !== 10 || ranks.size !== 10) {
      throw new Error(`${source}: ${weekStart} must contain exactly ten unique ranks`);
    }
    for (let rank = 1; rank <= 10; rank += 1) {
      if (!ranks.has(rank)) throw new Error(`${source}: ${weekStart} is missing rank ${rank}`);
    }
  }

  return doc;
}

function isHttpsLandingUrl(d: unknown): d is string {
  if (!isHttpsUrl(d)) return false;
  const pathname = new URL(d).pathname.toLowerCase().replace(/\/+$/, "");
  return !pathname.endsWith(".pdf") && !`${pathname}/`.includes("/pdf/");
}

function isPaperMetadataUrl(d: unknown): boolean {
  if (!isHttpsUrl(d)) return false;
  return new Set([
    "api.openalex.org",
    "openalex.org",
    "api.crossref.org",
    "search.crossref.org",
  ]).has(new URL(d).hostname.toLowerCase());
}

function isNullableNonEmptyString(d: unknown): d is string | null {
  return d === null || isNonEmptyString(d);
}

function isNullableIsoDate(d: unknown): d is string | null {
  return d === null || isIsoDate(d);
}

function isNullableHttpsUrl(d: unknown): d is string | null {
  return d === null || isHttpsUrl(d);
}

function isScore(d: unknown): d is number {
  return typeof d === "number" && Number.isFinite(d) && d >= 0 && d <= 100;
}

const paperSourceProviders = new Set([
  "arxiv",
  "openalex",
  "crossref",
  "publisher",
  "manual",
  "other",
]);
const paperPublicationTypes = new Set(["journal", "conference", "preprint", "other"]);
const paperReviewStatuses = new Set(["peer_reviewed", "preprint", "unknown"]);
const paperAccessStatuses = new Set(["free", "open_access", "subscription", "unknown"]);
const paperLinkKinds = new Set([
  "arxiv",
  "publisher",
  "repository",
  "openalex",
  "crossref",
  "other",
]);

function isPaperRightsFields(d: Record<string, unknown>): boolean {
  const licenseCodeValid = isNullableNonEmptyString(d.license_code);
  const licenseUrlValid = isNullableHttpsUrl(d.license_url);
  const hasLicenseFact = d.license_code !== null || d.license_url !== null;
  const licenseCheckValid = hasLicenseFact
    ? isIsoDateTime(d.license_checked_at)
    : d.license_checked_at === null;
  return (
    typeof d.access_status === "string" &&
    paperAccessStatuses.has(d.access_status) &&
    licenseCodeValid &&
    licenseUrlValid &&
    licenseCheckValid
  );
}

function isPaperIdentifiers(d: unknown): d is PaperIdentifiers {
  if (!isObj(d)) return false;
  const doiValid =
    d.doi === null ||
    (isNonEmptyString(d.doi) &&
      d.doi === d.doi.trim() &&
      d.doi === d.doi.toLowerCase() &&
      !/^(?:doi:|https?:\/\/doi\.org\/)/i.test(d.doi) &&
      !d.doi.startsWith("10.48550/arxiv."));
  const openAlexValid =
    d.openalex_id === null ||
    (typeof d.openalex_id === "string" && /^W\d+$/.test(d.openalex_id));
  const canonicalArxiv =
    typeof d.arxiv_id === "string"
      ? d.arxiv_id
          .trim()
          .toLowerCase()
          .replace(/^https?:\/\/(?:www\.)?arxiv\.org\/(?:abs|pdf)\//, "")
          .replace(/^arxiv:\s*/, "")
          .replace(/\.pdf$/, "")
          .replace(/v\d+$/, "")
      : null;
  const arxivValid =
    d.arxiv_id === null ||
    (isNonEmptyString(d.arxiv_id) &&
      d.arxiv_id === canonicalArxiv);
  return (
    doiValid &&
    openAlexValid &&
    arxivValid
  );
}

function isPaperPrimaryPublication(d: unknown): d is PaperPrimaryPublication {
  if (!isObj(d) || !isPaperRightsFields(d)) return false;
  const publicationTypeValid =
    typeof d.publication_type === "string" && paperPublicationTypes.has(d.publication_type);
  const reviewStatusValid =
    typeof d.review_status === "string" && paperReviewStatuses.has(d.review_status);
  const sourceValid =
    typeof d.metadata_source === "string" && paperSourceProviders.has(d.metadata_source);
  if (!publicationTypeValid || !reviewStatusValid || !sourceValid) return false;
  if (
    !isNullableNonEmptyString(d.venue) ||
    !isNullableNonEmptyString(d.publisher) ||
    !isNullableIsoDate(d.publication_date) ||
    !isNullableNonEmptyString(d.doi) ||
    !isHttpsLandingUrl(d.landing_url) ||
    isPaperMetadataUrl(d.landing_url) ||
    (d.landing_url_kind !== "official" &&
      d.landing_url_kind !== "doi_resolver" &&
      d.landing_url_kind !== "arxiv") ||
    !isIsoDateTime(d.metadata_checked_at) ||
    !isNullableHttpsUrl(d.review_evidence_url)
  ) {
    return false;
  }

  const isPreprint = d.publication_type === "preprint";
  if (isPreprint !== (d.review_status === "preprint")) return false;
  if (isPreprint !== (d.landing_url_kind === "arxiv")) return false;
  if (
    d.review_status === "peer_reviewed" &&
    ((d.publication_type !== "journal" && d.publication_type !== "conference") ||
      d.review_evidence_url === null ||
      isPaperMetadataUrl(d.review_evidence_url))
  ) {
    return false;
  }
  return true;
}

function isPaperAlternateLink(d: unknown): d is PaperAlternateLink {
  if (!isObj(d) || !isPaperRightsFields(d)) return false;
  return (
    typeof d.kind === "string" &&
    paperLinkKinds.has(d.kind) &&
    isNonEmptyString(d.label) &&
    isHttpsLandingUrl(d.url)
  );
}

function isPaperRankingBasis(d: unknown): d is PaperRankingBasis {
  if (!isObj(d)) return false;
  const metricSources = new Set(["openalex", "crossref", "arxiv", "manual"]);
  return (
    Number.isInteger(d.citation_count) &&
    (d.citation_count as number) >= 0 &&
    typeof d.metrics_source === "string" &&
    metricSources.has(d.metrics_source) &&
    isIsoDateTime(d.citation_checked_at) &&
    isNonEmptyString(d.venue_tier) &&
    isScore(d.venue_score) &&
    isScore(d.influence_score) &&
    isScore(d.editorial_score) &&
    isScore(d.total_score) &&
    isNonEmptyString(d.policy_version) &&
    isNonEmptyString(d.rationale)
  );
}

function isPaperTrendItem(d: unknown): d is PaperTrendItem {
  if (!isObj(d)) return false;
  if ("source" in d || "venue" in d) return false;
  const identifiers = d.identifiers;
  const primary = d.primary_publication;
  const alternates = d.alternate_links;
  if (
    !isPaperIdentifiers(identifiers) ||
    !isPaperPrimaryPublication(primary) ||
    !Array.isArray(alternates) ||
    !alternates.every(isPaperAlternateLink)
  ) {
    return false;
  }
  if (
    !(
      isNonEmptyString(d.id) &&
      isNonEmptyString(d.title) &&
      isNonEmptyString(d.title_ko) &&
      Array.isArray(d.authors) &&
      d.authors.length > 0 &&
      d.authors.every(isNonEmptyString) &&
      isIsoDate(d.paper_published_at) &&
      typeof d.issue_key === "string" &&
      /^\d{4}-W\d{2}$/.test(d.issue_key) &&
      Number.isInteger(d.weekly_rank) &&
      (d.weekly_rank as number) >= 1 &&
      (d.weekly_rank as number) <= 5 &&
      isNonEmptyString(d.weekly_rationale) &&
      (d.period_rank === null ||
        (Number.isInteger(d.period_rank) && (d.period_rank as number) > 0)) &&
      (d.ranking_basis === null || isPaperRankingBasis(d.ranking_basis)) &&
      Array.isArray(d.tldr) &&
      d.tldr.length === 4 &&
      d.tldr.every(isNonEmptyString) &&
      isNullableNonEmptyString(d.related_lesson)
    )
  ) {
    return false;
  }

  const alternateUrls = alternates.map((link) => link.url);
  if (
    primary.doi !== identifiers.doi ||
    alternateUrls.includes(primary.landing_url) ||
    new Set(alternateUrls).size !== alternateUrls.length
  ) {
    return false;
  }
  if (primary.review_status === "preprint" && identifiers.arxiv_id === null) return false;
  if (primary.review_status === "peer_reviewed" && identifiers.arxiv_id !== null) {
    const expectedArxivUrl = `https://arxiv.org/abs/${identifiers.arxiv_id}`;
    if (
      !alternates.some(
        (link) =>
          link.kind === "arxiv" &&
          link.access_status === "free" &&
          link.url.replace(/\/$/, "") === expectedArxivUrl
      )
    ) {
      return false;
    }
  }
  return true;
}

/** `paper-trends.v2` wire contract + period-specific invariants. */
function isPaperTrendResponse(d: unknown): d is PaperTrendResponse {
  if (
    !isObj(d) ||
    d.schema_version !== "paper-trends.v2" ||
    (d.content_status !== "draft" &&
      d.content_status !== "in_review" &&
      d.content_status !== "approved" &&
      d.content_status !== "published") ||
    (d.period !== "week" && d.period !== "month" && d.period !== "year") ||
    !isNonEmptyString(d.period_key) ||
    !isObj(d.range) ||
    !isIsoDate(d.range.start) ||
    !isIsoDate(d.range.end) ||
    d.range.start > d.range.end ||
    !Array.isArray(d.items) ||
    !d.items.every(isPaperTrendItem) ||
    !Number.isInteger(d.total) ||
    (d.total as number) < d.items.length ||
    !Number.isInteger(d.page) ||
    (d.page as number) < 1 ||
    !Number.isInteger(d.page_size) ||
    (d.page_size as number) < 1 ||
    d.items.length > (d.page_size as number) ||
    !isIsoDateTime(d.updated_at)
  ) {
    return false;
  }

  const rangeStart = d.range.start;
  const rangeEnd = d.range.end;
  const paperItems = d.items;
  const ids = new Set(paperItems.map((item) => item.id));
  if (ids.size !== paperItems.length) return false;
  if (
    paperItems.some(
      (item) =>
        item.paper_published_at < rangeStart || item.paper_published_at > rangeEnd
    )
  ) {
    return false;
  }

  if (d.period === "week") {
    return (
      /^\d{4}-W\d{2}$/.test(d.period_key) &&
      d.ranking_version === null &&
      d.ranking_as_of === null &&
      d.page === 1 &&
      d.page_size === 5 &&
      d.total === 5 &&
      paperItems.length === 5 &&
      paperItems.every(
        (item, index) =>
          item.weekly_rank === index + 1 &&
          item.period_rank === null &&
          item.ranking_basis === null
      )
    );
  }

  const keyMatches =
    d.period === "month" ? /^\d{4}-\d{2}$/.test(d.period_key) : /^\d{4}$/.test(d.period_key);
  return (
    keyMatches &&
    Number.isInteger(d.ranking_version) &&
    (d.ranking_version as number) > 0 &&
    isIsoDate(d.ranking_as_of) &&
    (d.page_size as number) <= 100 &&
    paperItems.every(
      (item, index) =>
        item.period_rank !== null &&
        item.ranking_basis !== null &&
        (index === 0 || item.period_rank > (paperItems[index - 1].period_rank ?? 0))
    )
  );
}

function isPaperFixture(
  d: unknown
): d is { schema_version: "paper-trends-fixture.v2"; responses: PaperTrendResponse[] } {
  return (
    isObj(d) &&
    d.schema_version === "paper-trends-fixture.v2" &&
    Array.isArray(d.responses) &&
    d.responses.every(isPaperTrendResponse)
  );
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
  /** 시각화 index+에셋(§6) — mock 렌더용(assets.ts는 scripts/sync-viz-assets.py 생성) */
  viz?: VizBundle;
}

const BUNDLES: Record<string, LessonBundle> = {
  "cv.image-classifier-cnn": {
    lesson: cnnLesson as unknown as Lesson,
    concept: cnnConcept as unknown as ConceptDoc,
    notebook: cnnNotebook as unknown as Notebook,
    applied: cnnApplied as unknown as AppliedDoc,
    viz: { index: cnnViz as unknown as VizIndexDoc, assets: cnnVizAssets },
  },
  // 수학 트랙 — 개념 전용 레슨(notebook 없음, content-schema §3). 발행 전(in_review).
  "math.data-representation": {
    lesson: mathDataRepLesson as unknown as Lesson,
    concept: mathDataRepConcept as unknown as ConceptDoc,
    notebook: null,
    applied: null,
    viz: { index: mathDataRepViz as unknown as VizIndexDoc, assets: mathDataRepVizAssets },
  },
  "math.linear-algebra-numerics": {
    lesson: mathLinAlgLesson as unknown as Lesson,
    concept: mathLinAlgConcept as unknown as ConceptDoc,
    notebook: null,
    applied: null,
    viz: { index: mathLinAlgViz as unknown as VizIndexDoc, assets: mathLinAlgVizAssets },
  },
  "math.functions-and-differentiation": {
    lesson: mathDiffLesson as unknown as Lesson,
    concept: mathDiffConcept as unknown as ConceptDoc,
    notebook: null,
    applied: null,
    viz: { index: mathDiffViz as unknown as VizIndexDoc, assets: mathDiffVizAssets },
  },
  "math.optimization": {
    lesson: mathOptLesson as unknown as Lesson,
    concept: mathOptConcept as unknown as ConceptDoc,
    notebook: null,
    applied: null,
    viz: { index: mathOptViz as unknown as VizIndexDoc, assets: mathOptVizAssets },
  },
  "math.probability-statistics": {
    lesson: mathProbLesson as unknown as Lesson,
    concept: mathProbConcept as unknown as ConceptDoc,
    notebook: null,
    applied: null,
    viz: { index: mathProbViz as unknown as VizIndexDoc, assets: mathProbVizAssets },
  },
  "math.information-theory-loss": {
    lesson: mathInfoLossLesson as unknown as Lesson,
    concept: mathInfoLossConcept as unknown as ConceptDoc,
    notebook: null,
    applied: null,
    viz: { index: mathInfoLossViz as unknown as VizIndexDoc, assets: mathInfoLossVizAssets },
  },
  "math.advanced-linalg-dimreduction": {
    lesson: mathLinalgDimLesson as unknown as Lesson,
    concept: mathLinalgDimConcept as unknown as ConceptDoc,
    notebook: null,
    applied: null,
    viz: { index: mathLinalgDimViz as unknown as VizIndexDoc, assets: mathLinalgDimVizAssets },
  },
  "math.transformer-math": {
    lesson: mathTransformerLesson as unknown as Lesson,
    concept: mathTransformerConcept as unknown as ConceptDoc,
    notebook: null,
    applied: null,
    viz: { index: mathTransformerViz as unknown as VizIndexDoc, assets: mathTransformerVizAssets },
  },
  "math.generative-ai-math": {
    lesson: mathGenAiLesson as unknown as Lesson,
    concept: mathGenAiConcept as unknown as ConceptDoc,
    notebook: null,
    applied: null,
    viz: { index: mathGenAiViz as unknown as VizIndexDoc, assets: mathGenAiVizAssets },
  },
  "math.rl-preference-optimization": {
    lesson: mathRlLesson as unknown as Lesson,
    concept: mathRlConcept as unknown as ConceptDoc,
    notebook: null,
    applied: null,
    viz: { index: mathRlViz as unknown as VizIndexDoc, assets: mathRlVizAssets },
  },
  "math.generalization-high-dim": {
    lesson: mathGeneralizationLesson as unknown as Lesson,
    concept: mathGeneralizationConcept as unknown as ConceptDoc,
    notebook: null,
    applied: null,
    viz: { index: mathGeneralizationViz as unknown as VizIndexDoc, assets: mathGeneralizationVizAssets },
  },
};


/* ── ml 트랙(15장) — 지연 로딩 ──────────────────────────────────────────────
 * ml 15개 레슨의 assets.ts 를 위 BUNDLES 처럼 정적 import 하면 클라이언트
 * 번들이 ~780KB 커진다(개별 최대 256KB). 레슨을 실제로 열 때만 불러오고
 * 모듈 수준 캐시로 재방문 비용을 없앤다. 모든 getter 가 이미 async 라 무해. */
type JsonMod = Promise<{ default: unknown }>;
type AssetsMod = Promise<{ VIZ_ASSETS: Record<string, string> }>;

async function loadMl(
  lessonMod: JsonMod,
  conceptMod: JsonMod,
  /** null = 개념 전용 레슨(notebook 없음, content-schema §3) */
  notebookMod: JsonMod | null,
  vizMod: JsonMod,
  assetsMod: AssetsMod
): Promise<LessonBundle> {
  const [lesson, concept, notebook, viz, assets] = await Promise.all([
    lessonMod,
    conceptMod,
    notebookMod,
    vizMod,
    assetsMod,
  ]);
  return {
    lesson: lesson.default as Lesson,
    concept: concept.default as ConceptDoc,
    notebook: (notebook?.default as Notebook) ?? null,
    applied: null,
    viz: { index: viz.default as VizIndexDoc, assets: assets.VIZ_ASSETS },
  };
}

const ML_LOADERS: Record<string, () => Promise<LessonBundle>> = {
  "ml.problem-design": () =>
    loadMl(
      import("@/content/ml/problem-design/lesson.json"),
      import("@/content/ml/problem-design/concept.json"),
      null, // 1장은 개념 전용 — notebook 제거됨(notebook.disabled.json)
      import("@/content/ml/problem-design/visualizations/index.json"),
      import("@/content/ml/problem-design/visualizations/assets")
    ),
  "ml.data-contract-eda": () =>
    loadMl(
      import("@/content/ml/data-contract-eda/lesson.json"),
      import("@/content/ml/data-contract-eda/concept.json"),
      import("@/content/ml/data-contract-eda/notebook.json"),
      import("@/content/ml/data-contract-eda/visualizations/index.json"),
      import("@/content/ml/data-contract-eda/visualizations/assets")
    ),
  "ml.splits-baselines-leakage": () =>
    loadMl(
      import("@/content/ml/splits-baselines-leakage/lesson.json"),
      import("@/content/ml/splits-baselines-leakage/concept.json"),
      import("@/content/ml/splits-baselines-leakage/notebook.json"),
      import("@/content/ml/splits-baselines-leakage/visualizations/index.json"),
      import("@/content/ml/splits-baselines-leakage/visualizations/assets")
    ),
  "ml.feature-engineering-pipeline": () =>
    loadMl(
      import("@/content/ml/feature-engineering-pipeline/lesson.json"),
      import("@/content/ml/feature-engineering-pipeline/concept.json"),
      import("@/content/ml/feature-engineering-pipeline/notebook.json"),
      import("@/content/ml/feature-engineering-pipeline/visualizations/index.json"),
      import("@/content/ml/feature-engineering-pipeline/visualizations/assets")
    ),
  "ml.evaluation-tuning-uncertainty": () =>
    loadMl(
      import("@/content/ml/evaluation-tuning-uncertainty/lesson.json"),
      import("@/content/ml/evaluation-tuning-uncertainty/concept.json"),
      import("@/content/ml/evaluation-tuning-uncertainty/notebook.json"),
      import("@/content/ml/evaluation-tuning-uncertainty/visualizations/index.json"),
      import("@/content/ml/evaluation-tuning-uncertainty/visualizations/assets")
    ),
  "ml.linear-regression": () =>
    loadMl(
      import("@/content/ml/linear-regression/lesson.json"),
      import("@/content/ml/linear-regression/concept.json"),
      import("@/content/ml/linear-regression/notebook.json"),
      import("@/content/ml/linear-regression/visualizations/index.json"),
      import("@/content/ml/linear-regression/visualizations/assets")
    ),
  "ml.logistic-regression": () =>
    loadMl(
      import("@/content/ml/logistic-regression/lesson.json"),
      import("@/content/ml/logistic-regression/concept.json"),
      import("@/content/ml/logistic-regression/notebook.json"),
      import("@/content/ml/logistic-regression/visualizations/index.json"),
      import("@/content/ml/logistic-regression/visualizations/assets")
    ),
  "ml.decision-trees": () =>
    loadMl(
      import("@/content/ml/decision-trees/lesson.json"),
      import("@/content/ml/decision-trees/concept.json"),
      import("@/content/ml/decision-trees/notebook.json"),
      import("@/content/ml/decision-trees/visualizations/index.json"),
      import("@/content/ml/decision-trees/visualizations/assets")
    ),
  "ml.model-studio": () =>
    loadMl(
      import("@/content/ml/model-studio/lesson.json"),
      import("@/content/ml/model-studio/concept.json"),
      import("@/content/ml/model-studio/notebook.json"),
      import("@/content/ml/model-studio/visualizations/index.json"),
      import("@/content/ml/model-studio/visualizations/assets")
    ),
  "ml.bagging-random-forest": () =>
    loadMl(
      import("@/content/ml/bagging-random-forest/lesson.json"),
      import("@/content/ml/bagging-random-forest/concept.json"),
      import("@/content/ml/bagging-random-forest/notebook.json"),
      import("@/content/ml/bagging-random-forest/visualizations/index.json"),
      import("@/content/ml/bagging-random-forest/visualizations/assets")
    ),
  "ml.gradient-boosting-gbdt": () =>
    loadMl(
      import("@/content/ml/gradient-boosting-gbdt/lesson.json"),
      import("@/content/ml/gradient-boosting-gbdt/concept.json"),
      import("@/content/ml/gradient-boosting-gbdt/notebook.json"),
      import("@/content/ml/gradient-boosting-gbdt/visualizations/index.json"),
      import("@/content/ml/gradient-boosting-gbdt/visualizations/assets")
    ),
  "ml.clustering": () =>
    loadMl(
      import("@/content/ml/clustering/lesson.json"),
      import("@/content/ml/clustering/concept.json"),
      import("@/content/ml/clustering/notebook.json"),
      import("@/content/ml/clustering/visualizations/index.json"),
      import("@/content/ml/clustering/visualizations/assets")
    ),
  "ml.dimensionality-reduction": () =>
    loadMl(
      import("@/content/ml/dimensionality-reduction/lesson.json"),
      import("@/content/ml/dimensionality-reduction/concept.json"),
      import("@/content/ml/dimensionality-reduction/notebook.json"),
      import("@/content/ml/dimensionality-reduction/visualizations/index.json"),
      import("@/content/ml/dimensionality-reduction/visualizations/assets")
    ),
  "ml.anomaly-detection": () =>
    loadMl(
      import("@/content/ml/anomaly-detection/lesson.json"),
      import("@/content/ml/anomaly-detection/concept.json"),
      import("@/content/ml/anomaly-detection/notebook.json"),
      import("@/content/ml/anomaly-detection/visualizations/index.json"),
      import("@/content/ml/anomaly-detection/visualizations/assets")
    ),
  "ml.explainability-fairness-robustness": () =>
    loadMl(
      import("@/content/ml/explainability-fairness-robustness/lesson.json"),
      import("@/content/ml/explainability-fairness-robustness/concept.json"),
      import("@/content/ml/explainability-fairness-robustness/notebook.json"),
      import("@/content/ml/explainability-fairness-robustness/visualizations/index.json"),
      import("@/content/ml/explainability-fairness-robustness/visualizations/assets")
    ),
};

const mlCache = new Map<string, Promise<LessonBundle>>();

/** BUNDLES(정적) → ML_LOADERS(지연) 순으로 레슨 번들을 해석한다. */
async function bundleOf(lessonId: string): Promise<LessonBundle | null> {
  const direct = BUNDLES[lessonId];
  if (direct) return direct;
  const loader = ML_LOADERS[lessonId];
  if (!loader) return null;
  let pending = mlCache.get(lessonId);
  if (!pending) {
    pending = loader();
    mlCache.set(lessonId, pending);
  }
  return pending;
}

/**
 * Mock learner progress (mock mode only — api mode uses GET /me/progress via
 * getProgress()). Drives the progress dots on /curriculum; curriculum access
 * itself is open to everyone (prerequisites are advisory, never a lock).
 */
export const MOCK_COMPLETED: ReadonlySet<string> = new Set([
  // 실재하는 레슨만 — 과거 목록은 존재하지 않는 구 슬러그를 가리켜 진도 도트가
  // 엉뚱한 곳에 찍혔다(curriculum-data.ts 의 done 오버레이와도 어긋났다).
  "math.data-representation",
]);

/** Lessons that have authored content and are therefore openable. */
export function hasContent(lessonId: string): boolean {
  return lessonId in BUNDLES || lessonId in ML_LOADERS;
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

/** GET /news — published manual weekly feed (news.v2). */
export async function getNews(): Promise<NewsDocV2> {
  if (IS_API) {
    const doc = await getDoc<NewsDocV2>(
      "/news",
      "news.v2",
      isNewsDocV2
    );
    if (!doc) throw new Error("GET /news returned 404");
    return assertCompleteNewsWeeks(doc, "GET /news");
  }
  if (!isNewsDocV2(newsJson)) throw new Error("frontend news fixture: invalid news.v2 shape");
  return assertCompleteNewsWeeks(newsJson, "frontend news fixture");
}

function paperQueryError(message: string): never {
  throw new Error(`INVALID_PAPER_PERIOD: ${message}`);
}

function validatePaperQuery(query: PaperTrendQuery): void {
  const period = query.period ?? "week";
  const validYear = query.year === undefined || (Number.isInteger(query.year) && query.year >= 2026);
  const validMonth =
    query.month === undefined ||
    (Number.isInteger(query.month) && query.month >= 1 && query.month <= 12);
  const validWeek =
    query.week === undefined ||
    (Number.isInteger(query.week) && query.week >= 1 && query.week <= 53);
  const validPage = query.page === undefined || (Number.isInteger(query.page) && query.page >= 1);
  const validVersion =
    query.ranking_version === undefined ||
    (Number.isInteger(query.ranking_version) && query.ranking_version >= 1);

  if (!validYear || !validMonth || !validWeek || !validPage || !validVersion) {
    paperQueryError("기간 또는 페이지 값의 범위가 올바르지 않습니다.");
  }
  if (period === "week") {
    if ((query.year === undefined) !== (query.week === undefined)) {
      paperQueryError("주간 조회는 year와 week를 함께 지정해야 합니다.");
    }
    if (query.month !== undefined || query.ranking_version !== undefined || (query.page ?? 1) !== 1) {
      paperQueryError("주간 조회에 사용할 수 없는 파라미터가 포함됐습니다.");
    }
  } else if (period === "month") {
    if (query.year === undefined || query.month === undefined || query.week !== undefined) {
      paperQueryError("월간 조회에는 year와 month가 필요합니다.");
    }
  } else if (query.year === undefined || query.month !== undefined || query.week !== undefined) {
    paperQueryError("연간 조회에는 year만 필요합니다.");
  }
}

function paperPeriodKey(query: PaperTrendQuery): string | null {
  const period = query.period ?? "week";
  if (period === "week") {
    if (query.year === undefined || query.week === undefined) return null;
    return `${query.year}-W${String(query.week).padStart(2, "0")}`;
  }
  if (period === "month") {
    return `${query.year}-${String(query.month).padStart(2, "0")}`;
  }
  return String(query.year);
}

/** GET /papers — 주간 5편과 월간·연간 편집 순위. */
export async function getPapers(query: PaperTrendQuery = {}): Promise<PaperTrendResponse> {
  validatePaperQuery(query);
  const period = query.period ?? "week";

  if (IS_API) {
    const params = new URLSearchParams({ period });
    if (query.year !== undefined) params.set("year", String(query.year));
    if (query.month !== undefined) params.set("month", String(query.month));
    if (query.week !== undefined) params.set("week", String(query.week));
    params.set("page", String(query.page ?? 1));
    params.set("page_size", period === "week" ? "5" : "20");
    if (query.ranking_version !== undefined) {
      params.set("ranking_version", String(query.ranking_version));
    }
    const path = `/papers?${params.toString()}`;
    // 실제 edge purge provider가 연결되기 전까지 발행 직후 이전 순위가 남지 않도록
    // Paper 응답은 Next data cache도 우회한다. Core API 역시 no-store를 반환한다.
    const res = await fetch(`${API_BASE_URL}${path}`, { cache: "no-store" });
    if (res.status === 404) {
      throw new Error("PAPER_PERIOD_NOT_FOUND: 요청한 기간의 발행 자료가 없습니다.");
    }
    if (!res.ok) throw await readError(res);
    const data: unknown = await res.json();
    if (!isPaperTrendResponse(data)) {
      throw new Error(`API 응답 shape 불일치: paper-trends.v2 (GET ${path})`);
    }
    return data;
  }

  const fixture: unknown = papersJson;
  if (!isPaperFixture(fixture)) {
    throw new Error("로컬 Paper 경향 fixture가 paper-trends.v2 계약과 일치하지 않습니다.");
  }

  const key = paperPeriodKey(query);
  const candidates = fixture.responses.filter(
    (response) =>
      response.period === period &&
      (key === null || response.period_key === key) &&
      response.page === (query.page ?? 1) &&
      (query.ranking_version === undefined ||
        response.ranking_version === query.ranking_version)
  );
  candidates.sort((a, b) => {
    if (a.period_key !== b.period_key) return b.period_key.localeCompare(a.period_key);
    return (b.ranking_version ?? 0) - (a.ranking_version ?? 0);
  });
  const response = candidates[0];
  if (!response) {
    throw new Error("PAPER_PERIOD_NOT_FOUND: 요청한 기간의 발행 자료가 없습니다.");
  }
  return response;
}

export async function getLesson(lessonId: string): Promise<Lesson | null> {
  if (IS_API) {
    return getDoc<Lesson>(
      `/lessons/${encodeURIComponent(lessonId)}`,
      "lesson.v1",
      (d) => isObj(d) && typeof d.lesson_id === "string" && isObj(d.metadata)
    );
  }
  return (await bundleOf(lessonId))?.lesson ?? null;
}

export async function getConcept(lessonId: string): Promise<ConceptDoc | null> {
  if (IS_API) {
    return getDoc<ConceptDoc>(
      `/lessons/${encodeURIComponent(lessonId)}/concept`,
      "concept.v1",
      (d) => isObj(d) && Array.isArray(d.sections)
    );
  }
  return (await bundleOf(lessonId))?.concept ?? null;
}

export async function getNotebook(lessonId: string): Promise<Notebook | null> {
  if (IS_API) {
    return getDoc<Notebook>(
      `/lessons/${encodeURIComponent(lessonId)}/notebook`,
      "notebook.v1",
      (d) => isObj(d) && Array.isArray(d.cells)
    );
  }
  return (await bundleOf(lessonId))?.notebook ?? null;
}

export async function getApplied(lessonId: string): Promise<AppliedDoc | null> {
  if (IS_API) {
    return getDoc<AppliedDoc>(
      `/lessons/${encodeURIComponent(lessonId)}/applied`,
      "applied.v1",
      (d) => isObj(d) && isObj(d.applied_example)
    );
  }
  return (await bundleOf(lessonId))?.applied ?? null;
}

/**
 * frames 이미지/클립 상대 경로 해석 베이스(content-schema §6.1).
 * mock = sync-viz-assets.py가 public/으로 복사한 정적 경로,
 * API = [향후] assets 서빙 엔드포인트(api-spec §2) — 프론트는 baseUrl 해석 구조라 무변경 전환.
 */
export function vizAssetBaseUrl(lessonId: string): string {
  const [track, slug] = lessonId.split(".");
  // [향후] api 모드는 GET /lessons/{id}/visualizations/assets/{path}(api-spec §2)로 전환.
  // 백엔드 구현 전까지는 api 모드도 sync-viz-assets.py가 public/에 복사한 정적 경로로 서빙
  // (frames는 결정론 정적 에셋이라 데이터 소스와 무관 — 404 방지 폴백).
  return `/content/${track}/${slug}/visualizations`;
}

/** viz index + 에셋 HTML 묶음 — 섹션 media 렌더용(content-schema §6). 없으면 null. */
export async function getViz(lessonId: string): Promise<VizBundle | null> {
  if (IS_API) {
    const index = await getDoc<VizIndexDoc>(
      `/lessons/${encodeURIComponent(lessonId)}/visualizations`,
      "viz.v1",
      (d) => isObj(d) && Array.isArray(d.items)
    );
    if (!index) return null;
    const assets: Record<string, string> = {};
    await Promise.all(
      index.items.map(async (item) => {
        // frames 타입은 HTML 문서가 아님 — 이미지/클립은 assetBaseUrl로 해석(§6.1)
        if (item.type === "frames") return;
        const res = await fetch(
          `${API_BASE_URL}/lessons/${encodeURIComponent(lessonId)}/visualizations/${encodeURIComponent(item.id)}`,
          { next: { revalidate: 60 } }
        );
        if (res.ok) assets[item.id] = await res.text();
      })
    );
    return { index, assets, assetBaseUrl: vizAssetBaseUrl(lessonId) };
  }
  const bundle = (await bundleOf(lessonId))?.viz ?? null;
  if (!bundle) return null;
  return { ...bundle, assetBaseUrl: vizAssetBaseUrl(lessonId) };
}

/* ------------------------------------------------- 섹션 점검 문제(F-QUIZ-001) */

/**
 * GET /lessons/{id}/quiz — 섹션별 발행 문항.
 *
 * mock은 생성 모듈(`content/lesson-quizzes.ts`)을 읽고 **백엔드와 같은 규칙**으로
 * 거른다: `status === "published"` + `usage`에 `lesson_quiz` + `bound_section` 존재.
 * 이 세 조건이 백엔드 `service.lesson_quiz`와 어긋나면 mock이 api를 속이게 된다 —
 * 한쪽을 고치면 반드시 다른 쪽도 고친다(계약 §5).
 */
export async function getLessonQuiz(lessonId: string): Promise<LessonQuiz | null> {
  if (IS_API) {
    return await getDoc<LessonQuiz>(
      `/lessons/${encodeURIComponent(lessonId)}/quiz`,
      "lesson-quiz.v1",
      (d) => isObj(d) && isObj(d.sections)
    );
  }

  const raw = LESSON_QUIZZES[lessonId] ?? [];
  const sections: Record<string, QuizItem[]> = {};
  // 저작 파일의 키는 `id`이고 DB 컬럼명이 `item_key`다(seed가 id → item_key로 적재).
  // mock은 저작 파일을 직접 읽으므로 여기서 같은 사상을 해 준다.
  for (const item of raw as unknown as (Omit<QuizItem, "item_key"> & {
    id: string;
    status?: string;
    usage?: string[];
    bound_section?: string | null;
  })[]) {
    if (item.status !== "published") continue;
    if (!item.usage?.includes("lesson_quiz")) continue;
    if (!item.bound_section) continue;
    (sections[item.bound_section] ??= []).push({
      item_key: item.id,
      item_type: item.item_type,
      difficulty: item.difficulty,
      answer_format: item.answer_format,
      concept_tags: item.concept_tags ?? [],
      stem_md: item.stem_md,
      stimulus: item.stimulus ?? null,
      options: item.options ?? [],
      block_placement: item.block_placement ?? null,
      explanation_md: item.explanation_md ?? null,
      hint_md: item.hint_md ?? null,
      viz_ref: item.viz_ref ?? null,
    });
  }
  for (const list of Object.values(sections)) {
    list.sort((a, b) => a.item_key.localeCompare(b.item_key));
  }
  return { schema_version: "lesson-quiz.v1", lesson_id: lessonId, sections };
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

  const bundle = await bundleOf(req.notebook_id);
  if (!bundle?.notebook) throw new Error(`unknown notebook: ${req.notebook_id}`);

  const cell = bundle.notebook.cells.find(
    (c) => c.id === req.cell_id && c.type === "code"
  ) as CodeCell | undefined;
  if (!cell) throw new Error(`unknown code cell: ${req.cell_id}`);

  // archived_implementations는 조회하지 않는다 — API 모드의 404와 동작을 맞춘다.
  const impl = cell.implementations.find((i) => i.stack === req.stack);
  if (!impl) throw new Error(`unknown implementation: ${req.stack}`);
  const variant = resolveVariant(impl, req.difficulty);

  return verifyPlacement({
    cellId: req.cell_id,
    difficulty: req.difficulty,
    stack: req.stack,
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
 * 진도 문서로 강등된다(진행 도트가 "완료 없음"으로 표시될 뿐 접근은 제한되지 않는다).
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

/**
 * 절 점검 문제 성적 기록 — putProgress와 동일한 silent 정책.
 *
 * 절 점검은 원소 하나, 장 점검은 절 수만큼 담아 **한 번에** 보낸다. 절마다 따로
 * 보내면 장 점검 하나에 요청이 열 번 넘게 나가고 그 중 몇 개만 실패하는 상태가 생긴다.
 */
export async function putSectionQuiz(update: SectionQuizUpdate): Promise<void> {
  if (!IS_API || !getAccessToken() || update.sections.length === 0) return;
  try {
    await authFetch(`${API_BASE_URL}/me/progress/quiz`, {
      method: "PUT",
      headers: JSON_HEADERS,
      body: JSON.stringify(update),
    });
  } catch {
    /* silent — 성적 동기화 실패가 풀이 흐름을 막지 않는다 */
  }
}

/**
 * 잠긴 레슨 문서를 **로그인 자격으로 다시** 받아 온다 (2026-08-06).
 *
 * 레슨 페이지는 서버 컴포넌트에서 콘텐츠를 읽는데, 접근 토큰은 localStorage에 있어
 * 서버 렌더가 들고 갈 수 없다. 그래서 서버가 받는 응답은 늘 비로그인 응답이고,
 * 열람 게이트를 붙인 뒤로는 **로그인한 사람에게도 2절부터 잠긴 화면**이 나갔다.
 *
 * 게이트 자체는 서버가 유지한다(비로그인은 여기로도 본문을 못 받는다). 이 함수는
 * 잠긴 응답을 받은 클라이언트가 자기 토큰으로 한 번 더 물어보는 보정 경로다.
 */
export async function getLessonQuizAuthed(lessonId: string): Promise<LessonQuiz | null> {
  const path = `/lessons/${encodeURIComponent(lessonId)}/quiz`;
  if (IS_API && getAccessToken()) {
    try {
      const res = await authFetch(`${API_BASE_URL}${path}`);
      if (res.ok) return (await res.json()) as LessonQuiz;
    } catch {
      /* 아래 공개 경로로 떨어진다 */
    }
  }
  return await getLessonQuiz(lessonId);
}

export async function refetchLessonDocsAuthed(lessonId: string): Promise<{
  concept: ConceptDoc | null;
  notebook: Notebook | null;
  quiz: LessonQuiz | null;
}> {
  const empty = { concept: null, notebook: null, quiz: null };
  if (!IS_API || !getAccessToken()) return empty;
  const id = encodeURIComponent(lessonId);
  const read = async <T,>(path: string): Promise<T | null> => {
    try {
      const res = await authFetch(`${API_BASE_URL}${path}`);
      if (!res.ok) return null;
      return (await res.json()) as T;
    } catch {
      return null;
    }
  };
  const [concept, notebook, quiz] = await Promise.all([
    read<ConceptDoc>(`/lessons/${id}/concept`),
    read<Notebook>(`/lessons/${id}/notebook`),
    read<LessonQuiz>(`/lessons/${id}/quiz`),
  ]);
  return { concept, notebook, quiz };
}

/** 섹션(세부 목차) 진도 기록 — putProgress와 동일한 silent 정책. */
export async function putSectionProgress(update: SectionProgressUpdate): Promise<void> {
  if (!IS_API || !getAccessToken()) return;
  try {
    await authFetch(`${API_BASE_URL}/me/progress`, {
      method: "PUT",
      headers: JSON_HEADERS,
      body: JSON.stringify(update),
    });
  } catch {
    /* silent */
  }
}

/* -------------------------------------------------- content inline edit */

function isConceptEditResponse(d: unknown): d is ConceptEditResponse {
  return (
    isObj(d) &&
    typeof d.lesson_id === "string" &&
    typeof d.status === "string" &&
    typeof d.content_version === "number" &&
    typeof d.updated_at === "string" &&
    isObj(d.concept) &&
    Array.isArray((d.concept as { sections?: unknown }).sections)
  );
}

/**
 * PUT /lessons/{lesson_key}/concept (🔒 content.edit) — F-CONTENT-001 슬라이스1.
 * 전체 concept 문서 교체(api-spec §7). 성공 시 서버 정규화된 concept + 다음 저장의
 * updated_at 토큰을 에코한다. 실패는 ApiError(code/status/detail)로 던진다:
 *   409 EDIT_CONFLICT / EDIT_FORBIDDEN_STATUS · 422 CONCEPT_INVALID ·
 *   403 FORBIDDEN · 404 LESSON_NOT_FOUND · 500/507 CONTENT_EXPORT_FAILED.
 * api 모드 전용(편집 진입점이 mock에서 미노출) — 방어적으로 mock에서 호출 시 throw.
 */
export async function putConcept(
  lessonId: string,
  concept: ConceptDoc,
  expectedUpdatedAt?: string
): Promise<ConceptEditResponse> {
  if (!IS_API) {
    throw new ApiError(0, "MOCK_MODE", "편집 저장은 API 모드에서만 가능합니다.", null);
  }
  const path = `/lessons/${encodeURIComponent(lessonId)}/concept`;
  const body: { concept: ConceptDoc; expected_updated_at?: string } = { concept };
  if (expectedUpdatedAt) body.expected_updated_at = expectedUpdatedAt;
  const res = await authFetch(`${API_BASE_URL}${path}`, {
    method: "PUT",
    headers: JSON_HEADERS,
    body: JSON.stringify(body),
  });
  if (!res.ok) throw await readApiError(res);
  const data: unknown = await res.json();
  if (!isConceptEditResponse(data)) {
    throw new Error(`API 응답 shape 불일치: ConceptEditResponse (PUT ${path})`);
  }
  return data;
}

function isNotebookEditResponse(d: unknown): d is NotebookEditResponse {
  return (
    isObj(d) &&
    typeof d.lesson_id === "string" &&
    typeof d.status === "string" &&
    typeof d.content_version === "number" &&
    typeof d.updated_at === "string" &&
    isObj(d.notebook) &&
    typeof (d.notebook as { schema_version?: unknown }).schema_version === "string" &&
    Array.isArray((d.notebook as { cells?: unknown }).cells)
  );
}

/**
 * PUT /lessons/{lesson_key}/notebook (🔒 content.edit) — F-CONTENT-001 슬라이스4.
 * 전체 notebook.v1 문서 교체(계약 notebook-inline-edit §2). 성공 시 서버가 DB에서
 * 재조립한 정준 문서 + 다음 저장의 updated_at 토큰을 반환한다. 실패는 ApiError:
 *   409 EDIT_CONFLICT / EDIT_FORBIDDEN_STATUS ·
 *   422 NOTEBOOK_INVALID / NOTEBOOK_LOCKED_FIELD_MODIFIED ·
 *   403 FORBIDDEN · 404 LESSON_NOT_FOUND / NOTEBOOK_NOT_FOUND · 507 CONTENT_EXPORT_FAILED.
 *
 * 주의: 편집자 한정 필드인 `notebook.updated_at`은 요청 본문에서 제거한다 — 서버의
 * 정준 문서(`get_notebook_doc(viewer=None)`)에는 이 키가 없어 잠금 diff의 잡음이 된다.
 */
export async function putNotebook(
  lessonId: string,
  notebook: Notebook,
  expectedUpdatedAt?: string
): Promise<NotebookEditResponse> {
  if (!IS_API) {
    throw new ApiError(0, "MOCK_MODE", "편집 저장은 API 모드에서만 가능합니다.", null);
  }
  const path = `/lessons/${encodeURIComponent(lessonId)}/notebook`;
  const { updated_at: _token, ...doc } = notebook;
  const body: { notebook: Notebook; expected_updated_at?: string } = {
    notebook: doc as Notebook,
  };
  if (expectedUpdatedAt) body.expected_updated_at = expectedUpdatedAt;
  const res = await authFetch(`${API_BASE_URL}${path}`, {
    method: "PUT",
    headers: JSON_HEADERS,
    body: JSON.stringify(body),
  });
  if (!res.ok) throw await readApiError(res);
  const data: unknown = await res.json();
  if (!isNotebookEditResponse(data)) {
    throw new Error(`API 응답 shape 불일치: NotebookEditResponse (PUT ${path})`);
  }
  return data;
}

/* -------------------------------------------- diagnostics (F-DIAG-001, §8) */

import {
  applyMockLock,
  mockSubjectAvailability,
  recallScope,
  scoreDiagnosis,
  startMockDiagnosis,
} from "@/content/assessments/diag-core-mock";

/** mock 채점 결과 영속 키 — {session_id, result}. 저장은 **전문**, 잠금은 읽을 때 건다. */
const MOCK_DIAG_RESULT_KEY = "ssenbai:diag.mockResult";

/** mock 잠금 판정 — 로그인 상태면 결과가 계정에 귀속된 것으로 본다(§8.7.4). */
function mockClaimed(): boolean {
  return getStoredUser() !== null;
}

function isDiagnosisSession(d: unknown): d is DiagnosisSession {
  return (
    isObj(d) &&
    typeof d.session_id === "string" &&
    (d.anon_token === null || typeof d.anon_token === "string") &&
    typeof d.scope === "string" &&
    typeof d.item_count === "number" &&
    Array.isArray(d.items)
  );
}

function isDiagnosisResult(d: unknown): d is DiagnosisResult {
  return (
    isObj(d) &&
    typeof d.readiness_pct === "number" &&
    Array.isArray(d.areas) &&
    Array.isArray(d.review) &&
    Array.isArray(d.subjects) &&
    Array.isArray(d.roadmap) &&
    typeof d.locked === "boolean" &&
    typeof d.claimed === "boolean" &&
    typeof d.completed_at === "string"
  );
}

/** 익명 세션 접근 헤더 (api-spec §8.1) — anonToken 있을 때만 X-Diagnostic-Token 부착 */
function diagHeaders(anonToken?: string | null): Record<string, string> {
  return anonToken ? { "X-Diagnostic-Token": anonToken } : {};
}

function readMockDiagResult(sessionId: string): DiagnosisResult | null {
  if (typeof window === "undefined") return null;
  try {
    const raw = window.localStorage.getItem(MOCK_DIAG_RESULT_KEY);
    if (!raw) return null;
    const data = JSON.parse(raw) as { session_id?: unknown; result?: unknown };
    if (data.session_id === sessionId && isDiagnosisResult(data.result)) {
      return data.result;
    }
  } catch {
    /* corrupted entry — treat as absent */
  }
  return null;
}

function writeMockDiagResult(sessionId: string, result: DiagnosisResult): void {
  if (typeof window === "undefined") return;
  window.localStorage.setItem(
    MOCK_DIAG_RESULT_KEY,
    JSON.stringify({ session_id: sessionId, result })
  );
}

/**
 * GET /diagnostics/subjects — 인트로 화면의 과목 카드·문항 수 버튼 가용성(§8.7.5).
 * mock: 저작 파일 풀에서 같은 규칙으로 센다.
 */
export async function getDiagnosisSubjects(): Promise<DiagnosisSubjectsResponse> {
  if (IS_API) {
    const res = await fetch(`${API_BASE_URL}/diagnostics/subjects`);
    if (!res.ok) throw await readApiError(res);
    const data: unknown = await res.json();
    if (!isObj(data) || !Array.isArray(data.subjects) || !isObj(data.full)) {
      throw new Error("API 응답 shape 불일치: DiagnosisSubjectsResponse");
    }
    return data as unknown as DiagnosisSubjectsResponse;
  }
  return mockSubjectAvailability();
}

/**
 * POST /diagnostics/sessions — 모드별 진단 세션 시작(익명 허용, 로그인 시 Bearer 자동 부착).
 * 422 DIAG_SCOPE_INVALID·DIAG_LENGTH_INVALID, 404 DIAG_POOL_EMPTY는 ApiError로 던진다.
 * mock: 저작 파일 풀에서 같은 층화 랜덤 규칙으로 출제 — 동일 shape(§8.7.2).
 */
export async function startDiagnosis(
  scope: DiagnosisScope = "full",
  length: DiagnosisLength = 15
): Promise<DiagnosisSession> {
  if (IS_API) {
    const res = await authFetch(`${API_BASE_URL}/diagnostics/sessions`, {
      method: "POST",
      headers: JSON_HEADERS,
      body: JSON.stringify({ scope, length }),
    });
    if (!res.ok) throw await readApiError(res);
    const data: unknown = await res.json();
    if (!isDiagnosisSession(data)) {
      throw new Error("API 응답 shape 불일치: DiagnosisSession (POST /diagnostics/sessions)");
    }
    return data;
  }
  const session = startMockDiagnosis(scope, length);
  if (session.item_count === 0) {
    throw new ApiError(404, "DIAG_POOL_EMPTY", "출제할 수 있는 문항이 없습니다.", null);
  }
  return session;
}

/**
 * POST /diagnostics/sessions/{sid}/responses — 전 문항 일괄 제출·결정론 채점.
 * 익명 세션은 X-Diagnostic-Token 헤더. 200 = DiagnosisResult와 동일 shape.
 * mock: 로컬 채점 후 localStorage 영속(결과 페이지 새로고침 대응).
 */
export async function submitDiagnosisAnswers(
  sessionId: string,
  answers: DiagnosisAnswer[],
  anonToken?: string | null
): Promise<DiagnosisResult> {
  if (IS_API) {
    const path = `/diagnostics/sessions/${encodeURIComponent(sessionId)}/responses`;
    const res = await authFetch(`${API_BASE_URL}${path}`, {
      method: "POST",
      headers: { ...JSON_HEADERS, ...diagHeaders(anonToken) },
      body: JSON.stringify({ answers }),
    });
    if (!res.ok) throw await readApiError(res);
    const data: unknown = await res.json();
    if (!isDiagnosisResult(data)) {
      throw new Error(`API 응답 shape 불일치: DiagnosisResult (POST ${path})`);
    }
    return data;
  }
  try {
    const result = scoreDiagnosis(answers, recallScope(sessionId));
    writeMockDiagResult(sessionId, result); // 저장은 전문
    return applyMockLock(result, mockClaimed()); // 내보낼 때만 잠금
  } catch {
    throw new ApiError(422, "ANSWERS_INVALID", "문항 누락 또는 잘못된 응답입니다.", null);
  }
}

/**
 * GET /diagnostics/sessions/{sid}/result — 결과 조회(소유 user 또는 토큰 일치).
 * mock: 영속된 채점 결과 반환 — 없으면 404 SESSION_NOT_FOUND(은닉과 동일 시맨틱).
 */
export async function getDiagnosisResult(
  sessionId: string,
  anonToken?: string | null
): Promise<DiagnosisResult> {
  if (IS_API) {
    const path = `/diagnostics/sessions/${encodeURIComponent(sessionId)}/result`;
    const res = await authFetch(`${API_BASE_URL}${path}`, {
      headers: diagHeaders(anonToken),
    });
    if (!res.ok) throw await readApiError(res);
    const data: unknown = await res.json();
    if (!isDiagnosisResult(data)) {
      throw new Error(`API 응답 shape 불일치: DiagnosisResult (GET ${path})`);
    }
    return data;
  }
  const result = readMockDiagResult(sessionId);
  if (!result) {
    throw new ApiError(404, "SESSION_NOT_FOUND", "진단 세션을 찾을 수 없습니다.", null);
  }
  return applyMockLock(result, mockClaimed());
}

/**
 * POST /diagnostics/sessions/{sid}/claim 🔒 — 가입/로그인 직후 익명 세션을 계정에 귀속.
 * 응답 = DiagnosisResult(claimed: true). mock: 영속 결과의 claimed만 갱신.
 */
export async function claimDiagnosis(
  sessionId: string,
  anonToken: string
): Promise<DiagnosisResult> {
  if (IS_API) {
    const path = `/diagnostics/sessions/${encodeURIComponent(sessionId)}/claim`;
    const res = await authFetch(`${API_BASE_URL}${path}`, {
      method: "POST",
      headers: JSON_HEADERS,
      body: JSON.stringify({ anon_token: anonToken }),
    });
    if (!res.ok) throw await readApiError(res);
    const data: unknown = await res.json();
    if (!isDiagnosisResult(data)) {
      throw new Error(`API 응답 shape 불일치: DiagnosisResult (POST ${path})`);
    }
    return data;
  }
  const result = readMockDiagResult(sessionId);
  if (!result) {
    throw new ApiError(404, "SESSION_NOT_FOUND", "진단 세션을 찾을 수 없습니다.", null);
  }
  return applyMockLock(result, true); // 귀속 = 잠금 해제
}

/**
 * GET /me/diagnoses 🔒 — 로그인 계정의 진단 이력(§8.7.5).
 * mock: 로컬에 남은 마지막 결과 1건을 이력처럼 보여 준다(계정 저장소가 없다).
 */
export async function getMyDiagnoses(): Promise<DiagnosisHistoryEntry[]> {
  if (IS_API) {
    const res = await authFetch(`${API_BASE_URL}/me/diagnoses`);
    if (!res.ok) throw await readApiError(res);
    const data: unknown = await res.json();
    if (!isObj(data) || !Array.isArray(data.items)) {
      throw new Error("API 응답 shape 불일치: DiagnosisHistory (GET /me/diagnoses)");
    }
    return data.items as DiagnosisHistoryEntry[];
  }
  if (typeof window === "undefined" || !mockClaimed()) return [];
  const raw = window.localStorage.getItem(MOCK_DIAG_RESULT_KEY);
  if (!raw) return [];
  try {
    const data = JSON.parse(raw) as { session_id?: string; result?: unknown };
    if (!data.session_id || !isDiagnosisResult(data.result)) return [];
    const r = data.result;
    const scored = r.subjects.filter((s) => s.total > 0);
    const weakest = scored.length
      ? scored.reduce((a, b) => (b.pct < a.pct ? b : a))
      : null;
    return [
      {
        session_id: data.session_id,
        scope: r.scope,
        scope_label: r.scope_label,
        item_count: r.item_count,
        readiness_pct: r.readiness_pct,
        weakest_subject: weakest
          ? { subject: weakest.subject, label: weakest.label, pct: weakest.pct }
          : null,
        completed_at: r.completed_at,
      },
    ];
  } catch {
    return [];
  }
}

/**
 * POST /events — 퍼널 이벤트 적재(익명 허용, 204). fire-and-forget:
 * 실패는 무음(학습/진단 흐름을 절대 막지 않는다). mock 모드/서버 렌더 = no-op.
 */
export function postEvent(
  eventType: FunnelEventType,
  properties?: Record<string, unknown>
): void {
  if (!IS_API || typeof window === "undefined") return;
  try {
    void authFetch(`${API_BASE_URL}/events`, {
      method: "POST",
      headers: JSON_HEADERS,
      body: JSON.stringify({
        event_type: eventType,
        ...(properties ? { properties } : {}),
      }),
    }).catch(() => {
      /* silent — funnel telemetry is best-effort */
    });
  } catch {
    /* silent */
  }
}

/* --------------------------------------------------- code mini dictionary */

/** GET /code-dictionary — 관리자 편집 오버라이드 맵(공개 읽기, api 모드만). */
export async function getCodeDictOverrides(): Promise<Record<string, unknown>> {
  if (!IS_API) return {};
  const res = await fetch(`${API_BASE_URL}/code-dictionary`, { cache: "no-store" });
  if (!res.ok) return {};
  const data: unknown = await res.json();
  if (!isObj(data) || !isObj(data.entries)) return {};
  return data.entries as Record<string, unknown>;
}

/** PUT /code-dictionary/{key} — 사전 항목 오버라이드 저장(content.edit 권한). */
export async function putCodeDictEntry(
  dictKey: string,
  doc: Record<string, unknown>
): Promise<void> {
  if (!IS_API) {
    throw new ApiError(0, "MOCK_MODE", "사전 편집은 API 모드에서만 가능합니다.", null);
  }
  const res = await authFetch(`${API_BASE_URL}/code-dictionary/${encodeURIComponent(dictKey)}`, {
    method: "PUT",
    headers: JSON_HEADERS,
    body: JSON.stringify({ doc }),
  });
  if (!res.ok) throw await readApiError(res);
}

/* ---------------------------------- admin diagnostics (진단 문항 검수 콘솔) */

export interface AdminDiagItemFilters {
  status?: ContentStatus;
  item_type?: DiagnosticItemType;
  q?: string; // stem 부분 일치
  /** 진단 뱅크와 레슨 퀴즈가 한 큐를 공유한다(F-QUIZ-001 계약 §5) — usage로 가른다. */
  usage?: "diagnostic" | "lesson_quiz";
  binds_lesson?: string;
}

function isAdminDiagItem(d: unknown): d is AdminDiagnosticItem {
  return (
    isObj(d) &&
    typeof d.id === "string" &&
    typeof d.item_key === "string" &&
    typeof d.item_type === "string" &&
    typeof d.difficulty === "string" &&
    typeof d.status === "string" &&
    typeof d.stem_md === "string" &&
    Array.isArray(d.options) &&
    typeof d.content_version === "number" &&
    typeof d.updated_at === "string"
  );
}

/**
 * 레슨 퀴즈(assessment.json) → 관리 항목 사상 — mock 검수 콘솔용.
 *
 * 학습자 화면과 달리 **status 무관 전체**를 넘긴다: 검수 큐는 draft를 봐야 존재
 * 이유가 있다(발행분만 보이면 검수할 게 없다). 전이 버튼은 mock에서 비활성이다.
 */
function mockLessonQuizAdminItems(): AdminDiagnosticItem[] {
  const out: AdminDiagnosticItem[] = [];
  for (const [lessonId, items] of Object.entries(LESSON_QUIZZES)) {
    for (const raw of items as unknown as Record<string, never>[]) {
      const it = raw as unknown as {
        id: string;
        item_type: DiagnosticItemType;
        difficulty: Difficulty;
        status?: ContentStatus;
        usage?: string[];
        concept_tags?: string[];
        bound_section?: string | null;
        stem_md: string;
        stimulus?: AdminDiagnosticItem["stimulus"];
        answer_format: AdminDiagnosticItem["answer_format"];
        options?: AdminDiagnosticItem["options"];
        explanation_md?: string;
        hint_md?: string | null;
        viz_ref?: string | null;
        content_version?: number;
      };
      out.push({
        id: it.id,
        item_key: it.id,
        item_type: it.item_type,
        difficulty: it.difficulty,
        status: it.status ?? "draft",
        usage: it.usage ?? ["lesson_quiz"],
        concept_tags: it.concept_tags ?? [],
        gap_tag: null,
        binds_lesson: lessonId,
        bound_section: it.bound_section ?? null,
        stem_md: it.stem_md,
        stimulus: it.stimulus ?? null,
        answer_format: it.answer_format,
        options: it.options ?? [],
        explanation_md: it.explanation_md ?? "",
        hint_md: it.hint_md ?? null,
        viz_ref: it.viz_ref ?? null,
        content_version: it.content_version ?? 1,
        updated_at: "2026-08-03T00:00:00Z",
      });
    }
  }
  return out;
}

/**
 * GET /admin/diagnostics/items?status=&item_type=&q= 🔒 — 진단 문항 관리 목록(관리 역할).
 * 응답 `{items}` 래핑을 unwrap해 배열로 반환. mock: 정적 뱅크에 동일 필터 시맨틱 적용.
 */
export async function getAdminDiagItems(
  filters: AdminDiagItemFilters = {}
): Promise<AdminDiagnosticItem[]> {
  if (IS_API) {
    const params = new URLSearchParams();
    if (filters.status) params.set("status", filters.status);
    if (filters.item_type) params.set("item_type", filters.item_type);
    if (filters.q) params.set("q", filters.q);
    if (filters.usage) params.set("usage", filters.usage);
    if (filters.binds_lesson) params.set("binds_lesson", filters.binds_lesson);
    const qs = params.toString();
    const path = `/admin/diagnostics/items${qs ? `?${qs}` : ""}`;
    const res = await authFetch(`${API_BASE_URL}${path}`, { cache: "no-store" });
    if (!res.ok) throw await readApiError(res);
    const data: unknown = await res.json();
    if (!isObj(data) || !Array.isArray(data.items) || !data.items.every(isAdminDiagItem)) {
      throw new Error(`API 응답 shape 불일치: {items: AdminDiagnosticItem[]} (GET ${path})`);
    }
    return data.items as AdminDiagnosticItem[];
  }
  const q = filters.q?.trim().toLowerCase();
  return mockLessonQuizAdminItems()
    .filter(
      (it) =>
        (!filters.status || it.status === filters.status) &&
        (!filters.item_type || it.item_type === filters.item_type) &&
        (!filters.usage || it.usage.includes(filters.usage)) &&
        (!filters.binds_lesson || it.binds_lesson === filters.binds_lesson) &&
        (!q || it.stem_md.toLowerCase().includes(q))
    )
    .sort((a, b) => a.item_key.localeCompare(b.item_key));
}

/**
 * 검수 콘솔 전용 viz 조회 🔒 — 문항의 `viz_ref`를 화면에 띄우기 위해 쓴다.
 *
 * `getViz()`를 그대로 쓸 수 없다: 그쪽은 인증 없는 `getDoc`이라 **미발행(in_review) 레슨에서
 * 404**가 난다. 수학 트랙 문항은 전부 미발행 레슨에 붙어 있어 검수 화면에서 그림이 통째로
 * 사라진다(2026-08-04). 그래서 여기서는 authFetch로 같은 엔드포인트를 부른다.
 * mock은 정적 번들이라 가시성 개념이 없어 getViz를 그대로 재사용한다.
 */
export async function getAdminLessonViz(lessonId: string): Promise<VizBundle | null> {
  if (!IS_API) return getViz(lessonId);

  const base = `${API_BASE_URL}/lessons/${encodeURIComponent(lessonId)}`;
  const res = await authFetch(`${base}/visualizations`, { cache: "no-store" });
  if (res.status === 404) return null;
  if (!res.ok) throw await readApiError(res);
  const index: unknown = await res.json();
  if (!isObj(index) || !Array.isArray(index.items)) {
    throw new Error(`API 응답 shape 불일치: viz.v1 (GET ${base}/visualizations)`);
  }
  const doc = index as unknown as VizIndexDoc;

  const assets: Record<string, string> = {};
  await Promise.all(
    doc.items.map(async (item) => {
      if (item.type === "frames") return; // 이미지 프레임 — HTML 자산이 아니다
      const r = await authFetch(`${base}/visualizations/${encodeURIComponent(item.id)}`, {
        cache: "no-store",
      });
      if (r.ok) assets[item.id] = await r.text();
    })
  );
  return { index: doc, assets, assetBaseUrl: vizAssetBaseUrl(lessonId) };
}

/**
 * PUT /admin/diagnostics/items/{item_key}/status 🔒 — 문항 상태 전이.
 * 허용 전이: draft→in_review, in_review→approved, approved→published,
 * 반려(in_review|approved→draft), 회수(published→draft). 무효 전이 = 409(ApiError).
 * mock: 읽기 전용 — MOCK_MODE ApiError.
 */
export async function putAdminDiagItemStatus(
  itemKey: string,
  status: ContentStatus
): Promise<{ item_key: string; status: ContentStatus }> {
  if (!IS_API) {
    throw new ApiError(0, "MOCK_MODE", "문항 상태 전이는 API 모드에서만 가능합니다.", null);
  }
  const path = `/admin/diagnostics/items/${encodeURIComponent(itemKey)}/status`;
  const res = await authFetch(`${API_BASE_URL}${path}`, {
    method: "PUT",
    headers: JSON_HEADERS,
    body: JSON.stringify({ status }),
  });
  if (!res.ok) throw await readApiError(res);
  const data: unknown = await res.json();
  if (!isObj(data) || typeof data.item_key !== "string" || typeof data.status !== "string") {
    throw new Error(`API 응답 shape 불일치: {item_key, status} (PUT ${path})`);
  }
  return { item_key: data.item_key, status: data.status as ContentStatus };
}

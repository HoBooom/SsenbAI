/**
 * 진단 mock 엔진 (F-DIAG-002 — api-spec §8.7).
 *
 * `DATA_SOURCE=mock`이면 백엔드 없이도 진단 퍼널이 돌아야 한다. 그래서 이 모듈은
 * **백엔드와 같은 풀·같은 규칙**을 프론트에서 재현한다 — 풀은 생성 모듈
 * `content/lesson-quizzes.ts`(저작 파일 원본), 규칙은 §8.7.2(모드별 랜덤 층화 출제)·
 * §8.7.3(과목별·강약점·로드맵)·§8.7.4(잠금 리댁션)다.
 *
 * 규칙이 백엔드와 어긋나면 mock이 api를 속이게 된다 — 셋 중 하나라도 바꿀 때는
 * `backend/app/domains/diagnostics/{service,scoring,subjects}.py`와 함께 고친다.
 *
 * 리댁션 원칙(§8.1)은 그대로다: 세션 문항에는 correct·explanation_md가 절대 없다.
 */
import type {
  AnswerFormat,
  DiagnosisAnswer,
  DiagnosisBlockReview,
  DiagnosisAreaScore,
  DiagnosisGroupScore,
  DiagnosisItem,
  DiagnosisResult,
  DiagnosisReviewItem,
  RedactedBlockPlacement,
  DiagnosisRoadmapStep,
  DiagnosisSubjectInfo,
  DiagnosisSubjectKey,
  DiagnosisSubjectScore,
  DiagnosisSubjectsResponse,
  DiagnosticItemType,
  Difficulty,
} from "@/lib/types";
import { DIAGNOSTIC_AREA_TYPES } from "@/lib/types";
import { LESSON_QUIZZES } from "@/content/lesson-quizzes";
import curriculumJson from "@/content/curriculum.json";

/* ---------------------------------------------- 과목 레지스트리 (subjects.py 대응) */

export const DIAG_SUBJECTS: {
  key: DiagnosisSubjectKey;
  label: string;
  detailEnabled: boolean;
}[] = [
  { key: "math", label: "수학 for 인공지능", detailEnabled: true },
  { key: "ml", label: "기계학습", detailEnabled: true },
  { key: "dl", label: "딥러닝", detailEnabled: false },
  { key: "llm", label: "LLM 에이전트", detailEnabled: false },
  { key: "mlops", label: "배포·운영", detailEnabled: false },
];

const SUBJECT_LABEL = new Map(DIAG_SUBJECTS.map((s) => [s.key, s.label]));
const SUBJECT_KEYS = DIAG_SUBJECTS.map((s) => s.key);
export const DIAG_LENGTHS = [15, 30] as const;
/** 진단 출제 가능한 답안 형식 — 블록 배치 포함(subjects.py POOL_FORMATS와 같아야 한다). */
const POOL_FORMATS: AnswerFormat[] = ["single_choice", "true_false", "block_placement"];

export function subjectLabel(key: string): string {
  return SUBJECT_LABEL.get(key as DiagnosisSubjectKey) ?? key;
}

export function scopeLabel(scope: string): string {
  return scope === "full" ? "전체 진단" : `${subjectLabel(scope)} 상세 진단`;
}

/* ------------------------------------------------- 커리큘럼(추천 레슨) 메타데이터 */

interface LessonMeta {
  lesson_id: string;
  title: string;
  track: string;
  level: string;
  order: number;
  learnable: boolean;
}

/**
 * 추천 후보 = 학습 가능한 레슨만(§8.4). mock 커리큘럼의 status가 근거이고,
 * 백엔드 개발 게이트(diag_include_in_review)와 맞추려고 in_review까지 후보로 본다.
 */
const LESSON_META: Map<string, LessonMeta> = (() => {
  const map = new Map<string, LessonMeta>();
  let order = 0;
  const doc = curriculumJson as {
    tracks: {
      id: string;
      levels: { level?: string; lessons: { slug: string; title: string; status: string }[] }[];
    }[];
  };
  for (const track of doc.tracks) {
    for (const level of track.levels) {
      for (const lesson of level.lessons) {
        const id = `${track.id}.${lesson.slug}`;
        map.set(id, {
          lesson_id: id,
          title: lesson.title,
          track: track.id,
          level: level.level ?? "L1",
          order: order++,
          learnable: lesson.status === "published" || lesson.status === "in_review",
        });
      }
    }
  }
  return map;
})();

function learnableLesson(lessonId: string | null): LessonMeta | null {
  if (!lessonId) return null;
  const meta = LESSON_META.get(lessonId);
  return meta && meta.learnable ? meta : null;
}

/* --------------------------------------------------------------- 출제 풀 */

interface MockOption {
  id: string;
  body_md: string;
  correct?: boolean;
  explanation_md?: string;
}

interface MockItem {
  id: string; // mock에서는 item_key가 곧 id다(서버 UUID 대체)
  item_key: string;
  subject: DiagnosisSubjectKey;
  binds_lesson: string | null;
  item_type: DiagnosticItemType;
  difficulty: Difficulty;
  answer_format: AnswerFormat;
  stem_md: string;
  stimulus: { code: string; language: string; intentional_error?: boolean } | null;
  options: MockOption[];
  block_placement: RawBlockPlacement | null;
  explanation_md: string;
  gap_tag: string | null;
  concept_tags: string[];
}

/** 저작 파일의 블록 배치 원본(정답 포함) — mock은 이걸 로컬에서만 쥐고 있는다. */
interface RawBlockPlacement {
  full_solution: string;
  slots: { id: string; answer: string; note?: string }[];
  block_split: { blocks: string[] };
  distractors?: string[];
  static_output?: string;
}

/** 문항의 과목 — binds_lesson 트랙 접두사 우선, 없으면 concept_tags[0] (§8.7.1). */
function subjectOf(bindsLesson: string | null, tags: string[]): DiagnosisSubjectKey | null {
  for (const source of [bindsLesson, tags[0]]) {
    if (!source || !source.includes(".")) continue;
    const prefix = source.split(".")[0] as DiagnosisSubjectKey;
    if (SUBJECT_KEYS.includes(prefix)) return prefix;
  }
  return null;
}

/**
 * 저작 파일 원본 → 출제 풀. 백엔드 `_pool_rows`와 같은 필터다 —
 * published + POOL_FORMATS(선택형 + 블록 배치).
 * `usage`는 거르지 않는다: 레슨 점검 문항과 진단 뱅크가 하나의 풀이다.
 */
const POOL: MockItem[] = (() => {
  const items: MockItem[] = [];
  for (const [lessonId, rawItems] of Object.entries(LESSON_QUIZZES)) {
    for (const raw of rawItems) {
      const r = raw as Record<string, unknown>;
      if (r.status !== "published") continue;
      const format = r.answer_format as AnswerFormat;
      if (!POOL_FORMATS.includes(format)) continue;
      const tags = (r.concept_tags as string[]) ?? [];
      // 저작 파일의 binds_lesson은 미저작 레슨을 가리키는 예약 id일 수 있다 —
      // 백엔드 시드가 그런 값을 비우므로 여기서도 같게 맞춘다(§8.7.1).
      const binds = LESSON_META.has(lessonId) ? lessonId : null;
      const subject = subjectOf(lessonId, tags);
      if (!subject) continue;
      items.push({
        id: r.id as string,
        item_key: r.id as string,
        subject,
        binds_lesson: binds,
        item_type: r.item_type as DiagnosticItemType,
        difficulty: (r.difficulty as Difficulty) ?? "medium",
        answer_format: format,
        stem_md: r.stem_md as string,
        stimulus:
          (r.stimulus as MockItem["stimulus"]) ?? null,
        options: (r.options as MockOption[]) ?? [],
        block_placement: (r.block_placement as RawBlockPlacement) ?? null,
        explanation_md: (r.explanation_md as string) ?? "",
        gap_tag: (r.gap_tag as string) ?? null,
        concept_tags: tags,
      });
    }
  }
  return items;
})();

const BY_ID = new Map(POOL.map((i) => [i.id, i]));

function poolFor(subject: string): MockItem[] {
  return POOL.filter((i) => i.subject === subject);
}

/* ------------------------------------------------------ 표집 (service.py 대응) */

function shuffled<T>(list: T[]): T[] {
  const out = [...list];
  for (let i = out.length - 1; i > 0; i -= 1) {
    const j = Math.floor(Math.random() * (i + 1));
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
}

/** 전체 진단의 과목별 몫 — 균등 분할 + 나머지는 풀이 큰 과목부터 + 부족분 재배분. */
function allocate(length: number, sizes: Record<string, number>): Record<string, number> {
  const subs = SUBJECT_KEYS.filter((k) => (sizes[k] ?? 0) > 0);
  if (subs.length === 0) return {};
  const base = Math.floor(length / subs.length);
  const rem = length % subs.length;
  const quota: Record<string, number> = {};
  subs.forEach((k) => {
    quota[k] = base;
  });
  [...subs].sort((a, b) => sizes[b] - sizes[a]).slice(0, rem).forEach((k) => {
    quota[k] += 1;
  });

  let deficit = 0;
  subs.forEach((k) => {
    if (quota[k] > sizes[k]) {
      deficit += quota[k] - sizes[k];
      quota[k] = sizes[k];
    }
  });
  while (deficit > 0) {
    const room = subs.filter((k) => quota[k] < sizes[k]);
    if (room.length === 0) break;
    room.sort((a, b) => sizes[b] - quota[b] - (sizes[a] - quota[a]));
    for (const k of room) {
      quota[k] += 1;
      deficit -= 1;
      if (deficit === 0) break;
    }
  }
  return quota;
}

/** 비어 있지 않은 통을 한 개씩 돌아가며 뽑는다 — 큰 통이 독식하지 않는다. */
function roundRobin<T>(buckets: T[][], n: number): T[] {
  const live = shuffled(buckets.filter((b) => b.length > 0)).map((b) => [...b]);
  const picked: T[] = [];
  while (picked.length < n && live.some((b) => b.length > 0)) {
    for (const bucket of live) {
      const next = bucket.shift();
      if (next !== undefined) picked.push(next);
      if (picked.length === n) return picked;
    }
  }
  return picked;
}

function groupBy<T>(rows: T[], key: (r: T) => string): T[][] {
  const groups = new Map<string, T[]>();
  for (const row of rows) {
    const k = key(row);
    const bucket = groups.get(k);
    if (bucket) bucket.push(row);
    else groups.set(k, [row]);
  }
  return [...groups.values()];
}

/**
 * 2단 층화 표집 — **유형(item_type)을 먼저** 고루 나누고, 유형 안에서 장을 고루 나눈다.
 * 장만 층화하면 풀 구성이 그대로 유형 분포가 되어 개념 문항만 잔뜩 나온다(§8.7.2).
 * 백엔드 `service._sample_stratified`와 같은 규칙이어야 한다.
 */
function sampleStratified(rows: MockItem[], n: number): MockItem[] {
  const typeBuckets = groupBy(rows, (r) => r.item_type).map((members) =>
    roundRobin(
      groupBy(members, (r) => r.binds_lesson ?? r.concept_tags[0] ?? r.subject).map(shuffled),
      members.length
    )
  );
  return roundRobin(typeBuckets, n);
}

/** 정답을 지운 블록 배치 — 서버 `_redact_block_placement`와 같은 규칙(§8.7.7). */
function redactBlockPlacement(bp: RawBlockPlacement | null): RedactedBlockPlacement | null {
  if (!bp) return null;
  const full = bp.full_solution ?? "";
  const masked: string[] = [];
  const slots: RedactedBlockPlacement["slots"] = [];
  let cursor = 0;
  bp.slots.forEach((slot, idx) => {
    const answer = slot.answer ?? "";
    const indent = answer.slice(0, answer.length - answer.trimStart().length);
    const token = `${indent}{{slot${idx}}}`;
    const at = answer ? full.indexOf(answer, cursor) : -1;
    if (at !== -1) {
      masked.push(full.slice(cursor, at), token);
      cursor = at + answer.length;
    }
    slots.push({ id: slot.id, token, note: slot.note ?? null });
  });
  masked.push(full.slice(cursor));
  return {
    masked_solution: masked.join(""),
    slots,
    blocks: shuffled([...bp.block_split.blocks, ...(bp.distractors ?? [])]),
    has_distractors: Boolean(bp.distractors?.length),
  };
}

/* ------------------------------------------ 세션 시작 (mock startDiagnosis 본체) */

/** 세션별 출제 목록 — 채점 시 item_id로 되찾으므로 scope만 기억하면 된다. */
const SCOPE_KEY = "ssenbai:diag.mockScope";

function rememberScope(sessionId: string, scope: string): void {
  if (typeof window === "undefined") return;
  window.localStorage.setItem(SCOPE_KEY, JSON.stringify({ session_id: sessionId, scope }));
}

export function recallScope(sessionId: string): string {
  if (typeof window === "undefined") return "full";
  try {
    const raw = window.localStorage.getItem(SCOPE_KEY);
    if (!raw) return "full";
    const d = JSON.parse(raw) as { session_id?: string; scope?: string };
    return d.session_id === sessionId && typeof d.scope === "string" ? d.scope : "full";
  } catch {
    return "full";
  }
}

export function mockSubjectAvailability(): DiagnosisSubjectsResponse {
  const lengthsFor = (available: number) => DIAG_LENGTHS.filter((n) => available >= n);
  const subjects: DiagnosisSubjectInfo[] = DIAG_SUBJECTS.map((s) => {
    const available = poolFor(s.key).length;
    return {
      subject: s.key,
      label: s.label,
      detail_enabled: s.detailEnabled,
      available,
      lengths: s.detailEnabled ? [...lengthsFor(available)] : [],
    };
  });
  const total = subjects.reduce((sum, s) => sum + s.available, 0);
  return { subjects, full: { available: total, lengths: [...lengthsFor(total)] } };
}

/** 리댁션 문항(§8.1·§8.7.7) — correct·explanation_md·슬롯 정답은 여기 절대 없다. */
function toSessionItem(item: MockItem): DiagnosisItem {
  return {
    id: item.id,
    item_key: item.item_key,
    item_type: item.item_type,
    difficulty: item.difficulty,
    stem_md: item.stem_md,
    stimulus: item.stimulus,
    answer_format: item.answer_format,
    options: item.options.map((o) => ({ id: o.id, body_md: o.body_md })),
    block_placement:
      item.answer_format === "block_placement"
        ? redactBlockPlacement(item.block_placement)
        : null,
  };
}

export function startMockDiagnosis(
  scope: string,
  length: number
): { session_id: string; anon_token: string; scope: string; scope_label: string; item_count: number; items: DiagnosisItem[] } {
  const quotas =
    scope === "full"
      ? allocate(
          length,
          Object.fromEntries(SUBJECT_KEYS.map((k) => [k, poolFor(k).length]))
        )
      : { [scope]: Math.min(length, poolFor(scope).length) };

  let picked: MockItem[] = [];
  for (const [subject, quota] of Object.entries(quotas)) {
    picked = picked.concat(sampleStratified(poolFor(subject), quota));
  }
  picked = shuffled(picked);

  const rand = Math.random().toString(36).slice(2, 10);
  const sessionId = `mock-diag-${Date.now().toString(36)}-${rand}`;
  rememberScope(sessionId, scope);
  return {
    session_id: sessionId,
    anon_token: `dgmock_${rand}`,
    scope,
    scope_label: scopeLabel(scope),
    item_count: picked.length,
    items: picked.map(toSessionItem),
  };
}

/* ------------------------------------------------ 채점 (scoring.py + service.py) */

function pct(correct: number, total: number): number {
  return total ? Math.round((100 * correct) / total) : 0;
}

interface GroupAcc {
  key: string;
  label: string;
  subject: DiagnosisSubjectKey;
  correct: number;
  total: number;
}

/**
 * 로컬 결정론 채점 — api-spec §8.4·§8.7.3과 동일 규칙.
 *
 * 항상 **전문**을 만든다. 잠금(§8.7.4)은 내보낼 때 `applyMockLock`이 건다 —
 * 백엔드가 result JSONB에 전문을 저장하고 응답에서만 지우는 것과 같은 사상이다.
 */
export function scoreDiagnosis(answers: DiagnosisAnswer[], scope = "full"): DiagnosisResult {
  const claimed = true;
  const items = answers.map((a) => BY_ID.get(a.item_id));
  if (items.some((i) => !i)) throw new Error("ANSWERS_INVALID");
  const givenOf = new Map(answers.map((a) => [a.item_id, a]));

  const areaAcc = new Map<DiagnosticItemType, { correct: number; total: number }>(
    DIAGNOSTIC_AREA_TYPES.map((t) => [t, { correct: 0, total: 0 }])
  );
  const subjectAcc = new Map<DiagnosisSubjectKey, { correct: number; total: number }>();
  const groupAcc = new Map<string, GroupAcc>();
  const review: DiagnosisReviewItem[] = [];
  let nCorrect = 0;

  for (const item of items as MockItem[]) {
    const given = givenOf.get(item.id)!;
    const isBlock = item.answer_format === "block_placement";

    let chosen: MockOption;
    let correctOpt: MockOption | undefined;
    let blockReview: DiagnosisBlockReview | null = null;
    let isCorrect: boolean;
    if (isBlock) {
      const placed = given.slot_values ?? {};
      const slots = (item.block_placement?.slots ?? []).map((s) => ({
        slot_id: s.id,
        placed: placed[s.id] ?? null,
        correct: placed[s.id] === s.answer,
        answer: s.answer,
        note: s.note,
      }));
      isCorrect = slots.length > 0 && slots.every((s) => s.correct);
      blockReview = {
        slots,
        solution: item.block_placement?.full_solution ?? "",
        static_output: item.block_placement?.static_output ?? null,
      };
      chosen = { id: "blocks", body_md: "" };
    } else {
      const found = item.options.find((o) => o.id === given.option_id);
      correctOpt = item.options.find((o) => o.correct === true);
      if (!found || !correctOpt) throw new Error("ANSWERS_INVALID");
      chosen = found;
      isCorrect = found.id === correctOpt.id;
    }
    if (isCorrect) nCorrect += 1;

    const area = areaAcc.get(item.item_type); // concept_check은 6영역 밖 — 준비도에만 센다
    if (area) {
      area.total += 1;
      if (isCorrect) area.correct += 1;
    }

    const sAcc = subjectAcc.get(item.subject) ?? { correct: 0, total: 0 };
    sAcc.total += 1;
    if (isCorrect) sAcc.correct += 1;
    subjectAcc.set(item.subject, sAcc);

    const groupKey = item.binds_lesson ?? item.subject;
    const meta = LESSON_META.get(groupKey);
    const g =
      groupAcc.get(groupKey) ??
      {
        key: groupKey,
        label: meta ? meta.title : subjectLabel(item.subject),
        subject: item.subject,
        correct: 0,
        total: 0,
      };
    g.total += 1;
    if (isCorrect) g.correct += 1;
    groupAcc.set(groupKey, g);

    const lesson = learnableLesson(item.binds_lesson);
    const entry: DiagnosisReviewItem = {
      item_id: item.id,
      item_type: item.item_type,
      answer_format: item.answer_format,
      stem_md: item.stem_md,
      correct: isCorrect,
      chosen_option: { id: chosen.id, body_md: chosen.body_md },
      block_review: blockReview,
      gap_tag: isCorrect ? null : item.gap_tag ?? item.concept_tags[0] ?? null,
      recommended_lesson: lesson
        ? { lesson_id: lesson.lesson_id, title: lesson.title }
        : null,
    };
    // 잠금 대상은 **오답 문항의 해설·정답**뿐이다(§8.7.4) — 맞힌 문항은 무료 공개.
    if (claimed || isCorrect) {
      entry.chosen_option.explanation_md = chosen.explanation_md ?? "";
      if (correctOpt) entry.correct_option = { id: correctOpt.id, body_md: correctOpt.body_md };
      entry.explanation_md = item.explanation_md;
    }
    review.push(entry);
  }

  const areas: DiagnosisAreaScore[] = DIAGNOSTIC_AREA_TYPES.map((t) => {
    const acc = areaAcc.get(t)!;
    return {
      item_type: t,
      label: AREA_LABELS[t],
      correct: acc.correct,
      total: acc.total,
      pct: pct(acc.correct, acc.total),
    };
  });

  const subjects: DiagnosisSubjectScore[] = DIAG_SUBJECTS.filter((s) =>
    subjectAcc.has(s.key)
  ).map((s) => {
    const acc = subjectAcc.get(s.key)!;
    return {
      subject: s.key,
      label: s.label,
      correct: acc.correct,
      total: acc.total,
      pct: pct(acc.correct, acc.total),
    };
  });

  const groups: DiagnosisGroupScore[] = [...groupAcc.values()].map((g) => ({
    ...g,
    pct: pct(g.correct, g.total),
  }));
  const strengths = groups
    .filter((g) => g.total >= 2 && g.pct >= 70)
    .sort((a, b) => b.pct - a.pct || b.total - a.total)
    .slice(0, 4);
  const weaknesses = groups
    .filter((g) => g.pct < 70)
    .sort(
      (a, b) => a.pct - b.pct || b.total - b.correct - (a.total - a.correct)
    )
    .slice(0, 5);

  const roadmap = buildRoadmap(review, items as MockItem[]);
  const recommendedStart = (() => {
    for (const step of roadmap) {
      const meta = learnableLesson(step.lesson_id);
      if (meta) {
        return {
          lesson_id: meta.lesson_id,
          title: meta.title,
          track: meta.track,
          level: meta.level,
        };
      }
    }
    return null;
  })();

  return {
    readiness_pct: pct(nCorrect, items.length),
    areas,
    review,
    recommended_start: recommendedStart,
    claimed,
    completed_at: new Date().toISOString(),
    scope,
    scope_label: scopeLabel(scope),
    item_count: items.length,
    subjects,
    strengths,
    weaknesses,
    roadmap,
    locked: false,
    locked_fields: [],
    locked_counts: { explanations: 0, roadmap_steps: 0 },
  };
}

/**
 * 열람 게이트(§8.7.4) — 비귀속이면 오답 해설·정답·로드맵을 **지우고** 가려진 개수만 남긴다.
 * 서버 `service._apply_lock`과 같은 규칙이다(맞힌 문항의 해설은 잠금 대상이 아니다).
 */
export function applyMockLock(result: DiagnosisResult, claimed: boolean): DiagnosisResult {
  if (claimed) {
    return {
      ...result,
      claimed: true,
      locked: false,
      locked_fields: [],
      locked_counts: { explanations: 0, roadmap_steps: 0 },
    };
  }
  let hidden = 0;
  const review = result.review.map((entry) => {
    if (entry.correct) return entry;
    hidden += 1;
    const { correct_option: _c, explanation_md: _e, ...rest } = entry;
    const { explanation_md: _ce, ...chosen } = entry.chosen_option;
    return { ...rest, chosen_option: chosen } as DiagnosisReviewItem;
  });
  return {
    ...result,
    review,
    roadmap: [],
    recommended_start: null,
    claimed: false,
    locked: true,
    locked_fields: [
      "review.wrong.explanation",
      "review.wrong.correct_option",
      "roadmap",
    ],
    locked_counts: { explanations: hidden, roadmap_steps: result.roadmap.length },
  };
}

/** 오답을 학습 단위로 묶어 순서를 매긴다 — service._build_roadmap과 같은 규칙. */
function buildRoadmap(
  review: DiagnosisReviewItem[],
  items: MockItem[]
): DiagnosisRoadmapStep[] {
  interface Bucket {
    lesson_id: string | null;
    title: string;
    subject: DiagnosisSubjectKey;
    wrong_count: number;
    gap_tags: string[];
  }
  const buckets = new Map<string, Bucket>();
  review.forEach((entry, idx) => {
    if (entry.correct) return;
    const item = items[idx];
    const lesson = entry.recommended_lesson;
    const key = lesson ? lesson.lesson_id : item.subject;
    const bucket =
      buckets.get(key) ??
      {
        lesson_id: lesson ? lesson.lesson_id : null,
        title: lesson ? lesson.title : subjectLabel(item.subject),
        subject: item.subject,
        wrong_count: 0,
        gap_tags: [],
      };
    bucket.wrong_count += 1;
    if (entry.gap_tag && !bucket.gap_tags.includes(entry.gap_tag)) {
      bucket.gap_tags.push(entry.gap_tag);
    }
    buckets.set(key, bucket);
  });

  const FAR = 10 ** 6;
  return [...buckets.values()]
    .sort((a, b) => {
      if (b.wrong_count !== a.wrong_count) return b.wrong_count - a.wrong_count;
      const oa = a.lesson_id ? LESSON_META.get(a.lesson_id)?.order ?? FAR : FAR;
      const ob = b.lesson_id ? LESSON_META.get(b.lesson_id)?.order ?? FAR : FAR;
      return oa - ob;
    })
    .slice(0, 5)
    .map((b, i) => {
      const meta = b.lesson_id ? LESSON_META.get(b.lesson_id) : undefined;
      const tags = b.gap_tags.slice(0, 3);
      const tail = tags.length ? ` — ${tags.join(", ")}` : "";
      return {
        step: i + 1,
        lesson_id: b.lesson_id,
        title: b.title,
        track: meta?.track ?? null,
        subject: b.subject,
        level: meta?.level ?? null,
        wrong_count: b.wrong_count,
        gap_tags: tags,
        reason: b.lesson_id
          ? `오답 ${b.wrong_count}개가 이 장의 개념에서 나왔습니다${tail}`
          : `오답 ${b.wrong_count}개가 이 과목에서 나왔습니다${tail} (학습 콘텐츠 준비 중)`,
      };
    });
}

/** 서버 제공 한글 영역명(프론트 하드코딩 금지 원칙의 mock측 원본 — scoring.py와 동일). */
const AREA_LABELS: Record<DiagnosticItemType, string> = {
  math_model_link: "수학-모델 연결",
  code_reading: "코드 읽기",
  data_eval_judgment: "데이터·평가 판단",
  ai_code_verification: "AI 코드 검증",
  next_prompt_choice: "다음 프롬프트 선택",
  pipeline_judgment: "실무 파이프라인 판단",
  concept_check: "개념 이해 확인",
};

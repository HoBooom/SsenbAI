"use client";

import { useEffect, useMemo, useState, type ReactNode } from "react";
import Link from "next/link";
import type { Curriculum, LessonRef, TrackId } from "@/lib/types";
import { getProgress } from "@/lib/api";
import { DATA_SOURCE } from "@/lib/config";
import { AUTH_EVENT, getStoredUser } from "@/lib/auth";

/** 미발행(in_review) 콘텐츠를 미리 볼 수 있는 검수 역할 */
const REVIEWER_ROLES = new Set(["instructor", "org_admin", "super_admin"]);

/* 진행 상태 3단계 (F-CURR-001): 시작하지 않음 → 공부 중 → 완료됨 */
type DotState = "done" | "studying" | "idle";

const LEGEND: { label: string; state: DotState }[] = [
  { label: "시작하지 않음", state: "idle" },
  { label: "공부 중", state: "studying" },
  { label: "완료됨", state: "done" },
];

function dotClass(state: DotState): string {
  switch (state) {
    case "done":
      return "bg-success";
    case "studying":
      return "border-2 border-success bg-canvas";
    default:
      return "bg-dot-idle";
  }
}

function Dot({ state, size = 13 }: { state: DotState; size?: number }) {
  return (
    <span
      className={`inline-block rounded-full ${dotClass(state)}`}
      style={{ width: size, height: size }}
    />
  );
}

function Chevron({ open }: { open: boolean }) {
  return (
    <svg
      width="14"
      height="14"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2.5"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden
      className={`shrink-0 text-faint transition-transform duration-150 ${open ? "rotate-90" : ""}`}
    >
      <path d="m9 6 6 6-6 6" />
    </svg>
  );
}

function prereqsMet(prereqs: string[], trackId: TrackId, completed: Set<string>): boolean {
  return prereqs.every((p) => {
    const id = p.includes(".") ? p : `${trackId}.${p}`;
    return completed.has(id);
  });
}

function dotsFor(lesson: LessonRef, done: boolean, studying: boolean): DotState[] {
  const n = lesson.is_model_lesson ? 5 : 3;
  if (done) return Array(n).fill("done");
  const arr: DotState[] = Array(n).fill("idle");
  if (studying) arr[0] = "studying";
  return arr;
}

/** progress.cell_states 키("{lesson_id}::{cell_id}") → 공부 중 레슨 집합(완료 제외). */
function studyingFrom(cellStateKeys: string[], completed: Set<string>): Set<string> {
  const s = new Set<string>();
  for (const key of cellStateKeys) {
    const lessonId = key.split("::")[0];
    if (lessonId && !completed.has(lessonId)) s.add(lessonId);
  }
  return s;
}

/* ---- 접이식 챕터 행 (전 트랙 공용) — 접힘=목차+한 줄 개요, 펼침=상세 ---- */

function ChapterRow({
  rowKey,
  no,
  lesson,
  expanded,
  onToggle,
  badges,
  dots,
  onTagClick,
  linkSubTopics = false,
}: {
  rowKey: string;
  no: number;
  lesson: LessonRef;
  expanded: boolean;
  onToggle: (key: string) => void;
  badges?: ReactNode;
  dots?: DotState[];
  onTagClick?: (tag: string) => void;
  /** true면 세부 목차를 학습 페이지 해당 섹션(#concept-N)으로 링크 */
  linkSubTopics?: boolean;
}) {
  const hasDetails =
    !!lesson.sub_topics?.length ||
    !!lesson.key_concepts?.length ||
    !!lesson.ai_links?.length ||
    !!lesson.tags?.length;

  return (
    <div className="border-b border-border-soft py-3">
      <div className="flex w-full items-center gap-2.5">
        <button
          type="button"
          onClick={() => onToggle(rowKey)}
          aria-expanded={expanded}
          className="flex min-w-0 flex-1 items-center gap-2.5 text-left"
        >
          <Chevron open={expanded} />
          <h3 className="m-0 min-w-0 truncate text-[15px] font-bold text-ink">
            {no}. {lesson.title}
          </h3>
        </button>
        {badges}
        <span className="flex shrink-0 items-center gap-1.5">
          {dots?.map((d, j) => <Dot key={j} state={d} />)}
        </span>
      </div>

      <p
        className={`mb-0 ml-[26px] mt-1 max-w-[640px] text-[13px] leading-relaxed text-faint ${
          expanded ? "" : "line-clamp-1"
        }`}
      >
        {lesson.description}
      </p>

      {expanded && hasDetails && (
        <div className="ml-[26px] mt-2.5 flex flex-col gap-2.5">
          {/* 세부 목차 — 열람 가능하면 각 항목이 학습 페이지 해당 섹션으로 연결(hover 하이라이트) */}
          {!!lesson.sub_topics?.length && (
            <ol className="m-0 flex list-none flex-col gap-0.5 p-0">
              {lesson.sub_topics.map((st, i) =>
                linkSubTopics ? (
                  <li key={st.title}>
                    <Link
                      href={`/lessons/${rowKey}#concept-${i + 1}`}
                      className="group -mx-2 flex items-center gap-2.5 rounded-md px-2 py-1 transition-colors hover:bg-accent-surface"
                    >
                      <span className="inline-flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-surface-muted text-[10.5px] font-bold text-muted transition-colors group-hover:bg-primary group-hover:text-on-dark">
                        {i + 1}
                      </span>
                      <span className="min-w-0 text-[13.5px] font-medium leading-snug text-ink transition-colors group-hover:text-primary">
                        {st.title}
                      </span>
                      <span className="ml-auto shrink-0 pl-2 text-[12px] font-bold text-primary opacity-0 transition-opacity group-hover:opacity-100">
                        학습하기 →
                      </span>
                    </Link>
                  </li>
                ) : (
                  <li key={st.title} className="flex items-center gap-2.5 py-1">
                    <span className="inline-flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-surface-muted text-[10.5px] font-bold text-muted">
                      {i + 1}
                    </span>
                    <span className="min-w-0 text-[13.5px] font-medium leading-snug text-ink">
                      {st.title}
                    </span>
                  </li>
                )
              )}
            </ol>
          )}
          {!!lesson.key_concepts?.length && (
            <div className="flex flex-wrap gap-1.5">
              {lesson.key_concepts.map((c) => (
                <code
                  key={c}
                  className="rounded-[6px] bg-code-inline px-1.5 py-0.5 font-mono text-[11.5px] text-strong"
                >
                  {c}
                </code>
              ))}
            </div>
          )}
          {!!lesson.ai_links?.length && (
            <p className="m-0 text-[12.5px] leading-relaxed text-faint">
              <span className="font-semibold text-muted">연결되는 AI 개념</span> ·{" "}
              {lesson.ai_links.join(" · ")}
            </p>
          )}
          {!!lesson.tags?.length && (
            <div className="flex flex-wrap gap-1.5">
              {lesson.tags.map((t) => (
                <button
                  key={t}
                  type="button"
                  onClick={() => onTagClick?.(t)}
                  className="rounded-pill bg-accent-surface px-2 py-0.5 text-[11px] font-semibold text-primary"
                  title={`#${t} 챕터만 보기`}
                >
                  #{t}
                </button>
              ))}
            </div>
          )}
        </div>
      )}
      {/* 레슨 본문 저작(F-CONTENT) 후에는 sub_topics가 실제 섹션/셀 링크로 승격된다 */}
    </div>
  );
}

/** 전체 펴기 / 전체 접기 (현재 트랙의 챕터 대상) */
function ExpandControls({
  onExpandAll,
  onCollapseAll,
}: {
  onExpandAll: () => void;
  onCollapseAll: () => void;
}) {
  return (
    <span className="inline-flex items-center gap-2 text-[12px] font-semibold">
      <button type="button" onClick={onExpandAll} className="text-primary hover:underline">
        전체 펴기
      </button>
      <span className="text-hairline">|</span>
      <button type="button" onClick={onCollapseAll} className="text-muted hover:underline">
        전체 접기
      </button>
    </span>
  );
}

export function CurriculumBrowser({
  curriculum,
  completedIds,
  studyingIds,
  openableIds,
}: {
  curriculum: Curriculum;
  completedIds: string[];
  studyingIds: string[];
  openableIds: string[];
}) {
  const [completed, setCompleted] = useState<Set<string>>(() => new Set(completedIds));
  const [studying, setStudying] = useState<Set<string>>(() => new Set(studyingIds));
  useEffect(() => {
    if (DATA_SOURCE !== "api") return;
    let alive = true;
    void getProgress().then((p) => {
      if (!alive) return;
      const done = new Set(p.completed_lessons);
      setCompleted(done);
      setStudying(studyingFrom(Object.keys(p.cell_states), done));
    });
    return () => {
      alive = false;
    };
  }, []);

  // 검수 역할(api 모드)은 in_review 레슨도 열람 가능 — 서버 계산 openableIds에 합집합
  const [previewer, setPreviewer] = useState(false);
  useEffect(() => {
    if (DATA_SOURCE !== "api") return;
    const sync = () => {
      const u = getStoredUser();
      setPreviewer(!!u && REVIEWER_ROLES.has(u.role));
    };
    sync();
    window.addEventListener(AUTH_EVENT, sync);
    return () => window.removeEventListener(AUTH_EVENT, sync);
  }, []);

  const openableSet = new Set(openableIds);
  const [selected, setSelected] = useState<TrackId>("cv");
  const [tag, setTag] = useState<string>("ALL");
  const [expanded, setExpanded] = useState<Set<string>>(new Set());

  function selectTrack(id: TrackId) {
    setSelected(id);
    setTag("ALL");
    setExpanded(new Set()); // 트랙 전환 시 전부 접힘
  }
  function selectTag(t: string) {
    setTag(t);
    setExpanded(new Set()); // 필터 변경 시 전부 접힘
  }
  function toggle(key: string) {
    setExpanded((prev) => {
      const next = new Set(prev);
      if (next.has(key)) next.delete(key);
      else next.add(key);
      return next;
    });
  }

  const track = curriculum.tracks.find((t) => t.id === selected) ?? curriculum.tracks[0];
  const lessonCount = (t: (typeof curriculum.tracks)[number]) =>
    t.levels.reduce((sum, l) => sum + l.lessons.length, 0);

  const chapters = track.levels.flatMap((level) =>
    level.lessons.map((lesson) => {
      const id = `${track.id}.${lesson.slug}`;
      const done = completed.has(id);
      const openable =
        openableSet.has(id) || (previewer && lesson.status === "in_review");
      const unlocked = prereqsMet(lesson.prerequisites, track.id, completed);
      return { level, lesson, id, done, openable, unlocked };
    })
  );

  const isMath = track.id === "math";
  const mathTags = useMemo(() => {
    const seen: string[] = [];
    for (const ch of chapters) for (const t of ch.lesson.tags ?? []) if (!seen.includes(t)) seen.push(t);
    return seen;
  }, [chapters]);
  const visibleChapters =
    isMath && tag !== "ALL" ? chapters.filter((ch) => ch.lesson.tags?.includes(tag)) : chapters;

  const allKeys = chapters.map((ch) => ch.id);

  return (
    <div className="mx-auto max-w-[1200px] px-6 pb-24 pt-8">
      {/* 페이지 제목/설명은 생략 — 상단 서브내비 "커리큘럼"이 이미 위치를 알려준다 */}
      <div className="flex flex-col lg:flex-row lg:items-start">
        {/* subject sidebar — vertical on lg+, horizontal scroller below */}
        <div className="ssb-scroll flex w-full gap-3.5 self-start overflow-x-auto pb-3 lg:sticky lg:top-6 lg:max-h-[calc(100vh-48px)] lg:w-auto lg:flex-[0_0_340px] lg:flex-col lg:overflow-y-auto lg:pb-0 lg:pr-6">
          {curriculum.tracks.map((t) => {
            const on = t.id === selected;
            return (
              <button
                key={t.id}
                onClick={() => selectTrack(t.id)}
                className={`w-[208px] shrink-0 rounded-card border px-[18px] py-4 text-center transition-transform duration-100 active:scale-[0.985] lg:w-full ${
                  on
                    ? "border-primary bg-primary text-on-dark shadow-card-sel"
                    : "border-hairline bg-canvas text-ink shadow-card-idle"
                }`}
              >
                <div className={`text-[12px] font-medium ${on ? "text-white/80" : "text-faint"}`}>
                  {t.id.toUpperCase()} · {lessonCount(t)}개 레슨
                </div>
                <div className={`mt-1 text-[18px] font-bold ${on ? "text-on-dark" : "text-ink"}`}>
                  {t.title}
                </div>
              </button>
            );
          })}
        </div>

        {/* chapters */}
        <div className="ssb-scroll w-full min-w-0 self-start border-hairline pt-6 lg:sticky lg:top-6 lg:max-h-[calc(100vh-48px)] lg:w-auto lg:flex-[1_1_520px] lg:overflow-y-auto lg:border-l lg:pl-10 lg:pr-2 lg:pt-0">
          <div className="flex flex-wrap items-start justify-between gap-x-4 gap-y-2">
            <div>
              <h2 className="m-0 text-[22px] text-ink">Chapters</h2>
              <p className="mt-1 text-[13px] text-faint">
                {track.title} · {lessonCount(track)}개 레슨
              </p>
            </div>
            <div className="flex flex-col items-end gap-1.5 pt-1">
              <div className="flex flex-wrap gap-3.5">
                {LEGEND.map((lg) => (
                  <span key={lg.label} className="inline-flex items-center gap-1.5 text-[12px] text-muted">
                    <Dot state={lg.state} size={12} />
                    {lg.label}
                  </span>
                ))}
              </div>
              <ExpandControls
                onExpandAll={() => setExpanded(new Set(allKeys))}
                onCollapseAll={() => setExpanded(new Set())}
              />
            </div>
          </div>

          {/* math 전용: 태그 필터 바 (참조: ai_math_curriculum_filter.html) */}
          {isMath && (
            <div className="mt-4 flex flex-wrap items-center gap-2">
              {["ALL", ...mathTags].map((t) => {
                const on = t === tag;
                return (
                  <button
                    key={t}
                    type="button"
                    onClick={() => selectTag(t)}
                    className={`rounded-pill border px-3 py-[5px] text-[12.5px] font-bold transition-colors ${
                      on
                        ? "border-primary bg-primary text-on-dark"
                        : "border-border-chip bg-canvas text-strong hover:border-primary"
                    }`}
                  >
                    #{t}
                  </button>
                );
              })}
              <span className="ml-auto whitespace-nowrap text-[12.5px] text-faint">
                {visibleChapters.length}/{chapters.length}개 표시
              </span>
            </div>
          )}

          <div className="mt-3 flex flex-col">
            {visibleChapters.map((ch) => {
              const no = chapters.indexOf(ch) + 1;
              const clickable = ch.openable && ch.unlocked;
              const badges = (
                <span className="flex shrink-0 flex-wrap items-center gap-2">
                  {isMath && !ch.openable ? (
                    <span className="rounded-pill bg-surface-muted px-2 py-0.5 text-[10.5px] font-semibold text-faint">
                      준비 중
                    </span>
                  ) : (
                    <span className="rounded-pill bg-accent-surface px-2 py-0.5 text-[10.5px] font-semibold text-primary">
                      {ch.level.level}
                    </span>
                  )}
                  {clickable && (
                    <Link
                      href={`/lessons/${ch.id}`}
                      onClick={(e) => e.stopPropagation()}
                      className="text-[12px] font-bold text-primary hover:underline"
                    >
                      {ch.done ? "복습" : "학습하기 →"}
                    </Link>
                  )}
                  {!isMath && !ch.unlocked && (
                    <span className="text-[11px] text-faint">잠김</span>
                  )}
                </span>
              );
              return (
                <ChapterRow
                  key={ch.id}
                  rowKey={ch.id}
                  no={no}
                  lesson={ch.lesson}
                  expanded={expanded.has(ch.id)}
                  onToggle={toggle}
                  badges={badges}
                  dots={isMath ? undefined : dotsFor(ch.lesson, ch.done, studying.has(ch.id))}
                  onTagClick={isMath ? selectTag : undefined}
                  linkSubTopics={clickable}
                />
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
}

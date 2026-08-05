"use client";

import { useEffect, useMemo, useState, type ReactNode } from "react";
import Link from "next/link";
import type { Curriculum, LessonRef, ProgressDoc, TrackId } from "@/lib/types";
import { getProgress } from "@/lib/api";
import { DATA_SOURCE } from "@/lib/config";
import { AUTH_EVENT, getStoredUser } from "@/lib/auth";
import {
  Dot,
  DOT_LABEL,
  studyingFrom,
  subTopicDotStates,
  type DotState,
} from "./progress-dots";
import { CurriculumRoadmap } from "./CurriculumRoadmap";
import { ROADMAP_SUBJECTS, type RoadmapSubject } from "@/content/roadmap";

/** 미발행(in_review) 콘텐츠를 미리 볼 수 있는 검수 역할 */
const REVIEWER_ROLES = new Set(["instructor", "org_admin", "super_admin"]);

const LEGEND: { label: string; state: DotState }[] = [
  { label: "시작하지 않음", state: "idle" },
  { label: "공부 중", state: "studying" },
  { label: "완료됨", state: "done" },
];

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

function dotsFor(lesson: LessonRef, done: boolean, studying: boolean): DotState[] {
  const n = lesson.is_model_lesson ? 5 : 3;
  if (done) return Array(n).fill("done");
  const arr: DotState[] = Array(n).fill("idle");
  if (studying) arr[0] = "studying";
  return arr;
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
  subTopicDots,
  prereqTitles,
}: {
  rowKey: string;
  no: number;
  lesson: LessonRef;
  expanded: boolean;
  onToggle: (key: string) => void;
  badges?: ReactNode;
  dots?: DotState[];
  onTagClick?: (tag: string) => void;
  /** true면 세부 목차를 섹션 페이지(/lessons/{id}/s/{n})로 링크 */
  linkSubTopics?: boolean;
  /** 세부 목차별 진행 상태(sub_topics 순서) — 시작 전/공부 중/완료 도트 */
  subTopicDots?: DotState[];
  /** 권장 선행 레슨 제목(참고 정보 — 접근을 잠그지 않는다) */
  prereqTitles?: string[];
}) {
  const hasDetails =
    !!lesson.sub_topics?.length ||
    !!lesson.key_concepts?.length ||
    !!lesson.ai_links?.length ||
    !!lesson.tags?.length ||
    !!prereqTitles?.length;

  return (
    <div
      role="button"
      tabIndex={0}
      aria-expanded={expanded}
      onClick={() => onToggle(rowKey)}
      onKeyDown={(e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          onToggle(rowKey);
        }
      }}
      className={`cursor-pointer rounded-card border border-hairline bg-canvas px-5 py-4 outline-none transition-[border-color,box-shadow] focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 ${
        expanded ? "shadow-why" : "shadow-card-idle hover:border-primary/50"
      }`}
    >
      <div className="flex w-full items-center gap-2.5">
        <span className="flex min-w-0 flex-1 items-center gap-2.5 text-left">
          <Chevron open={expanded} />
          <h3 className="m-0 min-w-0 truncate text-[15px] font-bold text-ink">
            {no}. {lesson.title}
          </h3>
        </span>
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
        <div
          onClick={(e) => e.stopPropagation()}
          className="ml-[26px] mt-2.5 flex flex-col gap-2.5"
        >
          {/* 세부 목차 — 열람 가능하면 각 항목이 학습 페이지 해당 섹션으로 연결(hover 하이라이트) */}
          {!!lesson.sub_topics?.length && (
            <ol className="m-0 flex list-none flex-col gap-0.5 p-0">
              {lesson.sub_topics.map((st, i) => {
                const state = subTopicDots?.[i] ?? "idle";
                return linkSubTopics ? (
                  <li key={st.title}>
                    <Link
                      href={`/lessons/${rowKey}/s/${i + 1}`}
                      onClick={(e) => e.stopPropagation()}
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
                      <span className="shrink-0 pl-1.5" title={DOT_LABEL[state]}>
                        <Dot state={state} />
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
                    <span className="ml-auto shrink-0 pl-1.5" title={DOT_LABEL[state]}>
                      <Dot state={state} />
                    </span>
                  </li>
                );
              })}
            </ol>
          )}
          {!!lesson.key_concepts?.length && (
            <div className="flex flex-wrap gap-1.5 border-t border-border-soft pt-3">
              {lesson.key_concepts.map((c) => (
                <span
                  key={c}
                  className="rounded-pill bg-surface-muted px-2.5 py-0.5 text-[11.5px] font-medium text-secondary"
                >
                  {c}
                </span>
              ))}
            </div>
          )}
          {!!lesson.ai_links?.length && (
            <p className="m-0 text-[12.5px] leading-relaxed text-faint">
              <span className="font-semibold text-muted">연결되는 AI 개념</span> ·{" "}
              {lesson.ai_links.join(" · ")}
            </p>
          )}
          {!!prereqTitles?.length && (
            <p className="m-0 text-[12.5px] leading-relaxed text-faint">
              <span className="font-semibold text-muted">권장 선행</span> ·{" "}
              {prereqTitles.join(" · ")}
            </p>
          )}
          {!!lesson.tags?.length && (
            <div className="flex flex-wrap gap-1.5">
              {lesson.tags.map((t) => (
                <button
                  key={t}
                  type="button"
                  onClick={(e) => {
                    e.stopPropagation();
                    onTagClick?.(t);
                  }}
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
/* ---- 콘텐츠 준비 중 과목의 우측 미리보기 — 챕터를 접고/펼쳐 세부목차를 본다 ---- */
function PreviewPanel({ subject }: { subject: RoadmapSubject }) {
  const [open, setOpen] = useState<Set<number>>(new Set());
  const toggle = (i: number) =>
    setOpen((prev) => {
      const n = new Set(prev);
      if (n.has(i)) n.delete(i);
      else n.add(i);
      return n;
    });

  return (
    <div className="rounded-card border border-hairline bg-canvas px-6 pb-6 pt-5 shadow-card-idle">
      <div className="flex flex-wrap items-start justify-between gap-x-4 gap-y-2">
        <div>
          <h2 className="m-0 text-[22px] text-ink">
            {subject.no}. {subject.title}
          </h2>
          <p className="mt-1 max-w-[560px] text-[13px] leading-relaxed text-faint">
            {subject.oneLiner}
          </p>
        </div>
        <span className="mt-1 shrink-0 rounded-pill bg-surface-muted px-2.5 py-1 text-[11.5px] font-semibold text-muted">
          콘텐츠 준비 중
        </span>
      </div>

      <div className="mt-4 flex flex-wrap gap-1.5">
        {subject.chips.map((c) => (
          <span
            key={c}
            className="rounded-pill border border-border-chip bg-canvas px-3 py-[5px] text-[12.5px] font-semibold text-strong"
          >
            {c}
          </span>
        ))}
      </div>

      <div className="mb-2 mt-6 flex items-center justify-between">
        <p className="m-0 text-[13px] font-bold text-strong">전체 목차 · {subject.chapters.length}챕터</p>
        <ExpandControls
          onExpandAll={() =>
            setOpen(new Set(subject.chapters.map((_, i) => i).filter((i) => subject.chapters[i].subs?.length)))
          }
          onCollapseAll={() => setOpen(new Set())}
        />
      </div>

      <div className="flex flex-col gap-2">
        {subject.chapters.map((ch, i) => {
          const expanded = open.has(i);
          const hasSubs = !!ch.subs?.length;
          return (
            <div
              key={ch.title}
              role={hasSubs ? "button" : undefined}
              tabIndex={hasSubs ? 0 : undefined}
              aria-expanded={hasSubs ? expanded : undefined}
              onClick={() => hasSubs && toggle(i)}
              onKeyDown={(e) => {
                if (hasSubs && (e.key === "Enter" || e.key === " ")) {
                  e.preventDefault();
                  toggle(i);
                }
              }}
              className={`rounded-card border border-hairline bg-canvas px-4 py-3 outline-none transition-[border-color,box-shadow] focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 ${
                hasSubs ? "cursor-pointer hover:border-primary/50" : ""
              } ${expanded ? "shadow-why" : ""}`}
            >
              <div className="flex items-center gap-3">
                <span className="inline-flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-surface-muted text-[11.5px] font-bold text-muted">
                  {i + 1}
                </span>
                <div className="min-w-0 flex-1">
                  <p className="m-0 text-[14px] font-bold text-ink">{ch.title}</p>
                  {ch.hint && <p className="m-0 mt-0.5 text-[12.5px] text-faint">{ch.hint}</p>}
                </div>
                {hasSubs && <Chevron open={expanded} />}
              </div>

              {expanded && ch.subs && (
                <ol className="m-0 ml-[36px] mt-3 flex list-none flex-col gap-0.5 p-0">
                  {ch.subs.map((s, j) => (
                    <li key={j} className="flex items-center gap-2.5 py-1">
                      <span className="inline-flex h-5 min-w-[30px] shrink-0 items-center justify-center rounded-full bg-surface-muted px-1.5 text-[10.5px] font-bold text-muted">
                        {i + 1}.{j + 1}
                      </span>
                      <span className="text-[13px] text-body-muted">{s}</span>
                    </li>
                  ))}
                </ol>
              )}
            </div>
          );
        })}
      </div>

      <p className="mt-5 text-[12.5px] text-faint">
        이 과목은 곧 학습 콘텐츠가 추가됩니다. 지금은 <b className="font-semibold text-strong">수학 for 인공지능</b> 과목부터 학습할 수 있어요.
      </p>
    </div>
  );
}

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
  sectionStates: initialSectionStates = {},
}: {
  curriculum: Curriculum;
  completedIds: string[];
  studyingIds: string[];
  openableIds: string[];
  /** "{lesson_id}::{section_id}" → 상태 — 세부 목차별 도트 */
  sectionStates?: NonNullable<ProgressDoc["section_states"]>;
}) {
  const [completed, setCompleted] = useState<Set<string>>(() => new Set(completedIds));
  const [studying, setStudying] = useState<Set<string>>(() => new Set(studyingIds));
  const [sectionStates, setSectionStates] = useState(initialSectionStates);
  // 점검 성적(2026-08-06) — 도트의 노랑/초록을 가른다. 진도 %는 여전히 열람 기준이다.
  const [sectionQuiz, setSectionQuiz] = useState<ProgressDoc["section_quiz"]>(undefined);
  useEffect(() => {
    if (DATA_SOURCE !== "api") return;
    let alive = true;
    void getProgress().then((p) => {
      if (!alive) return;
      const done = new Set(p.completed_lessons);
      setCompleted(done);
      setStudying(
        studyingFrom(
          [...Object.keys(p.cell_states), ...Object.keys(p.section_states ?? {})],
          done
        )
      );
      setSectionStates(p.section_states ?? {});
      setSectionQuiz(p.section_quiz);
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
  const [subjectId, setSubjectId] = useState<string>("math");
  const [tag, setTag] = useState<string>("ALL");
  const [expanded, setExpanded] = useState<Set<string>>(new Set());

  const subject = ROADMAP_SUBJECTS.find((s) => s.id === subjectId) ?? ROADMAP_SUBJECTS[0];
  function selectSubject(s: RoadmapSubject) {
    setSubjectId(s.id);
    setTag("ALL");
    setExpanded(new Set()); // 과목 전환 시 전부 접힘
  }
  // 진행 기록이 있는 과목(공부 중 표시) — 현재는 콘텐츠가 있는 과목(수학)만 대상
  const studyingSubjectIds = useMemo(() => {
    const s = new Set<string>();
    for (const subj of ROADMAP_SUBJECTS) {
      if (
        subj.trackId &&
        ([...studying, ...completed].some((id) => id.startsWith(`${subj.trackId}.`)))
      )
        s.add(subj.id);
    }
    return s;
  }, [studying, completed]);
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

  const track = subject.trackId
    ? curriculum.tracks.find((t) => t.id === subject.trackId)
    : undefined;
  const lessonCount = (t: (typeof curriculum.tracks)[number]) =>
    t.levels.reduce((sum, l) => sum + l.lessons.length, 0);

  // 커리큘럼 자유 접근 정책: prerequisites는 권장 선행(표시용)일 뿐 접근을 잠그지 않는다.
  // 난이도 easy→medium→hard 순차 졸업(ProblemView/GraduationBar)은 별개 축으로 유지.
  const titleById = useMemo(() => {
    const m = new Map<string, string>();
    for (const t of curriculum.tracks)
      for (const lv of t.levels)
        for (const ls of lv.lessons) m.set(`${t.id}.${ls.slug}`, ls.title);
    return m;
  }, [curriculum]);

  const chapters = (track?.levels ?? []).flatMap((level) =>
    level.lessons.map((lesson) => {
      const id = `${track!.id}.${lesson.slug}`;
      const done = completed.has(id);
      const openable =
        openableSet.has(id) || (previewer && lesson.status === "in_review");
      const prereqTitles = lesson.prerequisites.map((p) => {
        const pid = p.includes(".") ? p : `${track!.id}.${p}`;
        return titleById.get(pid) ?? p;
      });
      return { level, lesson, id, done, openable, prereqTitles };
    })
  );

  const isMath = track?.id === "math";
  const mathTags = useMemo(() => {
    const seen: string[] = [];
    for (const ch of chapters) for (const t of ch.lesson.tags ?? []) if (!seen.includes(t)) seen.push(t);
    return seen;
  }, [chapters]);
  const visibleChapters =
    isMath && tag !== "ALL" ? chapters.filter((ch) => ch.lesson.tags?.includes(tag)) : chapters;

  const allKeys = chapters.map((ch) => ch.id);

  return (
    // 카드 기반 레이아웃(2026-07-08, 레퍼런스 디자인) — 연회색 페이지 배경 위 화이트 카드
    <div className="min-h-screen bg-surface-muted/60">
    <div className="mx-auto max-w-[1200px] px-6 pb-24 pt-8">
      {/* 페이지 제목/설명은 생략 — 상단 서브내비 "커리큘럼"이 이미 위치를 알려준다 */}
      <div className="flex flex-col gap-2 lg:flex-row lg:items-start lg:gap-8">
        {/* 커리큘럼 흐름 맵 — 5단계(기초→코어→LLM코어→브랜치→수렴) 로드맵 (2026-07-11) */}
        <div className="ssb-scroll w-full self-start pb-3 lg:sticky lg:top-6 lg:max-h-[calc(100vh-48px)] lg:w-auto lg:flex-[0_0_548px] lg:overflow-y-auto lg:pb-0">
          <div className="rounded-card border border-hairline bg-canvas p-4 shadow-card-idle">
            <CurriculumRoadmap
              selectedId={subjectId}
              onSelect={selectSubject}
              studyingSubjectIds={studyingSubjectIds}
            />
          </div>
        </div>

        {/* chapters — 전체를 감싸는 큰 화이트 패널(2026-07-08, 레퍼런스 디자인) */}
        <div className="ssb-scroll w-full min-w-0 self-start pt-6 lg:sticky lg:top-6 lg:max-h-[calc(100vh-48px)] lg:w-auto lg:flex-[1_1_520px] lg:overflow-y-auto lg:pr-2 lg:pt-0">
        {track ? (
        <div className="rounded-card border border-hairline bg-canvas px-6 pb-6 pt-5 shadow-card-idle">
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

          <div className="mt-4 flex flex-col gap-3">
            {visibleChapters.map((ch) => {
              const no = chapters.indexOf(ch) + 1;
              const clickable = ch.openable;
              // 세부 목차가 있는 레슨은 섹션 페이지로 분할 — 챕터 단위 학습하기 버튼 없음
              const sectionSplit = !!ch.lesson.sub_topics?.length;
              const subTopicDots = subTopicDotStates(
                ch.lesson, ch.id, ch.done, sectionStates, sectionQuiz
              );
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
                  {clickable && !sectionSplit && (
                    <Link
                      href={`/lessons/${ch.id}`}
                      onClick={(e) => e.stopPropagation()}
                      className="text-[12px] font-bold text-primary hover:underline"
                    >
                      {ch.done ? "복습" : "학습하기 →"}
                    </Link>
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
                  subTopicDots={subTopicDots}
                  prereqTitles={ch.prereqTitles}
                />
              );
            })}
          </div>
        </div>
        ) : (
          <PreviewPanel subject={subject} />
        )}
        </div>
      </div>
    </div>
    </div>
  );
}

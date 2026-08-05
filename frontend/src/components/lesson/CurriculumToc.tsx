"use client";

import {
  useCallback,
  useEffect,
  useRef,
  useState,
  type CSSProperties,
  type ReactNode,
} from "react";
import Link from "next/link";
import type { Curriculum, ProgressDoc } from "@/lib/types";
import { getCurriculum, getProgress, hasContent } from "@/lib/api";
import { DATA_SOURCE } from "@/lib/config";
import { AUTH_EVENT, getStoredUser } from "@/lib/auth";
import {
  Dot,
  DOT_LABEL,
  studyingFrom,
  subTopicDotStates,
} from "@/components/curriculum/progress-dots";

/** 미발행(in_review) 콘텐츠를 미리 볼 수 있는 검수 역할 — CurriculumBrowser와 동일 */
const REVIEWER_ROLES = new Set(["instructor", "org_admin", "super_admin"]);

/** 너비 보존 키 — md+ 데스크톱 전용 UI. 열림 상태는 보존하지 않는다(오버레이 드로어는
 *  본문을 덮으므로 자동 복원되면 진입 즉시 콘텐츠를 가림 — 항상 닫힘으로 시작). */
const WIDTH_KEY = "ssenbai:toc-width";
const MIN_W = 240;
const MAX_W = 480;
const DEFAULT_W = 300;

function TocIcon() {
  return (
    <svg
      width="16"
      height="16"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden
    >
      <path d="M4 6h2M4 12h2M4 18h2M10 6h10M10 12h10M10 18h10" />
    </svg>
  );
}

function UpDownIcon() {
  return (
    <svg
      width="12"
      height="12"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2.5"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden
      className="shrink-0 text-faint"
    >
      <path d="m8 9 4-4 4 4M8 15l4 4 4-4" />
    </svg>
  );
}

function Chevron({ open }: { open: boolean }) {
  return (
    <svg
      width="12"
      height="12"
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

/**
 * 학습하기 페이지 좌측 커리큘럼 목차 패널 (md+ 전용, 접이식·너비 조절·교과목 전환).
 * 현재 트랙의 챕터/세부 목차를 훑고 바로 이동 — 각 항목에 진행 도트(완료/공부 중/시작 전).
 * 상단 교과목 드롭다운으로 다른 트랙 목차도 열람. 우측 가장자리 드래그로 너비 조절.
 * 자유 접근 정책: 잠금 없음, 미발행만 "준비 중" 비활성.
 * 레이아웃: 전 구간 오버레이 드로어(스크림 + fixed aside — 본문을 밀지 않는다),
 * 접힘 = 플로팅 토글 버튼. 기본 닫힘, 스크림 클릭·ESC로 닫기.
 * 디자인은 우측 SideRail과 동일 문법(border-border-nav + shadow-why).
 */
export function CurriculumToc({
  lessonId,
  sectionNo,
  children,
}: {
  lessonId: string;
  /** 1-based 세부 목차 번호 — 섹션 페이지에서만 전달 */
  sectionNo?: number;
  children: ReactNode;
}) {
  const currentTrackId = lessonId.split(".")[0];

  const [curriculum, setCurriculum] = useState<Curriculum | null>(null);
  const [selectedTrackId, setSelectedTrackId] = useState(currentTrackId);
  const [trackMenuOpen, setTrackMenuOpen] = useState(false);
  const [completed, setCompleted] = useState<Set<string>>(new Set());
  const [studying, setStudying] = useState<Set<string>>(new Set());
  const [sectionStates, setSectionStates] = useState<
    NonNullable<ProgressDoc["section_states"]>
  >({});
  // 점검 성적(2026-08-06) — **표시용 도트에만** 쓴다. 아래 진도 캡션(done/total)은
  // 열람 기준을 유지한다: 읽지 않고 문제만 맞힌 절이 완료로 세어지면 진도가 앞선다.
  const [sectionQuiz, setSectionQuiz] = useState<ProgressDoc["section_quiz"]>(undefined);
  const [previewer, setPreviewer] = useState(false);
  const [loggedIn, setLoggedIn] = useState(false);
  const [open, setOpen] = useState(false);
  const [width, setWidth] = useState(DEFAULT_W);
  const [expanded, setExpanded] = useState<Set<string>>(() => new Set([lessonId]));
  const activeRef = useRef<HTMLElement | null>(null);
  const trackMenuRef = useRef<HTMLDivElement | null>(null);

  // 너비 hydrate — SSR은 기본폭으로 결정적 렌더 후 저장값 반영.
  // 열림 상태는 복원하지 않는다(오버레이 전환으로 항상 닫힘 시작).
  useEffect(() => {
    const storedW = Number(localStorage.getItem(WIDTH_KEY));
    if (Number.isFinite(storedW) && storedW >= MIN_W && storedW <= MAX_W) {
      setWidth(storedW);
    }
  }, []);
  function toggleOpen(next: boolean) {
    setOpen(next);
  }

  // 열림 중 ESC로 닫기 (스크림 클릭과 동일)
  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") setOpen(false);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open]);

  // 너비 드래그 — 우측 가장자리 핸들
  const onResizeStart = useCallback((e: React.PointerEvent) => {
    e.preventDefault();
    const prevUserSelect = document.body.style.userSelect;
    const prevCursor = document.body.style.cursor;
    document.body.style.userSelect = "none";
    document.body.style.cursor = "col-resize";
    let latest = 0;
    const onMove = (ev: PointerEvent) => {
      latest = Math.min(MAX_W, Math.max(MIN_W, ev.clientX));
      setWidth(latest);
    };
    const onUp = () => {
      document.body.style.userSelect = prevUserSelect;
      document.body.style.cursor = prevCursor;
      window.removeEventListener("pointermove", onMove);
      window.removeEventListener("pointerup", onUp);
      if (latest) {
        try {
          localStorage.setItem(WIDTH_KEY, String(latest));
        } catch {
          /* noop */
        }
      }
    };
    window.addEventListener("pointermove", onMove);
    window.addEventListener("pointerup", onUp);
  }, []);

  // 커리큘럼 + 진도 로드 — 실패 시 패널 자체를 렌더하지 않아 페이지를 보호
  useEffect(() => {
    let alive = true;
    void Promise.all([getCurriculum().catch(() => null), getProgress()]).then(
      ([c, p]) => {
        if (!alive) return;
        setCurriculum(c);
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
      }
    );
    return () => {
      alive = false;
    };
  }, []);

  // 검수 역할(api 모드)은 in_review 레슨도 열람 가능 — CurriculumBrowser와 동일
  // loggedIn은 비로그인 열람 게이트(각 장 1절만 공개)의 자물쇠 표시에 쓴다.
  useEffect(() => {
    if (DATA_SOURCE !== "api") return;
    const sync = () => {
      const u = getStoredUser();
      setPreviewer(!!u && REVIEWER_ROLES.has(u.role));
      setLoggedIn(u !== null);
    };
    sync();
    window.addEventListener(AUTH_EVENT, sync);
    return () => window.removeEventListener(AUTH_EVENT, sync);
  }, []);

  // 교과목 드롭다운 바깥 클릭 닫기
  useEffect(() => {
    if (!trackMenuOpen) return;
    const onDown = (e: MouseEvent) => {
      if (!trackMenuRef.current?.contains(e.target as Node)) setTrackMenuOpen(false);
    };
    document.addEventListener("mousedown", onDown);
    return () => document.removeEventListener("mousedown", onDown);
  }, [trackMenuOpen]);

  const track =
    curriculum?.tracks.find((t) => t.id === selectedTrackId) ??
    curriculum?.tracks.find((t) => t.id === currentTrackId) ??
    null;
  const ready = !!track;
  const onCurrentTrack = track?.id === currentTrackId;
  const isMath = track?.id === "math";

  // 현재 위치로 스크롤 (패널 열림 + 데이터 도착 후, 현재 트랙일 때)
  useEffect(() => {
    if (open && ready && onCurrentTrack)
      activeRef.current?.scrollIntoView({ block: "center" });
  }, [open, ready, onCurrentTrack]);

  const lessonCount = (t: NonNullable<typeof track>) =>
    t.levels.reduce((sum, l) => sum + l.lessons.length, 0);

  const chapters =
    track?.levels.flatMap((level) =>
      level.lessons.map((lesson) => {
        const id = `${track.id}.${lesson.slug}`;
        const done = completed.has(id);
        const openable =
          DATA_SOURCE === "api"
            ? lesson.status === "published" ||
              (previewer && lesson.status === "in_review")
            : hasContent(id);
        const chapterDot: "done" | "studying" | "idle" = done
          ? "done"
          : studying.has(id)
            ? "studying"
            : "idle";
        return { level, lesson, id, done, openable, chapterDot };
      })
    ) ?? [];

  // 교과목(트랙) 진도율 — 세부 목차가 있는 챕터는 섹션 단위, 없으면 챕터 단위로 집계
  const progress = (() => {
    let total = 0;
    let done = 0;
    for (const ch of chapters) {
      if (ch.lesson.sub_topics?.length) {
        const dots =
          subTopicDotStates(ch.lesson, ch.id, ch.done, sectionStates) ?? [];
        total += dots.length;
        done += dots.filter((d) => d === "done").length;
      } else {
        total += 1;
        if (ch.done) done += 1;
      }
    }
    const pct = total ? Math.round((done / total) * 100) : 0;
    return { total, done, pct };
  })();

  function toggleChapter(id: string) {
    setExpanded((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  }

  function selectTrack(id: string) {
    setSelectedTrackId(id);
    setTrackMenuOpen(false);
    // 트랙 전환 시: 현재 레슨 트랙이면 현재 챕터만, 아니면 전부 접힘
    setExpanded(new Set(id === currentTrackId ? [lessonId] : []));
  }

  return (
    <div className="contents" style={{ "--toc-w": `${width}px` } as CSSProperties}>
      {ready && !open && (
        <button
          type="button"
          onClick={() => toggleOpen(true)}
          title="커리큘럼 목차 열기"
          aria-label="커리큘럼 목차 열기"
          className="fixed left-4 top-4 z-40 hidden h-9 w-9 items-center justify-center rounded-md border border-border-nav bg-canvas text-muted shadow-card-idle transition-colors hover:border-primary hover:text-primary md:inline-flex"
        >
          <TocIcon />
        </button>
      )}

      {ready && open && (
        <>
          {/* 전 구간: 본문 위 드로어 — 스크림 클릭으로 닫기 */}
          <div
            className="fixed inset-0 z-30 hidden bg-black/40 md:block"
            onClick={() => toggleOpen(false)}
            aria-hidden
          />
          <aside
            aria-label="커리큘럼 목차"
            style={{ width: "var(--toc-w)" }}
            className="chrome-enter fixed inset-y-0 left-0 z-40 hidden flex-col border-r border-hairline bg-surface-muted shadow-why md:flex"
          >
            {/* 상단: 교과목 전환 드롭다운 + 접기 */}
            <div className="relative z-[2] border-b border-hairline px-3 py-3">
              <div className="flex items-center justify-between gap-2">
                <div ref={trackMenuRef} className="relative min-w-0 flex-1">
                  <button
                    type="button"
                    onClick={() => setTrackMenuOpen((o) => !o)}
                    aria-expanded={trackMenuOpen}
                    aria-haspopup="listbox"
                    title="교과목 전환"
                    className="flex w-full min-w-0 items-center gap-2 rounded-[4px] border border-hairline bg-canvas px-2.5 py-1.5 text-left transition-colors hover:border-border-input"
                  >
                    <UpDownIcon />
                    <span className="min-w-0 flex-1 truncate text-[13px] font-bold text-ink">
                      {track.title}
                    </span>
                  </button>

                  {trackMenuOpen && curriculum && (
                    <div
                      role="listbox"
                      className="absolute left-0 top-[calc(100%+6px)] z-10 w-[min(280px,80vw)] overflow-hidden rounded-lg border border-hairline bg-canvas shadow-why"
                    >
                      {curriculum.tracks.map((t) => {
                        const on = t.id === track.id;
                        return (
                          <button
                            key={t.id}
                            type="button"
                            role="option"
                            aria-selected={on}
                            onClick={() => selectTrack(t.id)}
                            className={`flex w-full items-center gap-2.5 border-b border-border-soft px-3 py-2.5 text-left transition-colors last:border-b-0 ${
                              on ? "bg-hairline" : "hover:bg-[#EFEEEA]"
                            }`}
                          >
                            <span className="min-w-0 flex-1">
                              <span
                                className={`block truncate text-[13px] font-semibold ${on ? "text-ink" : "text-ink"}`}
                              >
                                {t.title}
                              </span>
                              <span className="block text-[11px] text-faint">
                                {t.id.toUpperCase()} · {lessonCount(t)}개 레슨
                                {t.id === currentTrackId && " · 현재 학습 중"}
                              </span>
                            </span>
                            {on && (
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
                                className="shrink-0 text-primary"
                              >
                                <path d="m5 13 4 4L19 7" />
                              </svg>
                            )}
                          </button>
                        );
                      })}
                    </div>
                  )}
                </div>

                <button
                  type="button"
                  onClick={() => toggleOpen(false)}
                  title="목차 접기"
                  aria-label="목차 접기"
                  className="inline-flex h-8 w-8 shrink-0 items-center justify-center rounded-md text-faint transition-colors hover:bg-surface-muted hover:text-ink"
                >
                  <svg
                    width="14"
                    height="14"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth="2"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    aria-hidden
                  >
                    <path d="m11 17-5-5 5-5M18 17l-5-5 5-5" />
                  </svg>
                </button>
              </div>

              {/* 교과목 진도율 — 퍼센트 + 진행 바 (F-CURR, 2026-07-08) */}
              <div className="mt-2.5">
                <div className="flex items-baseline justify-between">
                  <span className="text-[11.5px] font-bold text-secondary">
                    {progress.pct}% 완료
                  </span>
                  <span className="text-[11px] text-faint">
                    {progress.done}/{progress.total} 목차
                  </span>
                </div>
                <div
                  role="progressbar"
                  aria-valuenow={progress.pct}
                  aria-valuemin={0}
                  aria-valuemax={100}
                  aria-label={`${track.title} 진도율`}
                  className="mt-1.5 h-1.5 overflow-hidden rounded-pill bg-[#EBECED]"
                >
                  <div
                    className="h-full rounded-pill bg-chip-green transition-[width] duration-300"
                    style={{ width: `${progress.pct}%` }}
                  />
                </div>
              </div>
            </div>

            <nav className="ssb-scroll flex-1 overflow-y-auto px-2 py-2">
              <ol className="m-0 flex list-none flex-col p-0">
                {chapters.map((ch, i) => {
                  const isCurrent = onCurrentTrack && ch.id === lessonId;
                  const chapterExpanded = expanded.has(ch.id);
                  const sectionSplit = !!ch.lesson.sub_topics?.length;
                  const subDots = subTopicDotStates(
                    ch.lesson,
                    ch.id,
                    ch.done,
                    sectionStates,
                    sectionQuiz
                  );
                  // 챕터 행: 세부 목차가 있으면 토글, 없으면(openable 시) 레슨으로 직행
                  const rowInner = (
                    <>
                      <Chevron open={chapterExpanded && sectionSplit} />
                      <span className="min-w-0 flex-1 truncate">
                        {i + 1}. {ch.lesson.title}
                      </span>
                      {!ch.openable ? (
                        <span className="shrink-0 rounded-pill bg-canvas px-1.5 py-0.5 text-[10px] font-semibold text-faint">
                          준비 중
                        </span>
                      ) : (
                        !isMath && (
                          <span className="shrink-0" title={DOT_LABEL[ch.chapterDot]}>
                            <Dot state={ch.chapterDot} size={12} />
                          </span>
                        )
                      )}
                    </>
                  );
                  const rowCls = `flex w-full items-center gap-1.5 rounded-[3px] px-2 py-1.5 text-left text-[13px] leading-snug transition-colors ${
                    isCurrent && !sectionNo
                      ? "bg-hairline font-semibold text-ink"
                      : ch.openable
                        ? "font-medium text-ink hover:bg-[#EFEEEA]"
                        : "font-medium text-faint"
                  }`;
                  return (
                    <li key={ch.id}>
                      {sectionSplit || !ch.openable ? (
                        <button
                          type="button"
                          onClick={() => toggleChapter(ch.id)}
                          aria-expanded={chapterExpanded}
                          className={rowCls}
                          ref={
                            isCurrent && !sectionNo
                              ? (el) => void (activeRef.current = el)
                              : undefined
                          }
                        >
                          {rowInner}
                        </button>
                      ) : (
                        <Link
                          href={`/lessons/${ch.id}`}
                          className={rowCls}
                          ref={
                            isCurrent && !sectionNo
                              ? (el) => void (activeRef.current = el)
                              : undefined
                          }
                        >
                          {rowInner}
                        </Link>
                      )}

                      {sectionSplit && chapterExpanded && (
                        <ol className="m-0 flex list-none flex-col p-0 pb-1 pl-[26px]">
                          {ch.lesson.sub_topics!.map((st, j) => {
                            const isActiveSection = isCurrent && sectionNo === j + 1;
                            const state = subDots?.[j] ?? "idle";
                            // 비로그인은 각 장 1절만 열린다(2026-08-05) — 서버가 막고
                            // 여기서는 자물쇠로 미리 알린다.
                            const sectionLocked = !loggedIn && j > 0;
                            const inner = (
                              <>
                                <span className="min-w-0 flex-1 truncate">
                                  {j + 1}. {st.title}
                                </span>
                                {sectionLocked && (
                                  <span className="shrink-0 text-[11px] text-faint">🔒</span>
                                )}
                                <span className="shrink-0" title={DOT_LABEL[state]}>
                                  <Dot state={state} size={11} />
                                </span>
                              </>
                            );
                            const cls = `flex w-full items-center gap-2 rounded-[3px] px-2 py-1 text-left text-[12.5px] leading-snug transition-colors ${
                              isActiveSection
                                ? "bg-hairline font-semibold text-ink"
                                : ch.openable
                                  ? "text-body-muted hover:bg-[#EFEEEA] hover:text-ink"
                                  : "text-faint"
                            }`;
                            return (
                              <li key={st.title}>
                                {ch.openable ? (
                                  <Link
                                    href={`/lessons/${ch.id}/s/${j + 1}`}
                                    title={
                                      !loggedIn && j > 0
                                        ? "로그인하면 열립니다"
                                        : undefined
                                    }
                                    className={cls}
                                    ref={
                                      isActiveSection
                                        ? (el) => void (activeRef.current = el)
                                        : undefined
                                    }
                                  >
                                    {inner}
                                  </Link>
                                ) : (
                                  <span className={cls}>{inner}</span>
                                )}
                              </li>
                            );
                          })}
                        </ol>
                      )}
                    </li>
                  );
                })}
              </ol>
            </nav>

            <div className="border-t border-hairline px-4 py-3">
              <Link
                href="/curriculum"
                className="text-[12.5px] font-bold text-primary hover:underline"
              >
                커리큘럼 전체 보기 →
              </Link>
            </div>

            {/* 너비 조절 핸들 — 우측 가장자리 드래그 */}
            <div
              role="separator"
              aria-orientation="vertical"
              aria-label="목차 너비 조절"
              title="드래그로 너비 조절"
              onPointerDown={onResizeStart}
              className="absolute inset-y-0 right-0 w-1.5 cursor-col-resize transition-colors hover:bg-primary/25 active:bg-primary/40"
            />
          </aside>
        </>
      )}

      {/* 본문 — 목차는 오버레이 드로어이므로 밀지 않는다 */}
      {children}
    </div>
  );
}

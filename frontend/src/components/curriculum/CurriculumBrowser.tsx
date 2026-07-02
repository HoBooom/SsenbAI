"use client";

import { useState } from "react";
import Link from "next/link";
import type { Curriculum, LessonRef, TrackId } from "@/lib/types";

type DotState = "done" | "tested" | "started" | "idle";

const LEGEND: { label: string; state: DotState }[] = [
  { label: "완료됨", state: "done" },
  { label: "테스트완료", state: "tested" },
  { label: "시작됨", state: "started" },
  { label: "시작하지않음", state: "idle" },
];

function dotClass(state: DotState): string {
  switch (state) {
    case "done":
      return "bg-success";
    case "tested":
      return "bg-success";
    case "started":
      return "border-2 border-success bg-canvas";
    default:
      return "bg-dot-idle";
  }
}

function Dot({ state, size = 15 }: { state: DotState; size?: number }) {
  return (
    <span
      className={`inline-flex items-center justify-center rounded-full ${dotClass(state)}`}
      style={{ width: size, height: size }}
    >
      {state === "tested" && (
        <span className="rounded-full bg-canvas" style={{ width: size * 0.4, height: size * 0.4 }} />
      )}
    </span>
  );
}

function prereqsMet(prereqs: string[], trackId: TrackId, completed: Set<string>): boolean {
  return prereqs.every((p) => {
    const id = p.includes(".") ? p : `${trackId}.${p}`;
    return completed.has(id);
  });
}

function dotsFor(
  lesson: LessonRef,
  id: string,
  openable: boolean,
  done: boolean,
  unlocked: boolean
): DotState[] {
  const n = lesson.is_model_lesson ? 5 : 3;
  const arr: DotState[] = Array(n).fill("idle");
  if (done) {
    for (let i = 0; i < n; i++) arr[i] = "done";
    arr[n - 1] = "tested";
  } else if (openable && unlocked) {
    arr[0] = "started";
  }
  return arr;
}

export function CurriculumBrowser({
  curriculum,
  completedIds,
  openableIds,
}: {
  curriculum: Curriculum;
  completedIds: string[];
  openableIds: string[];
}) {
  const completed = new Set(completedIds);
  const openableSet = new Set(openableIds);
  const [selected, setSelected] = useState<TrackId>("cv");

  const track = curriculum.tracks.find((t) => t.id === selected) ?? curriculum.tracks[0];
  const lessonCount = (t: (typeof curriculum.tracks)[number]) =>
    t.levels.reduce((sum, l) => sum + l.lessons.length, 0);

  const chapters = track.levels.flatMap((level) =>
    level.lessons.map((lesson) => {
      const id = `${track.id}.${lesson.slug}`;
      const done = completed.has(id);
      const openable = openableSet.has(id);
      const unlocked = prereqsMet(lesson.prerequisites, track.id, completed);
      return { level, lesson, id, done, openable, unlocked };
    })
  );

  const isMath = track.id === "math";

  return (
    <div className="mx-auto max-w-[1200px] px-6 pb-24 pt-10">
      <h1 className="m-0 text-[34px] text-ink">커리큘럼</h1>
      <p className="mt-3 max-w-[700px] text-[16px] text-muted">
        인공지능 필수 수학부터 컴퓨터 비전까지 — 교과목을 고르면 오른쪽에 해당
        과목의 챕터와 진행 상태가 나타납니다.
      </p>

      <div className="mt-8 flex flex-col lg:flex-row lg:items-start">
        {/* subject sidebar — vertical on lg+, horizontal scroller below */}
        <div className="ssb-scroll flex w-full gap-3.5 self-start overflow-x-auto pb-3 lg:sticky lg:top-[138px] lg:max-h-[calc(100vh-158px)] lg:w-auto lg:flex-[0_0_340px] lg:flex-col lg:overflow-y-auto lg:pb-0 lg:pr-6">
          {curriculum.tracks.map((t) => {
            const on = t.id === selected;
            return (
              <button
                key={t.id}
                onClick={() => setSelected(t.id)}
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
        <div className="ssb-scroll w-full min-w-0 self-start border-hairline pt-6 lg:sticky lg:top-[138px] lg:max-h-[calc(100vh-158px)] lg:w-auto lg:flex-[1_1_520px] lg:overflow-y-auto lg:border-l lg:pl-10 lg:pr-2 lg:pt-0">
          <div className="flex flex-wrap items-start justify-between gap-4">
            <div>
              <h2 className="m-0 text-[22px] text-ink">Chapters</h2>
              <p className="mt-1 text-[13px] text-faint">
                {track.title} · {lessonCount(track)}개 레슨
              </p>
            </div>
            <div className="flex flex-wrap gap-3.5 pt-1">
              {LEGEND.map((lg) => (
                <span key={lg.label} className="inline-flex items-center gap-1.5 text-[12px] text-muted">
                  <Dot state={lg.state} size={13} />
                  {lg.label}
                </span>
              ))}
            </div>
          </div>

          {isMath ? (
            <div className="mt-8 rounded-lg border border-dashed border-hairline bg-surface-muted p-10 text-center">
              <p className="m-0 text-[15px] font-semibold text-ink">준비 중입니다</p>
              <p className="mt-2 text-[14px] text-faint">
                인공지능 필수 수학 트랙은 곧 공개됩니다.
              </p>
            </div>
          ) : (
            <div className="mt-6 flex flex-col">
              {chapters.map((ch, i) => {
                const dots = dotsFor(ch.lesson, ch.id, ch.openable, ch.done, ch.unlocked);
                const clickable = ch.openable && ch.unlocked;
                const row = (
                  <div className="flex items-start justify-between gap-6 border-b border-border-soft py-5">
                    <div className="min-w-0">
                      <div className="flex flex-wrap items-center gap-2.5">
                        <h3 className="m-0 text-[17px] font-bold text-ink">
                          {i + 1}. {ch.lesson.title}
                        </h3>
                        <span className="rounded-pill bg-accent-surface px-2.5 py-0.5 text-[11px] font-semibold text-primary">
                          {ch.level.level}
                        </span>
                        {clickable && (
                          <span className="text-[12px] font-bold text-primary">
                            {ch.done ? "복습" : "학습하기 →"}
                          </span>
                        )}
                        {!ch.unlocked && (
                          <span className="text-[12px] text-faint">· 잠김</span>
                        )}
                      </div>
                      <p className="mt-1.5 max-w-[520px] text-[14px] leading-relaxed text-faint">
                        {ch.lesson.description}
                      </p>
                    </div>
                    <div className="flex shrink-0 items-center gap-[7px] pt-1">
                      {dots.map((d, j) => (
                        <Dot key={j} state={d} />
                      ))}
                    </div>
                  </div>
                );
                return clickable ? (
                  <Link key={ch.id} href={`/lessons/${ch.id}`} className="block">
                    {row}
                  </Link>
                ) : (
                  <div key={ch.id}>{row}</div>
                );
              })}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

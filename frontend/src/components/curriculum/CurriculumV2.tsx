"use client";

/**
 * 커리큘럼 (Claude Design "Curriculum.dc.html" 충실 구현, 2026-07-11).
 * 좌 400px 흐름 맵(단계·과목) + 우 선택 과목 상세(이어서 학습·챕터 접기/펼치기·세부목차·개념·분야 태그).
 * Paper & Ink 규범. 수학은 실제 레슨(/lessons/math.{slug}/s/{n})으로 링크.
 */
import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { CURRICULUM, ALL_SUBJECTS, type CSubject, type CStage } from "@/content/curriculum-data";
import {
  DIAGNOSIS_SUBJECT_KEY,
  MVP_LOCK_BADGE,
  MVP_LOCK_NOTE,
  isMvpSubject,
} from "@/lib/mvp-scope";
import { getProgress, postEvent } from "@/lib/api";
import {
  latestSubjectId,
  sectionIdsOf,
  subjectProgress,
  type ChapterProgress,
  type SubjectProgress,
} from "@/lib/curriculum-progress";
import { Dot, DOT_LABEL, dotTitle } from "@/components/curriculum/progress-dots";
import { ChapterQuizLauncher } from "@/components/lesson/ChapterQuizLauncher";
import type { ProgressDoc } from "@/lib/types";
import { AUTH_EVENT, getStoredUser } from "@/lib/auth";

const FIELD: Record<string, { bg: string; tx: string }> = {
  "AI필수": { bg: "#EBECED", tx: "#64645F" },
  "NLP/LLM": { bg: "#EAE4F2", tx: "#6940A5" },
  CV: { bg: "#DDEBF1", tx: "#0B6E99" },
  추천: { bg: "#DDEDEA", tx: "#0F7B6C" },
  GNN: { bg: "#E9E5E3", tx: "#64473A" },
  RL: { bg: "#F4DFEB", tx: "#AD1A72" },
};
const TAG_TONE = {
  hot: { bg: "#FBE4E4", tx: "#E03E3E" },
  info: { bg: "#DDEBF1", tx: "#0B6E99" },
};

function findStageOf(id: string): CStage {
  return CURRICULUM.find((st) => st.subjects.some((s) => s.id === id)) ?? CURRICULUM[0];
}

/* ---- 좌: 과목 카드 ---- */
function SubjectCard({
  sj,
  active,
  onPick,
  percent,
}: {
  sj: CSubject;
  active: boolean;
  onPick: () => void;
  /** 서버 진도에서 계산한 % — 진도를 아직 못 읽었으면 undefined. */
  percent?: number;
}) {
  // MVP 미제공 과목 — 회색 오버레이 + 클릭 불가(사용자 확정 2026-08-05).
  // disabled를 함께 걸어 키보드 포커스·엔터로도 열리지 않게 한다(마우스만 막으면
  // 탭 이동으로 잠긴 과목이 열려 잠금이 뚫린다).
  const locked = !isMvpSubject(sj.id);
  return (
    <button
      type="button"
      onClick={locked ? undefined : onPick}
      disabled={locked}
      aria-disabled={locked}
      title={locked ? MVP_LOCK_NOTE : undefined}
      className={`block w-full rounded-[6px] text-left ${
        locked ? "cursor-not-allowed opacity-55 grayscale" : "cursor-pointer"
      }`}
      style={{
        background: locked ? "#F4F4F2" : active ? "#F7F6F3" : "#FFFFFF",
        border: active && !locked ? "1.5px solid #EB5757" : "1px solid #E9E9E7",
        padding: active && !locked ? "13.5px" : "14px",
      }}
    >
      <div className="flex items-start gap-2.5">
        <span
          className="mt-px inline-flex h-5 w-5 shrink-0 items-center justify-center rounded-[3px] text-[11px] font-bold"
          style={{
            background: active ? "#37352F" : "#EBECED",
            color: active ? "#FFFFFF" : "#64645F",
          }}
        >
          {sj.no}
        </span>
        <span className="min-w-0 flex-1 text-left text-[14px] font-bold leading-[1.35] text-ink">
          {sj.title}
        </span>
        {/* 잠긴 과목은 홍보 태그(trend 등) 대신 미제공 사실만 알린다 — 열리지 않는
            과목에 '인기' 배지가 남으면 클릭을 유도하고 좌절만 만든다. */}
        {locked ? (
          <span
            className="inline-block shrink-0 rounded-[3px] px-1.5 py-0.5 text-[10px] font-semibold leading-[1.2]"
            style={{ background: "#EBECED", color: "#64645F" }}
          >
            {MVP_LOCK_BADGE}
          </span>
        ) : (
          sj.tag && (
            <span
              className="inline-block shrink-0 rounded-[3px] px-1.5 py-0.5 text-[10px] font-semibold leading-[1.2]"
              style={{ background: TAG_TONE[sj.tag.tone].bg, color: TAG_TONE[sj.tag.tone].tx }}
            >
              {sj.tag.label}
            </span>
          )
        )}
      </div>
      <div className="ml-[30px] mt-2 flex flex-wrap gap-[5px]">
        {sj.chips.map((chip) => (
          <span
            key={chip}
            className="rounded-[3px] px-1.5 py-0.5 text-[11px] font-medium leading-[1.2]"
            style={{ background: "#EBECED", color: "#64645F" }}
          >
            {chip}
          </span>
        ))}
      </div>
      {/* 하드코딩 sj.progress 대신 서버 진도(2026-08-05). 잠긴 과목과 진도 미수신
          상태에서는 막대를 그리지 않는다 — 0%도 하나의 주장이라 함부로 쓰지 않는다. */}
      {!locked && percent !== undefined && (
        <div className="ml-[30px] mt-2.5 flex items-center gap-2">
          <span className="block h-[5px] flex-1 overflow-hidden rounded-[2px]" style={{ background: "#EBECED" }}>
            <span className="block h-full" style={{ width: `${percent}%`, background: "#219653" }} />
          </span>
          <span className="shrink-0 text-[11.5px] font-semibold text-secondary">{percent}%</span>
        </div>
      )}
    </button>
  );
}

/* ---- 좌: 흐름 맵 ---- */
function FlowMap({
  selectedId,
  onPick,
  progressDoc,
}: {
  selectedId: string;
  onPick: (id: string) => void;
  progressDoc: ProgressDoc | null;
}) {
  return (
    <div>
      {CURRICULUM.map((st, si) => (
        <div key={st.key}>
          <div className="overflow-hidden rounded-[8px] border border-hairline bg-canvas">
            <div className="border-b border-hairline px-3.5 py-3" style={{ background: "#F7F6F3" }}>
              <div className="flex flex-wrap items-center gap-2">
                <span className="text-[14px] font-bold text-ink">{st.label}</span>
                <span className="text-[10px] font-semibold tracking-[0.8px] text-faint">{st.sub}</span>
                <span
                  className="ml-auto inline-block rounded-[3px] px-2 py-0.5 text-[11px] font-medium leading-[1.2]"
                  style={
                    st.required
                      ? { background: "#DDEBF1", color: "#0B6E99" }
                      : { background: "#EBECED", color: "#64645F" }
                  }
                >
                  {st.required ? "필수" : "선택"}
                </span>
              </div>
              <p className="mt-1 text-[12px] leading-[1.45] text-muted">{st.note}</p>
            </div>
            <div
              className="grid gap-2.5 p-3"
              style={{ gridTemplateColumns: st.columns === 2 ? "1fr 1fr" : "1fr" }}
            >
              {st.subjects.map((sj) => (
                <SubjectCard
                  key={sj.id}
                  sj={sj}
                  active={sj.id === selectedId}
                  onPick={() => onPick(sj.id)}
                  percent={
                    progressDoc ? subjectProgress(sj, progressDoc).percent : undefined
                  }
                />
              ))}
            </div>
          </div>
          {si < CURRICULUM.length - 1 && (
            <div className="flex justify-center py-1.5 text-[14px] text-faint">↓</div>
          )}
        </div>
      ))}
    </div>
  );
}

/* ---- 우: 챕터 행 (접기/펼치기) ---- */
function ChapterRow({
  ch,
  no,
  open,
  onToggle,
  available,
  trackId,
  progress,
  loggedIn,
  onScored,
}: {
  ch: CSubject["chapters"][number];
  no: number;
  open: boolean;
  onToggle: () => void;
  available: boolean;
  trackId?: string;
  /** 서버 진도에서 계산한 이 챕터의 상태. 이력이 없으면 undefined. */
  progress?: ChapterProgress;
  loggedIn: boolean;
  /** 장 진단 채점 직후 — 진도를 다시 읽어 도트 색을 맞춘다. */
  onScored?: () => void;
}) {
  // 하드코딩된 ch.done·ch.studyingIdx는 쓰지 않는다(2026-08-05) — 모든 사용자에게
  // 같은 가짜 진도가 보였다. 값이 없으면 '기록 없음'으로 그린다.
  const doneCount = progress?.done ?? 0;
  const studyingIdx = progress?.studyingIdx ?? null;
  const hasStudying = studyingIdx !== null;
  const subs = ch.subs || [];
  const done = doneCount > 0 && doneCount >= subs.length;
  const dots = progress?.dots ?? [];
  const scores = progress?.quiz ?? [];

  const lessonId = trackId && ch.slug ? `${trackId}.${ch.slug}` : null;
  /* 장 진단이 다룰 절 목록 — 절 id는 curriculum.json이 정본이고 제목은 ch.subs다.
     길이가 어긋나거나 id가 빈 챕터는 채점 결과를 절로 되돌릴 열쇠가 없다. 그런
     챕터에 버튼을 내면 눌러도 빈 진단이 뜨므로(2026-08-06 실제로 그랬다) 아예 감춘다. */
  const sectionIds = lessonId ? sectionIdsOf(lessonId) : [];
  const quizSections =
    sectionIds.length === subs.length && sectionIds.every(Boolean)
      ? sectionIds.map((id, j) => ({ id, title: subs[j] ?? "", no: j + 1 }))
      : [];
  // 비로그인은 각 장 1절만 열려 있어 장 진단이 성립하지 않는다(문항도 서버에서 잘린다).
  const canDiagnose = available && loggedIn && lessonId !== null && quizSections.length > 0;

  return (
    <div className="border-b border-hairline">
      {/* 행 전체가 하나의 <button>이었는데, 진단 버튼이 그 안에 들어가면 버튼 중첩이
          된다. 제목 영역과 셰브론을 각각 토글로 두고 셰브론은 보조 취급한다. */}
      <div className="flex w-full items-center gap-2 px-1 py-3.5">
        <button
          type="button"
          onClick={onToggle}
          aria-expanded={open}
          className="flex min-w-0 flex-1 cursor-pointer items-baseline gap-3.5 border-none bg-transparent p-0 text-left"
        >
          <span className="w-[26px] shrink-0 text-[13px] font-semibold text-faint">
            {String(no).padStart(2, "0")}
          </span>
          <span className="min-w-0 flex-1">
            <span className="text-[15px] font-semibold text-ink">{ch.title}</span>
            {ch.hint && <span className="ml-2 text-[13px] text-muted">{ch.hint}</span>}
          </span>
          {done && (
            <span
              className="inline-block shrink-0 rounded-[3px] px-[7px] py-0.5 text-[11px] font-medium leading-[1.2]"
              style={{ background: "#DDEDEA", color: "#0F7B6C" }}
            >
              완료
            </span>
          )}
          {hasStudying && !done && (
            <span
              className="inline-block shrink-0 rounded-[3px] px-[7px] py-0.5 text-[11px] font-medium leading-[1.2]"
              style={{ background: "#FBF3DB", color: "#B08800" }}
            >
              진행 중
            </span>
          )}
        </button>

        {/* 학습 **전에** 눌러 어느 절이 되고 어느 절이 안 되는지부터 잡는 자리다.
            그래서 목차를 펼치지 않고도 보이도록 행에 둔다(2026-08-06 사용자 확정). */}
        {canDiagnose && lessonId ? (
          <ChapterQuizLauncher
            lessonId={lessonId}
            chapterTitle={ch.title}
            sections={quizSections}
            onScored={onScored}
          />
        ) : null}

        <button
          type="button"
          onClick={onToggle}
          tabIndex={-1}
          aria-hidden="true"
          className="shrink-0 border-none bg-transparent px-1 text-[14px] leading-none text-muted transition-transform"
          style={{ transform: open ? "rotate(180deg)" : "rotate(0deg)" }}
        >
          ⌄
        </button>
      </div>

      {open && (
        <div className="pb-[18px] pl-10 pr-1">
          {ch.desc && <p className="mb-3 text-[14px] leading-[1.55] text-secondary">{ch.desc}</p>}
          <div className="flex flex-col gap-0.5">
            {subs.map((title, j) => {
              const isStudying = studyingIdx === j;
              // 도트 색은 진도 계산이 정한다(열람 + 점검 성적) — 여기서 다시 판단하면
              // 커리큘럼과 레슨 목차의 색이 갈린다.
              const dotState = dots[j] ?? "idle";
              const dotHint = dotTitle(dotState, scores[j]);
              const numBadge = (
                <span
                  className="inline-flex h-[18px] w-[18px] shrink-0 items-center justify-center rounded-full text-[10.5px] font-semibold"
                  style={{ background: "#EBECED", color: "#64645F" }}
                >
                  {j + 1}
                </span>
              );
              if (available && trackId && ch.slug) {
                return (
                  <Link
                    key={j}
                    href={`/lessons/${trackId}.${ch.slug}/s/${j + 1}`}
                    className="flex items-center gap-2.5 rounded-[3px] px-2.5 py-[7px] hover:bg-surface-muted"
                    style={{
                      color: "#37352F",
                      background: isStudying ? "#F7F6F3" : "transparent",
                      fontWeight: isStudying ? 600 : 400,
                    }}
                  >
                    {numBadge}
                    <span className="min-w-0 flex-1 text-[14px] leading-[1.5]">{title}</span>
                    {/* 비로그인은 각 장 1절만 열린다(2026-08-05) — 실제 차단은 서버가
                        하고 여기서는 자물쇠로 미리 알린다. 눌러도 잠금 안내가 뜬다. */}
                    {!loggedIn && j > 0 && (
                      <span className="shrink-0 text-[12px] text-muted" title="로그인하면 열립니다">🔒</span>
                    )}
                    {isStudying && <span className="shrink-0 text-[12px] font-semibold" style={{ color: "#0B6E99" }}>학습하기 →</span>}
                    <span className="flex shrink-0 items-center" title={dotHint}>
                      <Dot state={dotState} size={14} />
                    </span>
                  </Link>
                );
              }
              return (
                <div key={j} className="flex items-center gap-2.5 px-2.5 py-1.5">
                  {numBadge}
                  <span className="flex-1 text-[14px] leading-[1.5] text-ink">{title}</span>
                  <span className="flex shrink-0 items-center" title={DOT_LABEL[dotState]}>
                    <Dot state={dotState} size={14} />
                  </span>
                </div>
              );
            })}
          </div>

          {(ch.concepts?.length || ch.links || ch.tags?.length) && (
            <div className="mt-3.5 border-t border-hairline pt-3.5">
              {ch.concepts?.length ? (
                <div className="flex flex-wrap gap-[5px]">
                  {ch.concepts.map((kc) => (
                    <span
                      key={kc}
                      className="rounded-[3px] border border-hairline px-2 py-[3px] text-[11.5px] font-medium leading-[1.2]"
                      style={{ background: "#F7F6F3", color: "#64645F" }}
                    >
                      {kc}
                    </span>
                  ))}
                </div>
              ) : null}
              {ch.links && (
                <p className="mt-3 text-[13px] leading-[1.55]">
                  <span className="font-semibold text-muted">연결되는 AI 개념</span>{" "}
                  <span className="text-faint">·</span>{" "}
                  <span className="text-secondary">{ch.links}</span>
                </p>
              )}
              {ch.tags?.length ? (
                <div className="mt-3 flex flex-wrap gap-[5px]">
                  {ch.tags.map((t) => {
                    const f = FIELD[t] || { bg: "#EBECED", tx: "#64645F" };
                    return (
                      <span
                        key={t}
                        className="inline-block rounded-[3px] px-2 py-[3px] text-[11.5px] font-medium leading-[1.2]"
                        style={{ background: f.bg, color: f.tx }}
                      >
                        #{t}
                      </span>
                    );
                  })}
                </div>
              ) : null}
            </div>
          )}
        </div>
      )}
    </div>
  );
}

/* ---- 우: 과목 상세 ---- */
function Detail({
  subject,
  prog,
  loggedIn,
  onScored,
}: {
  subject: CSubject;
  prog: SubjectProgress | null;
  loggedIn: boolean;
  /** 장 진단 채점 직후 진도를 다시 읽는다. */
  onScored?: () => void;
}) {
  const stage = findStageOf(subject.id);
  // MVP 미제공 과목은 "준비 중"(콘텐츠 미저작)보다 강한 상태 — 목차조차 열지 않는다.
  const locked = !isMvpSubject(subject.id);
  const available = !locked && subject.status === "available";

  /* 진도가 있는 챕터를 기본 펼침 — 없으면 첫 챕터. 진도를 아직 못 읽었으면(null)
     첫 챕터로 두고, 도착하면 아래 effect가 열어 준다. */
  const resumeIdx = prog?.resumeChapterIdx ?? -1;
  const [openSet, setOpenSet] = useState<Set<number>>(() => new Set([0]));
  useEffect(() => {
    if (resumeIdx >= 0) setOpenSet(new Set([resumeIdx]));
  }, [resumeIdx]);
  const allOpen = openSet.size === subject.chapters.length;

  /* 이어서 학습 — 서버 진도에서 파생한다(2026-08-05). 이전에는 파일에 박힌
   * studyingIdx를 읽어 모든 사용자가 같은 자리로 갔다. */
  const resumeChapter = resumeIdx >= 0 ? subject.chapters[resumeIdx] : null;
  const resumeSectionIdx = resumeIdx >= 0 ? prog?.chapters.get(resumeIdx)?.studyingIdx ?? 0 : 0;
  const diagnosisKey = DIAGNOSIS_SUBJECT_KEY[subject.id];
  const firstChapter = subject.chapters[0];
  const startHref =
    subject.trackId && firstChapter?.slug
      ? `/lessons/${subject.trackId}.${firstChapter.slug}/s/1`
      : null;
  const resumeHref =
    resumeChapter && subject.trackId && resumeChapter.slug
      ? `/lessons/${subject.trackId}.${resumeChapter.slug}/s/${resumeSectionIdx + 1}`
      : startHref;

  function toggleChapter(i: number) {
    setOpenSet((prev) => {
      const next = new Set(prev);
      if (next.has(i)) next.delete(i);
      else next.add(i);
      return next;
    });
  }
  function toggleAll() {
    setOpenSet(allOpen ? new Set() : new Set(subject.chapters.map((_, i) => i)));
  }

  const toggleAllButton = (
    <button
      type="button"
      onClick={toggleAll}
      aria-expanded={allOpen}
      className="flex shrink-0 items-center gap-1.5 rounded-[3px] border border-hairline bg-canvas px-2.5 py-1 text-[12.5px] font-medium text-secondary transition-colors hover:bg-surface-muted hover:text-ink"
    >
      {allOpen ? "전체 접기" : "전체 열기"}
      <span
        className="text-[12px] leading-none text-muted transition-transform"
        style={{ transform: allOpen ? "rotate(180deg)" : "rotate(0deg)" }}
      >
        ⌄
      </span>
    </button>
  );

  return (
    <div className="rounded-[8px] border border-hairline bg-canvas">
      {/* 헤더 */}
      <div className="border-b border-hairline px-8 pb-[22px] pt-[26px]">
        <span className="mb-2 block text-[12px] font-semibold uppercase tracking-[1px] text-muted">
          {stage.label} · {stage.sub}
        </span>
        <div className="flex flex-wrap items-center gap-2.5">
          <h2 className="m-0 text-[28px] font-bold leading-[1.2] tracking-[-0.25px] text-ink">
            {subject.title}
          </h2>
          {available ? (
            <span className="inline-block rounded-[3px] px-2 py-0.5 text-[12px] font-medium leading-[1.2]" style={{ background: "#DDEDEA", color: "#0F7B6C" }}>
              학습 가능
            </span>
          ) : (
            <span className="inline-block rounded-[3px] px-2 py-0.5 text-[12px] font-medium leading-[1.2]" style={{ background: "#EBECED", color: "#64645F" }}>
              {locked ? MVP_LOCK_BADGE : "준비 중"}
            </span>
          )}
        </div>
        <p className="mt-2.5 text-[15px] leading-[1.55] text-secondary">{subject.oneLiner}</p>

        {available ? (
          <>
            {/* 과목별 상세 진단 — 이 과목의 전체 장에서 무작위 출제된다.
                학습 CTA 위에 두는 이유: 어디부터 볼지 모르는 사람이 먼저 만나야 할
                선택지이기 때문이다(진단 → 로드맵 → 학습 순서). */}
            {diagnosisKey && (
              <Link
                href={`/diagnosis?subject=${diagnosisKey}`}
                className="mt-[18px] flex items-center justify-between gap-3 rounded-[6px] border border-primary/40 bg-accent-surface px-[18px] py-3 transition-colors hover:bg-accent-surface/70"
              >
                <span className="min-w-0">
                  <span className="block text-[14px] font-semibold text-primary">
                    {subject.title} 실력 진단하기
                  </span>
                  <span className="mt-0.5 block text-[12.5px] leading-[1.45] text-secondary">
                    이 과목 전체 장에서 무작위 출제 — 장 단위 강·약점과 학습 순서를 받습니다
                  </span>
                </span>
                <span className="shrink-0 text-[14px] font-semibold text-primary">→</span>
              </Link>
            )}

            <div className="mt-[18px] flex flex-wrap items-center gap-3.5 rounded-[6px] border border-hairline px-[18px] py-3.5" style={{ background: "#F7F6F3" }}>
              <div className="min-w-[240px] flex-1">
                <p className="mb-0.5 text-[12px] font-semibold text-muted">
                  {resumeChapter ? "공부하던 곳" : "여기서 시작하세요"}
                </p>
                <p className="m-0 text-[14px] font-semibold text-ink">
                  {resumeChapter
                    ? `챕터 ${resumeIdx + 1} · ${resumeChapter.subs?.[resumeSectionIdx] ?? resumeChapter.title}`
                    : `챕터 1 · ${firstChapter?.title ?? ""}`}
                  {resumeChapter && (
                    <span className="ml-1 inline-block rounded-[3px] px-1.5 py-0.5 text-[11px] font-medium leading-[1.2]" style={{ background: "#DDEBF1", color: "#0B6E99" }}>
                      공부 중 {resumeSectionIdx + 1}/{resumeChapter.subs?.length ?? 0}
                    </span>
                  )}
                </p>
              </div>
              <div className="flex gap-2.5">
                {resumeHref && (
                  <Link href={resumeHref} className="inline-block rounded-[4px] px-[18px] py-[11px] text-[14px] font-medium leading-none text-on-dark" style={{ background: "#EB5757" }}>
                    {resumeChapter ? "이어서 학습" : "학습 시작"}
                  </Link>
                )}
                {resumeChapter && startHref && (
                  <Link href={startHref} className="inline-block rounded-[4px] border px-[17px] py-2.5 text-[14px] font-medium leading-none text-ink" style={{ background: "#FFFFFF", borderColor: "#D3D1CB" }}>
                    처음부터
                  </Link>
                )}
              </div>
            </div>
            <div className="mt-3 flex items-center gap-2.5">
              <span className="block h-[5px] w-[140px] shrink-0 overflow-hidden rounded-[2px]" style={{ background: "#EBECED" }}>
                <span className="block h-full" style={{ width: `${prog?.percent ?? 0}%`, background: "#219653" }} />
              </span>
              <span className="text-[13px] font-semibold text-ink">{prog?.percent ?? 0}%</span>
              <span className="text-[13px] text-muted">
                {prog ? `${prog.doneSections}/${prog.totalSections} 완료` : "진도 불러오는 중"} · {subject.chapters.length}개 챕터 · 권장 선행 없음
              </span>
              <span className="ml-auto">{toggleAllButton}</span>
            </div>
          </>
        ) : locked ? (
          <p className="mt-4 rounded-[4px] border border-hairline px-3.5 py-2.5 text-[13px] leading-[1.5] text-muted" style={{ background: "#F7F6F3" }}>
            {MVP_LOCK_NOTE}
          </p>
        ) : (
          <>
            <p className="mt-4 rounded-[4px] border border-hairline px-3.5 py-2.5 text-[13px] leading-[1.5] text-muted" style={{ background: "#F7F6F3" }}>
              콘텐츠 준비 중인 과목입니다 — 아래에서 목차를 미리 볼 수 있습니다.
            </p>
            {subject.id === "machine-learning" && (
              <Link
                href="/preview/ml"
                className="mt-3 inline-flex items-center gap-1.5 rounded-[4px] border border-primary/40 bg-canvas px-3.5 py-2 text-[13px] font-medium text-primary transition-colors hover:bg-accent-surface"
              >
                미리보기 — 5.3·5.4 열람 가능 →
              </Link>
            )}
          </>
        )}
      </div>

      {/* 챕터 목차 — 준비 중 과목은 진도율 행이 없어 목차 상단 우측에 전체 열기/접기 배치.
          MVP 미제공 과목은 목차 자체를 렌더하지 않는다(사용자 확정 2026-08-05). */}
      {!locked && (
      <div className="px-8 pb-6 pt-2">
        {!available && (
          <div className="flex items-center justify-end pb-1 pt-2.5">{toggleAllButton}</div>
        )}
        {subject.chapters.map((ch, i) => (
          <ChapterRow
            key={ch.title}
            ch={ch}
            no={i + 1}
            open={openSet.has(i)}
            onToggle={() => toggleChapter(i)}
            available={available}
            trackId={subject.trackId}
            progress={prog?.chapters.get(i)}
            loggedIn={loggedIn}
            onScored={onScored}
          />
        ))}
      </div>
      )}
    </div>
  );
}

export function CurriculumV2() {
  const [selectedId, setSelectedId] = useState<string>("math");
  const subject = ALL_SUBJECTS.find((s) => s.id === selectedId) ?? ALL_SUBJECTS[0];

  /* 딥링크 — /curriculum?subject=machine-learning (admin 보드 카드 등에서 진입).
     MVP 미제공 과목은 딥링크로도 열지 않는다 — 카드 클릭만 막으면 URL로 우회된다. */
  useEffect(() => {
    const q = new URLSearchParams(window.location.search).get("subject");
    if (q && isMvpSubject(q) && ALL_SUBJECTS.some((s) => s.id === q)) setSelectedId(q);
  }, []);

  /* 퍼널 — 로드맵(커리큘럼) 진입. 진단·가입 다음에 사람들이 어디까지 보고
     이탈하는지 보려면 이 지점이 필요하다. 마운트 1회만 쏜다. */
  useEffect(() => {
    postEvent("roadmap_visit");
  }, []);

  /* 실제 진도(2026-08-05) — 서버에서 읽어 과목·챕터·절 진도를 계산한다.
     이력이 있으면 **마지막으로 학습한 과목**을 자동 선택한다. 딥링크(?subject=)가
     있으면 그쪽이 이긴다 — 명시적 의도가 추론보다 우선이다. */
  const [loggedIn, setLoggedIn] = useState(false);
  useEffect(() => {
    const sync = () => setLoggedIn(getStoredUser() !== null);
    sync();
    window.addEventListener(AUTH_EVENT, sync);
    return () => window.removeEventListener(AUTH_EVENT, sync);
  }, []);

  const [progressDoc, setProgressDoc] = useState<ProgressDoc | null>(null);
  useEffect(() => {
    // alive 가드를 두지 않는다 — StrictMode 이중 마운트에서 첫 cleanup이 응답보다
    // 먼저 돌아 결과가 통째로 버려졌다. React 18은 언마운트 후 setState를 무시한다.
    void getProgress().then((doc) => {
      setProgressDoc(doc);
      const deeplinked = new URLSearchParams(window.location.search).get("subject");
      if (deeplinked) return;
      const latest = latestSubjectId(ALL_SUBJECTS.filter((s) => isMvpSubject(s.id)), doc);
      if (latest) setSelectedId(latest);
    });
  }, []);

  /* 장 진단 채점 직후 다시 읽는다 — 과목 자동 선택은 하지 않는다. 진단 도중 화면이
     다른 과목으로 옮겨 가면 방금 본 결과와 목차가 어긋난다. */
  const reloadProgress = useCallback(() => {
    void getProgress().then(setProgressDoc);
  }, []);

  const prog = progressDoc ? subjectProgress(subject, progressDoc) : null;

  return (
    <div className="min-h-screen bg-canvas">
      {/* 페이지 헤더 */}
      <div className="mx-auto max-w-[1200px] px-6 pb-9 pt-14">
        <h1 className="m-0 mb-3.5 font-heading text-[44px] font-bold leading-[1.08] tracking-[-0.875px] text-ink">
          AI 엔지니어 커리큘럼
        </h1>
        <p className="m-0 max-w-[620px] text-[16px] leading-[1.55] text-secondary">
          기초 → 코어 → LLM·에이전트 코어 → 전공 브랜치 → 수렴, 다섯 단계의 흐름입니다. 순서는 추천 경로일 뿐 — 배경이 있다면 원하는 과목부터 자유롭게 시작하세요.
        </p>
      </div>

      {/* 흐름 맵 + 상세 */}
      <div className="mx-auto grid max-w-[1200px] grid-cols-1 items-start gap-10 px-6 pb-24 lg:grid-cols-[400px_1fr]">
        <FlowMap selectedId={selectedId} onPick={setSelectedId} progressDoc={progressDoc} />
        <div className="lg:sticky lg:top-[80px] lg:max-h-[calc(100vh-96px)] lg:overflow-y-auto">
          <Detail
            key={subject.id}
            subject={subject}
            prog={prog}
            loggedIn={loggedIn}
            onScored={reloadProgress}
          />
        </div>
      </div>
    </div>
  );
}

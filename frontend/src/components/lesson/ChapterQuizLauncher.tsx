"use client";

/**
 * 장 진단 진입 버튼 — 누르는 순간에야 문항을 받아 온다.
 *
 * 커리큘럼 한 화면에는 챕터가 열 개 넘게 있고 챕터마다 문항이 수십 개다. 목록을 그릴
 * 때 미리 받아 두면 대부분 열어 보지도 않을 문항을 매번 내려받게 된다. 그래서 버튼은
 * 자기 챕터의 문항을 **클릭 시점에** 받고, 받는 동안 자기 라벨로 상태를 말한다.
 */

import { useState } from "react";
import {
  ChapterQuizModal,
  type ChapterQuizSection,
} from "@/components/lesson/ChapterQuizModal";
import { getLessonQuizAuthed, getViz } from "@/lib/api";
import type { LessonQuiz, VizBundle } from "@/lib/types";

export function ChapterQuizLauncher({
  lessonId,
  chapterTitle,
  sections,
  label = "진단 문제 풀기",
  className,
  onScored,
}: {
  lessonId: string;
  chapterTitle: string;
  sections: ChapterQuizSection[];
  label?: string;
  className?: string;
  onScored?: () => void;
}) {
  const [loading, setLoading] = useState(false);
  const [failed, setFailed] = useState(false);
  const [loaded, setLoaded] = useState<{ quiz: LessonQuiz; viz: VizBundle | null } | null>(
    null
  );

  async function open() {
    if (loading) return;
    if (loaded) return; // 이미 받아 뒀으면 모달만 다시 연다
    setLoading(true);
    setFailed(false);
    try {
      // 공개 경로로 받으면 1절 문항만 온다(비로그인 게이트) — 자기 토큰으로 받는다.
      const [quiz, viz] = await Promise.all([
        getLessonQuizAuthed(lessonId),
        getViz(lessonId),
      ]);
      if (!quiz) {
        setFailed(true);
        return;
      }
      setLoaded({ quiz, viz });
    } catch {
      setFailed(true);
    } finally {
      setLoading(false);
    }
  }

  return (
    <>
      <button
        type="button"
        onClick={(e) => {
          // 챕터 행 전체가 펼치기 토글이라 클릭이 위로 새면 목차가 같이 접힌다.
          e.stopPropagation();
          void open();
        }}
        disabled={loading}
        className={
          className ??
          "shrink-0 rounded-[4px] border border-border-input bg-canvas px-3 py-1.5 text-[12.5px] font-medium leading-none text-secondary transition-colors hover:bg-surface-muted hover:text-ink disabled:opacity-60"
        }
      >
        {loading ? "여는 중…" : failed ? "다시 시도" : label}
      </button>

      {loaded ? (
        <ChapterQuizModal
          lessonId={lessonId}
          chapterTitle={chapterTitle}
          sections={sections}
          quiz={loaded.quiz}
          viz={loaded.viz}
          onScored={onScored}
          onClose={() => setLoaded(null)}
        />
      ) : null}
    </>
  );
}

"use client";

import type { LessonRef, ProgressDoc } from "@/lib/types";

/* 진행 상태 3단계 (F-CURR-001): 시작하지 않음 → 진행 중 → 완료됨
 * CurriculumBrowser·CurriculumV2·레슨 페이지 커리큘럼 목차(CurriculumToc)의 정본.
 *
 * 2026-08-06 색 규칙 확정(사용자):
 *   회색 = 손대지 않음 / **노랑 = 진행 중** / 초록 = 클리어.
 * 이전에는 "진행 중"이 화면마다 달랐고(브라우저는 초록 테두리, 커리큘럼 상세는 파랑)
 * 초록 테두리는 멀리서 완료와 구분되지 않았다. */
export type DotState = "done" | "studying" | "idle";

export const DOT_LABEL: Record<DotState, string> = {
  idle: "시작하지 않음",
  studying: "진행 중",
  done: "완료됨",
};

export function dotClass(state: DotState): string {
  switch (state) {
    case "done":
      return "bg-success";
    case "studying":
      return "bg-partial";
    default:
      return "bg-dot-idle";
  }
}

export function Dot({ state, size = 13 }: { state: DotState; size?: number }) {
  return (
    <span
      className={`inline-block rounded-full ${dotClass(state)}`}
      style={{ width: size, height: size }}
    />
  );
}

/** progress.cell_states 키("{lesson_id}::{cell_id}") → 공부 중 레슨 집합(완료 제외). */
export function studyingFrom(cellStateKeys: string[], completed: Set<string>): Set<string> {
  const s = new Set<string>();
  for (const key of cellStateKeys) {
    const lessonId = key.split("::")[0];
    if (lessonId && !completed.has(lessonId)) s.add(lessonId);
  }
  return s;
}

/** 절 점검 성적 한 건 — ProgressDoc.section_quiz의 값 모양. */
export type SectionQuizScore = { total: number; correct: number };

/**
 * 한 절의 도트 색을 정하는 **단일 규칙** (2026-08-06).
 *
 * 점검 문제 성적이 열람 상태보다 세다. 절을 끝까지 읽어 completed가 됐더라도 그 절의
 * 문제를 다 맞히지 못했다면 초록이 아니라 노랑이다 — 도트가 "어디가 약한가"를
 * 말해 주어야 학습 전 장 진단이 의미를 갖는다. 반대로 아직 읽지 않았어도 장 진단에서
 * 그 절의 문제를 모두 맞혔다면 초록으로 둔다.
 *
 * 다만 **완료 수(진도 %)는 열람 기준 그대로다** — 문제를 맞혔다는 이유로 읽지도 않은
 * 절이 완료로 세어지면 "0/67 완료"가 실제 학습량보다 앞서 나간다.
 */
export function sectionDotState(
  read: "studying" | "completed" | undefined,
  quiz: SectionQuizScore | undefined
): DotState {
  if (quiz && quiz.total > 0) {
    // 풀었는데 다 못 맞혔으면 열람이 완료여도 노랑이다.
    return quiz.correct >= quiz.total ? "done" : "studying";
  }
  if (read === "completed") return "done";
  if (read === "studying") return "studying";
  return "idle";
}

/** 도트 툴팁 — 성적이 있으면 몇 문항을 맞혔는지까지 알려 준다. */
export function dotTitle(state: DotState, quiz: SectionQuizScore | undefined): string {
  if (quiz && quiz.total > 0) {
    return `${DOT_LABEL[state]} · 점검 ${quiz.total}문항 중 ${quiz.correct}문항 정답`;
  }
  return DOT_LABEL[state];
}

/** 세부 목차(sub_topics)별 진행 도트 — section_states("{lesson_id}::{section_id}") 매핑. */
export function subTopicDotStates(
  lesson: LessonRef,
  lessonId: string,
  done: boolean,
  sectionStates: NonNullable<ProgressDoc["section_states"]>,
  sectionQuiz?: ProgressDoc["section_quiz"]
): DotState[] | undefined {
  return lesson.sub_topics?.map<DotState>((st) => {
    const key = st.section_id ? `${lessonId}::${st.section_id}` : null;
    const state = sectionDotState(
      key ? sectionStates[key]?.status : undefined,
      key ? sectionQuiz?.[key] : undefined
    );
    // 레슨 전체가 완료로 기록됐어도 점검을 놓친 절은 노랑을 지킨다.
    if (state === "idle" && done) return "done";
    return state;
  });
}

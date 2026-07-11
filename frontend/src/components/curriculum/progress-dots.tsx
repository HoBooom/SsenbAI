"use client";

import type { LessonRef, ProgressDoc } from "@/lib/types";

/* 진행 상태 3단계 (F-CURR-001): 시작하지 않음 → 공부 중 → 완료됨
 * CurriculumBrowser와 레슨 페이지 커리큘럼 목차(CurriculumToc)가 공유하는 정본. */
export type DotState = "done" | "studying" | "idle";

export const DOT_LABEL: Record<DotState, string> = {
  idle: "시작하지 않음",
  studying: "공부 중",
  done: "완료됨",
};

export function dotClass(state: DotState): string {
  switch (state) {
    case "done":
      return "bg-success";
    case "studying":
      return "border-2 border-success bg-canvas";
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

/** 세부 목차(sub_topics)별 진행 도트 — section_states("{lesson_id}::{section_id}") 매핑. */
export function subTopicDotStates(
  lesson: LessonRef,
  lessonId: string,
  done: boolean,
  sectionStates: NonNullable<ProgressDoc["section_states"]>
): DotState[] | undefined {
  return lesson.sub_topics?.map<DotState>((st) => {
    if (done) return "done";
    const s = st.section_id ? sectionStates[`${lessonId}::${st.section_id}`] : undefined;
    if (s?.status === "completed") return "done";
    if (s?.status === "studying") return "studying";
    return "idle";
  });
}

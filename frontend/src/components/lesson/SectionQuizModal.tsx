"use client";

/**
 * 섹션 점검 문제 모달 (F-QUIZ-001 — 계약 _workspace/contracts/decision-section-quiz.md §6).
 *
 * 흐름: 문항 하나씩 → 보기 선택 **즉시 정오 판정 + 해설** → "다음" → … → 마지막에 결과 요약.
 * 채점은 결정론(선택지 `correct` 매칭)이라 서버 왕복이 없다. 풀이·채점 자체는
 * QuizRunner가 갖는다 — 장 점검(ChapterQuizModal)과 같은 규칙을 쓰기 위해서다.
 *
 * 해설 규칙(사용자 확정): 정답 근거 + **고른 오답이 왜 틀렸는지**를 함께 보여준다.
 *
 * 닫기(X)는 곧바로 닫지 않는다 — 풀던 걸 잃으므로 "포기하시겠습니까?"로 한 번 받는다.
 * 단, 아직 아무 문항도 풀지 않았거나 이미 다 푼 뒤에는 잃을 게 없어 바로 닫는다.
 */

import { useState } from "react";
import { QuizRunner, type QuizAnswer } from "@/components/lesson/QuizRunner";
import { QuizModalShell } from "@/components/lesson/quiz-shell";
import { putSectionQuiz } from "@/lib/api";
import type { QuizItem, VizBundle } from "@/lib/types";

export function SectionQuizModal({
  items,
  lessonId,
  sectionId,
  sectionTitle,
  viz = null,
  onScored,
  onClose,
}: {
  items: QuizItem[];
  /** 성적 기록용 — 넘기지 않으면 채점만 하고 저장은 하지 않는다. */
  lessonId?: string;
  sectionId?: string;
  sectionTitle: string;
  /** 절의 시각자료 묶음 — 문항의 `viz_ref`가 가리키는 그림을 문두에 함께 띄운다. */
  viz?: VizBundle | null;
  /** 성적을 서버에 올린 뒤 호출 — 커리큘럼 도트를 새로 읽게 한다. */
  onScored?: () => void;
  onClose: () => void;
}) {
  const [answers, setAnswers] = useState<QuizAnswer[]>([]);
  const [done, setDone] = useState(false);
  const [confirmQuit, setConfirmQuit] = useState(false);
  // "다시 풀기"는 QuizRunner를 통째로 새로 마운트해 초기화한다 — 내부 상태를
  // 밖에서 되돌리는 리셋 경로를 따로 두면 초기화가 빠지는 필드가 생긴다.
  const [attempt, setAttempt] = useState(0);

  const total = items.length;
  const score = answers.filter((a) => a.correct).length;

  async function finish(finalAnswers: QuizAnswer[]) {
    setAnswers(finalAnswers);
    setDone(true);
    if (!lessonId || !sectionId || finalAnswers.length === 0) return;
    await putSectionQuiz({
      lesson_id: lessonId,
      sections: [
        {
          section_id: sectionId,
          total: finalAnswers.length,
          correct: finalAnswers.filter((a) => a.correct).length,
        },
      ],
    });
    onScored?.();
  }

  return (
    <QuizModalShell
      eyebrow="점검 문제"
      title={sectionTitle}
      dirty={!done && answers.length > 0}
      answeredCount={answers.length}
      confirmQuit={confirmQuit}
      onRequestQuitConfirm={() => setConfirmQuit(true)}
      onCancelQuit={() => setConfirmQuit(false)}
      onClose={onClose}
    >
      {done ? (
        <div className="px-6 py-8">
          <p className="text-[13px] text-muted">결과</p>
          <p className="mt-1 text-[28px] font-bold text-ink">
            {total}문항 중 {score}문항 정답
          </p>
          <p className="mt-3 text-[14px] leading-relaxed text-body-muted">
            {score === total
              ? "이 절의 판단 기준을 잡으셨습니다. 다음 절로 넘어가셔도 좋습니다."
              : "틀린 문항의 해설을 다시 읽어 보시면 어디서 갈렸는지 보입니다."}
          </p>
          <div className="mt-6 flex gap-2">
            <button
              type="button"
              onClick={() => {
                setAnswers([]);
                setDone(false);
                setAttempt((n) => n + 1);
              }}
              className="rounded-[4px] border border-border-input bg-canvas px-4 py-2.5 text-[14px] font-medium leading-none text-ink transition-colors hover:bg-surface-muted"
            >
              다시 풀기
            </button>
            <button
              type="button"
              onClick={onClose}
              className="rounded-[3px] bg-primary px-4 py-2.5 text-[14px] font-medium leading-none text-on-dark transition-colors hover:bg-primary-active"
            >
              닫기
            </button>
          </div>
        </div>
      ) : (
        <QuizRunner
          key={attempt}
          items={items}
          viz={viz}
          onAnswersChange={setAnswers}
          onFinish={finish}
        />
      )}
    </QuizModalShell>
  );
}

"use client";

/**
 * 장 진단 문제 (2026-08-06 사용자 확정) — 한 챕터의 **모든 절 문항**을 이어서 풀고
 * 절별로 어디가 되고 어디가 안 되는지 돌려준다.
 *
 * 쓰임은 두 자리다. 커리큘럼에서 학습 **전에** 눌러 어느 절부터 봐야 하는지 잡고,
 * 장의 마지막 절에서 학습 **후에** 눌러 장 전체가 남았는지 확인한다. 같은 기능이라
 * 컴포넌트도 하나다.
 *
 * 결과 화면이 절 점검과 다른 이유: 절 점검은 "이 절을 소화했는가" 하나만 답하면
 * 되지만, 장 진단은 **절 사이의 편차**가 전부다. 총점만 보여 주면 12문항 중 8문항을
 * 맞혔다는 사실만 남고 정작 어느 절로 가야 하는지는 알 수 없다.
 */

import { useMemo, useState } from "react";
import Link from "next/link";
import { QuizRunner, type QuizAnswer } from "@/components/lesson/QuizRunner";
import { QuizModalShell } from "@/components/lesson/quiz-shell";
import { putSectionQuiz } from "@/lib/api";
import type { LessonQuiz, QuizItem, VizBundle } from "@/lib/types";

/**
 * 절마다 뽑는 문항 수 (사용자 확정 2026-08-06).
 *
 * 절의 문항을 전부 넣으면 ml 챕터는 한 판이 36~64문항이 된다. 학습 **전에** 어디가
 * 약한지 보려고 푸는 것인데 그 길이면 진단을 하다가 지친다. 절당 3문항이면 그 절을
 * 아는지 모르는지는 충분히 갈린다 — 채점이 아니라 방향 잡기가 목적이다.
 * (절 하단 점검 문제는 그대로 전 문항이다. 거기는 "다 소화했는가"를 묻는 자리다.)
 */
const ITEMS_PER_SECTION = 3;

/**
 * 한 절에서 3문항 — 쉬운 것만 뽑히면 "아는 절"이 과대평가된다.
 *
 * 난이도를 돌아가며 뽑아 easy·medium·hard가 한 문항씩 들어가게 한다. 한 난이도가
 * 모자라면 다음 난이도가 그 자리를 채운다. 서버가 item_key 순으로 정렬해 주므로
 * 결과는 매번 같다 — 다시 풀 때 문항이 바뀌면 성적을 견줄 수 없다.
 */
function pickForDiagnosis(items: QuizItem[]): QuizItem[] {
  if (items.length <= ITEMS_PER_SECTION) return items;
  const tiers: Record<string, QuizItem[]> = { easy: [], medium: [], hard: [] };
  for (const it of items) (tiers[it.difficulty] ?? tiers.medium)!.push(it);

  const out: QuizItem[] = [];
  for (let round = 0; out.length < ITEMS_PER_SECTION; round += 1) {
    let picked = false;
    for (const tier of ["easy", "medium", "hard"] as const) {
      const item = tiers[tier]![round];
      if (!item) continue;
      out.push(item);
      picked = true;
      if (out.length >= ITEMS_PER_SECTION) break;
    }
    if (!picked) break; // 모든 난이도가 바닥남
  }
  return out;
}

/** 장 진단이 다루는 절 하나 — `no`는 /s/{no}의 1-based 번호다. */
export interface ChapterQuizSection {
  id: string;
  title: string;
  no: number;
}

/** 절별 성적 등급 — 도트(3색)와 달리 결과 화면에서는 "여기부터"를 따로 세운다. */
type Tier = "solid" | "shaky" | "gap";

function tierOf(correct: number, total: number): Tier {
  if (correct >= total) return "solid";
  return correct * 2 >= total ? "shaky" : "gap";
}

const TIER_STYLE: Record<Tier, { label: string; bg: string; fg: string }> = {
  solid: { label: "탄탄합니다", bg: "#DDEDEA", fg: "#0F7B6C" },
  shaky: { label: "복습 권장", bg: "#FBF3DB", fg: "#B08800" },
  gap: { label: "여기부터", bg: "#FBE4E4", fg: "#E03E3E" },
};

export function ChapterQuizModal({
  lessonId,
  chapterTitle,
  sections,
  quiz,
  viz = null,
  onScored,
  onClose,
}: {
  lessonId: string;
  chapterTitle: string;
  /** 커리큘럼 sub_topics 순서. 문항은 이 순서대로 이어 붙인다. */
  sections: ChapterQuizSection[];
  quiz: LessonQuiz;
  viz?: VizBundle | null;
  onScored?: () => void;
  onClose: () => void;
}) {
  const [answers, setAnswers] = useState<QuizAnswer[]>([]);
  const [done, setDone] = useState(false);
  const [confirmQuit, setConfirmQuit] = useState(false);
  const [attempt, setAttempt] = useState(0);

  /* 문항을 한 줄로 펴고, 각 문항이 어느 절에서 왔는지 나란히 들고 간다.
     QuizRunner는 절을 모르는 채 순서대로만 진행하므로 되돌릴 열쇠가 여기 있어야 한다. */
  const { items, ownerIdx } = useMemo(() => {
    const flat: QuizItem[] = [];
    const owner: number[] = [];
    sections.forEach((section, si) => {
      for (const item of pickForDiagnosis(quiz.sections[section.id] ?? [])) {
        flat.push(item);
        owner.push(si);
      }
    });
    return { items: flat, ownerIdx: owner };
  }, [sections, quiz]);

  /** 절별 (맞힌 수, 푼 수) — 중도 포기 시에도 푼 만큼만 계산된다. */
  const perSection = useMemo(() => {
    const rows = sections.map(() => ({ correct: 0, total: 0 }));
    answers.forEach((a, i) => {
      const si = ownerIdx[i];
      const row = si === undefined ? undefined : rows[si];
      if (!row) return;
      row.total += 1;
      if (a.correct) row.correct += 1;
    });
    return rows;
  }, [answers, ownerIdx, sections]);

  const score = answers.filter((a) => a.correct).length;
  const solidCount = perSection.filter((r) => r.total > 0 && r.correct >= r.total).length;
  // "여기부터" — 앞에서부터 처음으로 완벽하지 않은 절. 커리큘럼 순서를 그대로 따른다.
  const firstWeak = perSection.findIndex((r) => r.total > 0 && r.correct < r.total);
  const startSection = firstWeak >= 0 ? sections[firstWeak] : sections[0];

  async function finish(finalAnswers: QuizAnswer[]) {
    setAnswers(finalAnswers);
    setDone(true);

    const rows = sections.map(() => ({ correct: 0, total: 0 }));
    finalAnswers.forEach((a, i) => {
      const si = ownerIdx[i];
      const row = si === undefined ? undefined : rows[si];
      if (!row) return;
      row.total += 1;
      if (a.correct) row.correct += 1;
    });
    const payload = sections
      .map((s, i) => ({ section_id: s.id, ...rows[i]! }))
      .filter((r) => r.total > 0);
    if (payload.length === 0) return;

    await putSectionQuiz({ lesson_id: lessonId, sections: payload });
    onScored?.();
  }

  return (
    <QuizModalShell
      eyebrow="장 진단"
      title={chapterTitle}
      dirty={!done && answers.length > 0}
      answeredCount={answers.length}
      confirmQuit={confirmQuit}
      onRequestQuitConfirm={() => setConfirmQuit(true)}
      onCancelQuit={() => setConfirmQuit(false)}
      onClose={onClose}
    >
      {items.length === 0 ? (
        <div className="px-6 py-10 text-center">
          <p className="text-[15px] font-bold text-ink">아직 진단 문항이 없습니다</p>
          <p className="mt-2 text-[13.5px] leading-relaxed text-body-muted">
            이 챕터의 점검 문항은 준비 중입니다. 먼저 본문을 읽어 보세요.
          </p>
        </div>
      ) : done ? (
        <div className="px-6 py-7">
          <p className="text-[13px] text-muted">진단 결과</p>
          <p className="mt-1 text-[26px] font-bold text-ink">
            {answers.length}문항 중 {score}문항 정답
          </p>
          <p className="mt-2 text-[14px] leading-relaxed text-body-muted">
            {solidCount === sections.length
              ? "모든 절이 탄탄합니다. 다음 챕터로 넘어가셔도 좋습니다."
              : `${sections.length}개 절 가운데 ${solidCount}개가 탄탄합니다. 아래에서 약한 절부터 시작하세요.`}
          </p>

          <ul className="mt-5 flex list-none flex-col gap-1 p-0">
            {sections.map((section, i) => {
              const row = perSection[i]!;
              if (row.total === 0) return null;
              const tier = tierOf(row.correct, row.total);
              const style = TIER_STYLE[tier];
              return (
                <li key={section.id}>
                  <Link
                    href={`/lessons/${lessonId}/s/${section.no}`}
                    className="flex items-center gap-3 rounded-[4px] px-3 py-2.5 transition-colors hover:bg-surface-muted"
                  >
                    <span className="w-[18px] shrink-0 text-[12px] font-semibold text-faint">
                      {section.no}
                    </span>
                    <span className="min-w-0 flex-1 text-[14px] leading-[1.5] text-ink">
                      {section.title}
                    </span>
                    <span className="shrink-0 text-[13px] font-medium tabular-nums text-body-muted">
                      {row.correct}/{row.total}
                    </span>
                    <span
                      className="inline-block w-[62px] shrink-0 rounded-[3px] py-[3px] text-center text-[11.5px] font-medium leading-[1.2]"
                      style={{ background: style.bg, color: style.fg }}
                    >
                      {style.label}
                    </span>
                  </Link>
                </li>
              );
            })}
          </ul>

          <div className="mt-6 flex flex-wrap gap-2">
            {startSection ? (
              <Link
                href={`/lessons/${lessonId}/s/${startSection.no}`}
                className="rounded-[3px] bg-primary px-4 py-2.5 text-[14px] font-medium leading-none text-on-dark transition-colors hover:bg-primary-active"
              >
                {firstWeak >= 0
                  ? `${startSection.no}절부터 학습하기`
                  : "처음부터 다시 훑어보기"}
              </Link>
            ) : null}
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
              className="rounded-[4px] border border-border-input bg-canvas px-4 py-2.5 text-[14px] font-medium leading-none text-ink transition-colors hover:bg-surface-muted"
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
          sectionLabelOf={(i) => {
            const si = ownerIdx[i];
            return si === undefined ? null : sections[si]?.title ?? null;
          }}
        />
      )}
    </QuizModalShell>
  );
}

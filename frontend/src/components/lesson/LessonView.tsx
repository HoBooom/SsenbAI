import type { AppliedDoc, ConceptDoc, Lesson, Notebook, VizBundle } from "@/lib/types";
import { ConceptPane } from "@/components/concept/ConceptPane";
import { PracticePane } from "@/components/notebook/PracticePane";
import { ArchitectureDiagram } from "@/components/architecture/ArchitectureDiagram";
import { ButtonLink } from "@/components/ui/Button";
import { CurriculumToc } from "./CurriculumToc";
import { ResizableSplit } from "./ResizableSplit";

export const TRACK_TITLE: Record<string, string> = {
  ml: "기계학습",
  nlp: "자연어처리",
  cv: "컴퓨터 비전",
  math: "수학 for 인공지능",
  programming: "프로그래밍·데이터 for 인공지능",
};

/**
 * 레슨 프레젠테이션 — 서버 페이지(발행본)와 검수 미리보기(클라이언트 폴백)가 공유.
 * notebook==null이면 개념 전용 레이아웃(content-schema §3).
 */
export function LessonView({
  lessonId,
  lesson,
  concept,
  notebook,
  applied,
  viz = null,
  previewBadge = false,
}: {
  lessonId: string;
  lesson: Lesson;
  concept: ConceptDoc;
  notebook: Notebook | null;
  applied: AppliedDoc | null;
  /** 섹션 media 시각화(index+에셋) */
  viz?: VizBundle | null;
  /** 검수 미리보기(미발행 콘텐츠) 표기 */
  previewBadge?: boolean;
}) {
  const m = lesson.metadata;
  const outcome = applied?.applied_example.expected_outcome;
  const conceptOnly = notebook === null;

  return (
    <CurriculumToc lessonId={lessonId}>
      <div className="bg-canvas">
        {/* header — 2단(실습) 모드는 본문과 같은 전폭 좌측 정렬(px-5), 개념 전용은 기존 중앙 컨테이너 */}
        <div className={conceptOnly ? "mx-auto max-w-[1280px] px-6 pt-6" : "w-full px-5 pt-6"}>
        <div className="flex flex-wrap items-center gap-2 text-[13px] text-faint">
          <span>딥러닝</span>
          <span>›</span>
          <span>{TRACK_TITLE[m.track] ?? m.track}</span>
          <span>›</span>
          <span className="font-semibold text-primary">{m.title}</span>
        </div>
        <div className="mt-3 flex flex-wrap items-center gap-3">
          <h1 className="m-0 text-[30px] text-ink">{m.title}</h1>
          <span className="inline-flex h-8 w-8 items-center justify-center rounded-btn border border-hairline text-[15px] text-faint">
            ☆
          </span>
          <span className="rounded-pill bg-primary px-3 py-1 text-[12px] font-semibold text-on-dark">
            {m.track.toUpperCase()} · {m.level}
          </span>
          {conceptOnly && (
            <span className="rounded-pill bg-accent-surface px-3 py-1 text-[12px] font-semibold text-primary">
              개념 학습 레슨
            </span>
          )}
          {previewBadge && (
            <span className="rounded-pill border border-primary/40 bg-canvas px-3 py-1 text-[12px] font-semibold text-primary">
              검수 미리보기 · 미발행
            </span>
          )}
        </div>
        {applied && (
          <p className="mt-3 max-w-[920px] text-[15px] leading-relaxed text-muted">
            {applied.applied_example.problem_statement}
            {outcome && (
              <>
                {" "}
                목표 {outcome.metric} {outcome.realistic_range[0]}–
                {outcome.realistic_range[1]}.
              </>
            )}
          </p>
        )}
      </div>

      {conceptOnly ? (
        /* concept-only: 개념 단독, 읽기 좋은 본문 폭 (관련 논문·자료 버튼 없음) */
        <div className="mx-auto max-w-[860px] px-6 pb-20 pt-5">
          <ConceptPane concept={concept} viz={viz} showResources={false} />
        </div>
      ) : (
        /* two panes — 전폭 사용 + 가운데 리사이저블 스플리터(30~70%, 더블클릭 리셋) */
        <ResizableSplit
          className="w-full px-5 pb-16 pt-5"
          leftClassName="ssb-scroll self-stretch lg:sticky lg:top-4 lg:max-h-[calc(100vh-32px)] lg:self-start lg:overflow-y-auto"
          rightClassName="ssb-scroll self-stretch lg:sticky lg:top-4 lg:max-h-[calc(100vh-32px)] lg:self-start lg:overflow-y-auto"
          left={
            /* 산문 행 길이 보호 — 페인이 넓어져도 읽기 폭은 개념 전용과 같은 860px 캡 */
            <div className="mx-auto w-full max-w-[860px]">
              <ConceptPane concept={concept} viz={viz} />
              {applied && (
                <div className="mt-8 border-t border-hairline pt-6">
                  <h3 className="mb-3 text-[18px] font-bold text-ink">모델 아키텍처</h3>
                  <ArchitectureDiagram arch={applied.architecture} />
                </div>
              )}
            </div>
          }
          right={
            /* 회색 데스크 + 흰 노트북 시트(헤더는 시트 안 첫 요소) — PracticePane이 조립 */
            <PracticePane notebookId={lessonId} notebook={notebook!} />
          }
        />
      )}
      </div>
    </CurriculumToc>
  );
}

export function ComingSoon({ lessonId }: { lessonId: string }) {
  return (
    <div className="mx-auto max-w-[680px] px-6 py-24 text-center">
      <span className="inline-flex items-center rounded-pill border border-hairline bg-canvas px-3 py-1 text-[12px] text-faint">
        콘텐츠 준비 중
      </span>
      <h1 className="mt-4 text-[30px] text-ink">이 레슨은 아직 준비 중입니다</h1>
      <p className="mt-3 text-[15px] text-muted">
        아직 발행된 콘텐츠가 없습니다. (요청한 레슨:{" "}
        <code className="font-mono">{lessonId}</code>)
      </p>
      <div className="mt-8 flex justify-center gap-3">
        <ButtonLink href="/lessons/cv.image-classifier-cnn" variant="primary">
          데모 레슨 열기
        </ButtonLink>
        <ButtonLink href="/curriculum" variant="secondary">
          커리큘럼으로
        </ButtonLink>
      </div>
    </div>
  );
}

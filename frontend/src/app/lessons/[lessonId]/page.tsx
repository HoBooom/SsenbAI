import { getApplied, getConcept, getLesson, getNotebook } from "@/lib/api";
import { ConceptPane } from "@/components/concept/ConceptPane";
import { PracticePane } from "@/components/notebook/PracticePane";
import { ArchitectureDiagram } from "@/components/architecture/ArchitectureDiagram";
import { ButtonLink } from "@/components/ui/Button";

const TRACK_TITLE: Record<string, string> = {
  ml: "기계학습",
  nlp: "자연어처리",
  cv: "컴퓨터 비전",
  math: "인공지능 필수 수학",
};

export default async function LessonPage({
  params,
}: {
  params: Promise<{ lessonId: string }>;
}) {
  const { lessonId } = await params;
  const [lesson, concept, notebook, applied] = await Promise.all([
    getLesson(lessonId),
    getConcept(lessonId),
    getNotebook(lessonId),
    getApplied(lessonId),
  ]);

  if (!lesson || !concept || !notebook) {
    return <ComingSoon lessonId={lessonId} />;
  }

  const m = lesson.metadata;
  const outcome = applied?.applied_example.expected_outcome;

  return (
    <div className="bg-canvas">
      {/* header */}
      <div className="mx-auto max-w-[1280px] px-6 pt-6">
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

      {/* two panes */}
      <div className="mx-auto flex max-w-[1280px] flex-col items-start gap-9 px-6 pb-16 pt-5 lg:flex-row">
        {/* LEFT: concept */}
        <div className="ssb-scroll min-w-0 flex-1 self-stretch pr-2 lg:sticky lg:top-[84px] lg:max-h-[calc(100vh-104px)] lg:self-start lg:overflow-y-auto">
          <ConceptPane concept={concept} />
          {applied && (
            <div className="mt-8 border-t border-hairline pt-6">
              <h3 className="mb-3 text-[18px] font-bold text-ink">모델 아키텍처</h3>
              <ArchitectureDiagram arch={applied.architecture} />
            </div>
          )}
        </div>

        {/* RIGHT: practice */}
        <div className="ssb-scroll min-w-0 flex-1 self-stretch pl-0 lg:sticky lg:top-[84px] lg:max-h-[calc(100vh-104px)] lg:self-start lg:overflow-y-auto lg:border-l lg:border-hairline lg:pl-9">
          <PracticePane notebookId={lessonId} notebook={notebook} />
        </div>
      </div>
    </div>
  );
}

function ComingSoon({ lessonId }: { lessonId: string }) {
  return (
    <div className="mx-auto max-w-[680px] px-6 py-24 text-center">
      <span className="inline-flex items-center rounded-pill border border-hairline bg-canvas px-3 py-1 text-[12px] text-faint">
        콘텐츠 준비 중
      </span>
      <h1 className="mt-4 text-[30px] text-ink">이 레슨은 아직 준비 중입니다</h1>
      <p className="mt-3 text-[15px] text-muted">
        프로토타입에서는{" "}
        <code className="font-mono">cv.image-classifier-cnn</code> 레슨만 콘텐츠가
        작성되어 있습니다. (요청한 레슨:{" "}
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

export function generateStaticParams() {
  return [{ lessonId: "cv.image-classifier-cnn" }];
}

import { getApplied, getConcept, getLesson, getNotebook, getViz } from "@/lib/api";
import { LessonView } from "@/components/lesson/LessonView";
import { LessonPreviewClient } from "@/components/lesson/LessonPreviewClient";

/* api 모드: 요청 시 렌더(빌드 시 백엔드 불요). 콘텐츠 fetch는 60s 데이터 캐시(lib/api.ts). */
export const dynamic = "force-dynamic";

export default async function LessonPage({
  params,
}: {
  params: Promise<{ lessonId: string }>;
}) {
  const { lessonId } = await params;
  const [lesson, concept, notebook, applied, viz] = await Promise.all([
    getLesson(lessonId),
    getConcept(lessonId),
    getNotebook(lessonId),
    getApplied(lessonId),
    getViz(lessonId),
  ]);

  // 서버(무토큰)에서 못 얻은 레슨 = 미발행 또는 미저작 — 검수 권한 세션이면
  // 클라이언트 폴백이 토큰으로 재조회해 미리보기를 연다(아니면 "준비 중").
  if (!lesson || !concept) {
    return <LessonPreviewClient lessonId={lessonId} />;
  }

  return (
    <LessonView
      lessonId={lessonId}
      lesson={lesson}
      concept={concept}
      notebook={notebook}
      applied={applied}
      viz={viz}
    />
  );
}

export function generateStaticParams() {
  return [{ lessonId: "cv.image-classifier-cnn" }];
}

import { getConcept, getLesson, getViz } from "@/lib/api";
import { SectionView } from "@/components/lesson/SectionView";
import { LessonPreviewClient } from "@/components/lesson/LessonPreviewClient";
import { ComingSoon } from "@/components/lesson/LessonView";

/* api 모드: 요청 시 렌더. 콘텐츠 fetch는 60s 데이터 캐시(lib/api.ts). */
export const dynamic = "force-dynamic";

/** 세부 목차(개념 섹션) 단위 페이지 — /lessons/{lessonId}/s/{no} (1-based). */
export default async function SectionPage({
  params,
}: {
  params: Promise<{ lessonId: string; no: string }>;
}) {
  const { lessonId, no } = await params;
  const sectionNo = Number.parseInt(no, 10);
  if (!Number.isFinite(sectionNo) || sectionNo < 1) {
    return <ComingSoon lessonId={lessonId} />;
  }

  const [lesson, concept, viz] = await Promise.all([
    getLesson(lessonId),
    getConcept(lessonId),
    getViz(lessonId),
  ]);

  // 미발행 → 검수 권한 세션의 클라이언트 폴백(섹션 모드)
  if (!lesson || !concept) {
    return <LessonPreviewClient lessonId={lessonId} sectionNo={sectionNo} />;
  }
  if (sectionNo > concept.sections.length) {
    return <ComingSoon lessonId={lessonId} />;
  }

  return (
    <SectionView
      lessonId={lessonId}
      lesson={lesson}
      concept={concept}
      viz={viz}
      sectionNo={sectionNo}
    />
  );
}

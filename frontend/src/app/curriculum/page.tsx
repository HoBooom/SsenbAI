import { getCurriculum, getProgress, hasContent } from "@/lib/api";
import { DATA_SOURCE } from "@/lib/config";
import { CurriculumBrowser } from "@/components/curriculum/CurriculumBrowser";

/* api 모드: 요청 시 렌더(빌드 시 백엔드 불요). 콘텐츠 fetch는 60s 데이터 캐시(lib/api.ts). */
export const dynamic = "force-dynamic";

export default async function CurriculumPage() {
  // mock mode: full mock progress server-side. api mode: this resolves to an
  // empty doc on the server (no token) — CurriculumBrowser re-fetches
  // GET /me/progress on the client where the session lives.
  const [curriculum, progress] = await Promise.all([
    getCurriculum(),
    getProgress(),
  ]);

  // openable: api 모드 = 발행(published) 기준(서버가 진실원천 — 발행 즉시 진입 가능),
  //           mock 모드 = 로컬 번들 존재 기준(기존 동작).
  const openableIds: string[] = [];
  for (const track of curriculum.tracks) {
    for (const level of track.levels) {
      for (const lesson of level.lessons) {
        const id = `${track.id}.${lesson.slug}`;
        const openable =
          DATA_SOURCE === "api" ? lesson.status === "published" : hasContent(id);
        if (openable) openableIds.push(id);
      }
    }
  }

  // 공부 중 = 기록(정답 셀 또는 섹션 진도)이 있으나 미완료 (키: "{lesson_id}::{...}")
  const completedSet = new Set(progress.completed_lessons);
  const studyingIds = Array.from(
    new Set(
      [...Object.keys(progress.cell_states), ...Object.keys(progress.section_states ?? {})]
        .map((k) => k.split("::")[0])
        .filter((id) => id && !completedSet.has(id))
    )
  );

  return (
    <CurriculumBrowser
      curriculum={curriculum}
      completedIds={progress.completed_lessons}
      studyingIds={studyingIds}
      openableIds={openableIds}
      sectionStates={progress.section_states ?? {}}
    />
  );
}

import { getCurriculum, hasContent, MOCK_COMPLETED } from "@/lib/api";
import { CurriculumBrowser } from "@/components/curriculum/CurriculumBrowser";

export default async function CurriculumPage() {
  const curriculum = await getCurriculum();

  const openableIds: string[] = [];
  for (const track of curriculum.tracks) {
    for (const level of track.levels) {
      for (const lesson of level.lessons) {
        const id = `${track.id}.${lesson.slug}`;
        if (hasContent(id)) openableIds.push(id);
      }
    }
  }

  return (
    <CurriculumBrowser
      curriculum={curriculum}
      completedIds={[...MOCK_COMPLETED]}
      openableIds={openableIds}
    />
  );
}

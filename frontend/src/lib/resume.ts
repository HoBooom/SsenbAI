/**
 * "마지막에 학습하던 곳" 파생 — 상단 [학습하기] 진입점 (사용자 확정 2026-08-05).
 *
 * 서버 진도 문서에 "마지막 위치" 필드가 따로 없다. 대신 `section_states`가 절별
 * 갱신 시각을 들고 있어(가장 최근 = 마지막으로 본 절) 그것으로 되짚는다.
 *
 * 절 번호(`/s/{no}`)는 `concept.sections`의 1-based 인덱스인데, 그 순서는
 * curriculum.json의 `sub_topics` 순서와 같다. 다만 아직 `section_id`가 붙지
 * 않은 레슨이 있어(수학 11개 중 4개만 보유) 인덱스를 못 찾는 경우가 있다.
 * 그때는 **레슨 입구**로 보낸다 — 엉뚱한 절로 보내는 것보다 낫다.
 */
import curriculumJson from "@/content/curriculum.json";
import type { ProgressDoc } from "@/lib/types";

/** 학습 이력이 없는 로그인 유저의 진입점 — 과목을 직접 고르게 한다. */
export const LEARN_FALLBACK_HREF = "/curriculum";

type RawSubTopic = { section_id?: string };
type RawLesson = { slug: string; sub_topics?: RawSubTopic[] };
type RawCurriculum = { tracks: { id: string; levels: { lessons: RawLesson[] }[] }[] };

/** "{trackId}.{slug}" → section_id[] (배열 인덱스 + 1 = /s/{no}) */
const SECTION_IDS: ReadonlyMap<string, string[]> = (() => {
  const map = new Map<string, string[]>();
  for (const track of (curriculumJson as RawCurriculum).tracks) {
    for (const level of track.levels) {
      for (const lesson of level.lessons) {
        map.set(
          `${track.id}.${lesson.slug}`,
          (lesson.sub_topics ?? []).map((s) => s.section_id ?? "")
        );
      }
    }
  }
  return map;
})();

/** 절 경로 — section_id를 못 찾으면 레슨 입구. */
export function sectionHref(lessonId: string, sectionId: string): string {
  const idx = SECTION_IDS.get(lessonId)?.indexOf(sectionId) ?? -1;
  return idx >= 0 ? `/lessons/${lessonId}/s/${idx + 1}` : `/lessons/${lessonId}`;
}

/** "{lesson_id}::{child_id}" 분해 — 구분자가 없으면 null. */
function splitKey(key: string): [string, string] | null {
  const at = key.indexOf("::");
  return at > 0 ? [key.slice(0, at), key.slice(at + 2)] : null;
}

/** 최신 갱신 항목의 키 — ISO 문자열은 사전순 비교가 시각순과 일치한다. */
function latestKey(entries: Array<[string, string]>): string | null {
  let bestKey: string | null = null;
  let bestAt = "";
  for (const [key, at] of entries) {
    if (at > bestAt) {
      bestAt = at;
      bestKey = key;
    }
  }
  return bestKey;
}

/**
 * 진도 문서에서 마지막으로 학습하던 경로. 이력이 전혀 없으면 null.
 * 절 진도가 없어도 실습(cell) 기록이 있으면 그 레슨 입구로 되짚는다.
 */
export function resumeHrefFrom(progress: ProgressDoc): string | null {
  const section = latestKey(
    Object.entries(progress.section_states ?? {}).map(([k, v]) => [k, v.updated_at])
  );
  const fromSection = section && splitKey(section);
  if (fromSection) return sectionHref(fromSection[0], fromSection[1]);

  const cell = latestKey(
    Object.entries(progress.cell_states ?? {}).map(([k, v]) => [k, v.correct_at])
  );
  const fromCell = cell && splitKey(cell);
  if (fromCell) return `/lessons/${fromCell[0]}`;

  return null;
}

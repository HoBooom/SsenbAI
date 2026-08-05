/**
 * 커리큘럼 화면의 실제 진도 계산 (2026-08-05).
 *
 * 이전에는 `curriculum-data.ts`에 `progress: 9`·`progressDetail: "6/66 완료"`·
 * `studyingIdx: 0` 같은 값이 하드코딩돼 있어 **모든 사용자에게 같은 가짜 진도**가
 * 보였다. 서버 진도 문서(`section_states`)를 읽어 과목·챕터·절 단위로 다시 센다.
 *
 * 절 번호는 curriculum.json의 `sub_topics` 순서를 쓴다 — `lib/resume.ts`와 같은
 * 규칙이며, `section_id`가 아직 없는 레슨은 완료 수만 세고 위치는 잡지 못한다.
 */
import curriculumJson from "@/content/curriculum.json";
import { ALL_SUBJECTS, type CSubject } from "@/content/curriculum-data";
import {
  sectionDotState,
  type DotState,
  type SectionQuizScore,
} from "@/components/curriculum/progress-dots";
import type { ProgressDoc } from "@/lib/types";

type RawSubTopic = { section_id?: string };
type RawLesson = { slug: string; sub_topics?: RawSubTopic[] };
type RawCurriculum = { tracks: { id: string; levels: { lessons: RawLesson[] }[] }[] };

/** "{trackId}.{slug}" → section_id[] (인덱스 + 1 = /s/{no}) */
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

/** "{trackId}.{slug}" → 절 id 배열(인덱스 + 1 = /s/{no}). 없으면 빈 배열. */
export function sectionIdsOf(lessonId: string): string[] {
  return SECTION_IDS.get(lessonId) ?? [];
}

/** 계정 화면이 lesson_id만 갖고 챕터를 되짚을 때 쓰는 색인. */
export interface ChapterRef {
  lessonId: string;
  subjectId: string;
  subjectTitle: string;
  chapterNo: number;
  chapterTitle: string;
  /** 절 — 순서는 sub_topics(= /s/{no}) */
  sections: { id: string; title: string; no: number }[];
}

/**
 * "{trackId}.{slug}" → 챕터 정보.
 *
 * 진도 문서는 lesson_id만 들고 있어서, 계정의 기록 화면이 "무슨 과목 몇 장인지"를
 * 되짚으려면 커리큘럼 쪽 이름이 필요하다. 절 id는 curriculum.json, 절 제목은
 * curriculum-data가 정본이라 둘을 여기서 한 번만 맞춘다 — 화면마다 짝을 맞추면
 * 길이가 어긋난 챕터에서 판단이 갈린다.
 */
export function chapterIndex(): Map<string, ChapterRef> {
  const map = new Map<string, ChapterRef>();
  for (const subject of ALL_SUBJECTS) {
    if (!subject.trackId) continue;
    subject.chapters.forEach((ch, idx) => {
      if (!ch.slug) return;
      const lessonId = `${subject.trackId}.${ch.slug}`;
      const subs = ch.subs ?? [];
      const ids = SECTION_IDS.get(lessonId) ?? [];
      if (ids.length !== subs.length || !ids.every(Boolean)) return;
      map.set(lessonId, {
        lessonId,
        subjectId: subject.id,
        subjectTitle: subject.title,
        chapterNo: idx + 1,
        chapterTitle: ch.title,
        sections: ids.map((id, j) => ({ id, title: subs[j] ?? "", no: j + 1 })),
      });
    });
  }
  return map;
}

export interface ChapterProgress {
  /** 완료한 절 수 — **열람 기준**이다(점검 정답이 진도를 대신하지 않는다). */
  done: number;
  /** 가장 최근에 본 절의 0-based 인덱스. 없으면 null. */
  studyingIdx: number | null;
  /** 이 챕터에서 마지막으로 건드린 시각(ISO). 없으면 null. */
  lastAt: string | null;
  /** 절별 도트 상태 — 순서는 sub_topics(= /s/{인덱스+1}). */
  dots: DotState[];
  /** 절별 점검 성적 — 도트 툴팁과 장 진단 요약이 함께 쓴다. */
  quiz: (SectionQuizScore | undefined)[];
}

export interface SubjectProgress {
  /** 0~100 반올림 */
  percent: number;
  doneSections: number;
  totalSections: number;
  /** 챕터 인덱스 → 진도 */
  chapters: Map<number, ChapterProgress>;
  /** 가장 최근에 학습한 챕터 인덱스. 없으면 null. */
  resumeChapterIdx: number | null;
  /** 그 과목에서 마지막으로 학습한 시각(ISO). 과목 자동 선택에 쓴다. */
  lastAt: string | null;
}

/** 진도 문서에서 "{lesson_id}::{section_id}" → 상태·시각 맵을 만든다. */
function sectionMap(progress: ProgressDoc): Map<string, { done: boolean; at: string }> {
  const m = new Map<string, { done: boolean; at: string }>();
  for (const [key, st] of Object.entries(progress.section_states ?? {})) {
    m.set(key, { done: st.status === "completed", at: st.updated_at });
  }
  return m;
}

/** 한 과목의 진도. trackId나 챕터 slug가 없으면 빈 진도를 돌려준다. */
export function subjectProgress(subject: CSubject, progress: ProgressDoc): SubjectProgress {
  const states = sectionMap(progress);
  const chapters = new Map<number, ChapterProgress>();
  let doneSections = 0;
  let totalSections = 0;
  let resumeChapterIdx: number | null = null;
  let lastAt: string | null = null;

  subject.chapters.forEach((ch, idx) => {
    const subs = ch.subs ?? [];
    totalSections += subs.length;
    if (!subject.trackId || !ch.slug) return;

    const lessonId = `${subject.trackId}.${ch.slug}`;
    const ids = SECTION_IDS.get(lessonId) ?? [];
    let done = 0;
    let studyingIdx: number | null = null;
    let chapterLastAt: string | null = null;
    let touched = false;
    const dots: DotState[] = new Array(subs.length).fill("idle");
    const quiz: (SectionQuizScore | undefined)[] = new Array(subs.length).fill(undefined);

    // "공부하던 곳"은 **가장 최근에 본 절**이다. 예전에는 첫 미완료 절을 썼는데,
    // 앞 절들을 완료한 뒤 뒤로 더 나아가면 화면은 계속 앞자리를 가리켰다
    // (6절을 보는 중인데 4절이라고 표시됨).
    // forEach 대신 인덱스 루프 — 콜백 안의 대입은 TS 제어흐름 분석이 따라오지 못한다.
    for (let j = 0; j < ids.length; j += 1) {
      const sectionId = ids[j];
      if (!sectionId) continue;
      const key = `${lessonId}::${sectionId}`;
      const st = states.get(key);
      const score = progress.section_quiz?.[key];
      quiz[j] = score;
      dots[j] = sectionDotState(
        st ? (st.done ? "completed" : "studying") : undefined,
        score
      );
      if (score) touched = true;
      if (!st) continue;
      touched = true;
      if (st.done) done += 1;
      if (!chapterLastAt || st.at > chapterLastAt) {
        chapterLastAt = st.at;
        studyingIdx = j;
      }
    }

    doneSections += done;
    // 점검만 풀고 아직 읽지 않은 챕터도 기록이 있는 챕터다 — 여기서 빠지면
    // 장 진단 결과로 칠해진 도트가 다음 렌더에 통째로 사라진다.
    if (touched) {
      chapters.set(idx, { done, studyingIdx, lastAt: chapterLastAt, dots, quiz });
      // ISO 문자열은 사전순 비교가 시각순과 일치한다.
      if (chapterLastAt && (!lastAt || chapterLastAt > lastAt)) {
        lastAt = chapterLastAt;
        resumeChapterIdx = idx;
      }
    }
  });

  return {
    percent: totalSections ? Math.round((doneSections / totalSections) * 100) : 0,
    doneSections,
    totalSections,
    chapters,
    resumeChapterIdx,
    lastAt,
  };
}

/** 여러 과목 중 가장 최근에 학습한 과목 id. 이력이 없으면 null. */
export function latestSubjectId(
  subjects: CSubject[],
  progress: ProgressDoc
): string | null {
  let bestId: string | null = null;
  let bestAt = "";
  for (const s of subjects) {
    const p = subjectProgress(s, progress);
    if (p.lastAt && p.lastAt > bestAt) {
      bestAt = p.lastAt;
      bestId = s.id;
    }
  }
  return bestId;
}

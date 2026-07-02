import Link from "next/link";
import type { Curriculum } from "@/lib/types";
import { hasContent } from "@/lib/api";
import { SectionEyebrow, WindowDots } from "./primitives";

const FILTERS = ["머신러닝", "자연어처리", "컴퓨터비전"];
const PASTELS = ["bg-pastel-blue", "bg-pastel-amber", "bg-pastel-green"];
const TONES = ["bg-tone-a", "bg-tone-b", "bg-tone-c", "bg-tone-d"];
const TRACK_LABEL: Record<string, string> = {
  ml: "ML",
  nlp: "NLP",
  cv: "CV",
  math: "MATH",
};

interface Course {
  key: string;
  track: string;
  level: string;
  title: string;
  sub: string;
  href: string;
}

/** Flatten a few notable lessons (openable one first) for the scroller. */
function pickCourses(curriculum: Curriculum): Course[] {
  const all: Course[] = [];
  for (const track of curriculum.tracks) {
    if (track.id === "math") continue;
    for (const level of track.levels) {
      for (const lesson of level.lessons) {
        const id = `${track.id}.${lesson.slug}`;
        all.push({
          key: id,
          track: track.id,
          level: level.level,
          title: lesson.title,
          sub: lesson.description ?? "",
          href: hasContent(id) ? `/lessons/${id}` : "/curriculum",
        });
      }
    }
  }
  all.sort((a, b) => (hasContent(b.key) ? 1 : 0) - (hasContent(a.key) ? 1 : 0));
  return all.slice(0, 6);
}

export function PopularLessons({ curriculum }: { curriculum: Curriculum }) {
  const courses = pickCourses(curriculum);

  return (
    <section className="bg-canvas pb-[86px] pt-10">
      <div className="mx-auto flex max-w-[1200px] flex-col items-center gap-9 px-6 md:flex-row md:items-start">
        <div className="w-full max-w-[480px] flex-none text-center md:w-[250px] md:max-w-none md:text-left">
          <SectionEyebrow>LESSONS</SectionEyebrow>
          <h2 className="mt-2 text-[34px] leading-tight text-ink">체계적인 커리큘럼</h2>
          <p className="mt-3.5 text-[14px] leading-relaxed text-muted-2">
            초심자부터 전공생까지
            <br />
            탄탄하고 심도있는 컨텐츠를 제공합니다.
          </p>
          <div className="mt-4 flex flex-wrap justify-center gap-2 md:justify-start">
            {FILTERS.map((f) => (
              <span
                key={f}
                className="rounded-pill border border-border-chip px-3.5 py-[7px] text-[13px] font-medium text-strong"
              >
                {f}
              </span>
            ))}
          </div>
        </div>

        <div className="ssb-scroll flex w-full min-w-0 gap-[18px] overflow-x-auto pb-3.5 md:flex-1">
          {courses.map((c, i) => (
            <div key={c.key} className="flex gap-[18px]">
              {i % 2 === 1 && (
                <CodeThumb
                  tone={TONES[i % TONES.length]}
                  label={`${TRACK_LABEL[c.track] ?? c.track}.py`}
                />
              )}
              <CourseCard course={c} bg={PASTELS[i % PASTELS.length]} />
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

function CourseCard({ course, bg }: { course: Course; bg: string }) {
  return (
    <div
      className={`flex h-[236px] flex-[0_0_238px] flex-col rounded-lg p-5 ${bg}`}
    >
      <div className="flex items-center justify-between gap-2">
        <span className="rounded-pill bg-white/60 px-2.5 py-1 text-[11px] font-bold text-ink">
          {TRACK_LABEL[course.track] ?? course.track}
        </span>
        <span className="text-[11px] text-secondary">{course.level}</span>
      </div>
      <h3 className="mb-0 mt-auto text-[19px] font-bold leading-tight text-ink">
        {course.title}
      </h3>
      <p className="mt-[7px] line-clamp-2 text-[13px] leading-normal text-secondary">
        {course.sub}
      </p>
      <Link
        href={course.href}
        className="mt-4 inline-flex self-start rounded-btn bg-ink px-[15px] py-2.5 text-[13px] font-bold text-on-dark transition-transform duration-100 active:scale-95"
      >
        레슨 시작 →
      </Link>
    </div>
  );
}

function CodeThumb({ tone, label }: { tone: string; label: string }) {
  return (
    <div
      className={`relative h-[236px] flex-[0_0_176px] overflow-hidden rounded-lg ${tone}`}
    >
      <div className="absolute left-3.5 top-3.5">
        <WindowDots size={8} />
      </div>
      <div className="absolute left-3.5 right-3.5 top-[46px] flex flex-col gap-[9px]">
        <span className="skel h-[7px] w-[82%] rounded" />
        <span className="skel h-[7px] w-[58%] rounded opacity-70" />
        <span className="skel h-[7px] w-[70%] rounded opacity-70" />
        <span className="skel h-[7px] w-[40%] rounded opacity-50" />
      </div>
      <div className="absolute bottom-3.5 left-3.5 font-mono text-[11px] text-white/60">
        {label}
      </div>
    </div>
  );
}

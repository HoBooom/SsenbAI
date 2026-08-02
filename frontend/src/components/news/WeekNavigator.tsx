"use client";

import { useEffect, useState } from "react";

interface WeekLink {
  weekStart: string;
  label: string;
}

interface WeekNavigatorProps {
  weeks: WeekLink[];
  latestWeekStart: string;
}

export function WeekNavigator({ weeks, latestWeekStart }: WeekNavigatorProps) {
  const [activeWeek, setActiveWeek] = useState(latestWeekStart);

  useEffect(() => {
    const sections = weeks
      .map(({ weekStart }) => document.getElementById(`week-${weekStart}`))
      .filter((section): section is HTMLElement => section !== null);

    const observer = new IntersectionObserver(
      (entries) => {
        const visible = entries
          .filter((entry) => entry.isIntersecting)
          .sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);

        if (visible[0]?.target.id) {
          setActiveWeek(visible[0].target.id.replace("week-", ""));
        }
      },
      { rootMargin: "-128px 0px -62% 0px", threshold: 0 },
    );

    sections.forEach((section) => observer.observe(section));
    return () => observer.disconnect();
  }, [weeks]);

  return (
    <nav
      aria-label="주차별 뉴스 이동"
      className="sticky top-[57px] z-30 -mx-5 border-y border-hairline bg-canvas/95 px-5 py-3 backdrop-blur sm:-mx-6 sm:px-6"
    >
      <div className="mx-auto flex max-w-[1120px] gap-2 overflow-x-auto py-1 [scrollbar-width:none] [&::-webkit-scrollbar]:hidden">
        {weeks.map(({ weekStart, label }) => {
          const isActive = weekStart === activeWeek;

          return (
            <a
              key={weekStart}
              href={`#week-${weekStart}`}
              aria-current={isActive ? "location" : undefined}
              onClick={() => setActiveWeek(weekStart)}
              className={`inline-flex min-h-10 shrink-0 items-center justify-center rounded-sm border px-4 text-[14px] font-semibold transition-colors ${
                isActive
                  ? "border-ink-solid bg-ink-solid text-on-dark"
                  : "border-border-input bg-canvas text-secondary hover:border-ink-solid hover:text-ink"
              }`}
            >
              {label}
            </a>
          );
        })}
      </div>
    </nav>
  );
}

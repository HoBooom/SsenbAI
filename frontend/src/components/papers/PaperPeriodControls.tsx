"use client";

import { useRouter } from "next/navigation";
import { useEffect, useMemo, useState, useTransition } from "react";
import type { PaperPeriod, PaperTrendResponse } from "@/lib/types";

const PERIODS: { id: PaperPeriod; label: string; description: string }[] = [
  { id: "week", label: "주간 5편", description: "매주 선정한 다섯 편" },
  { id: "month", label: "월간 모아보기", description: "해당 달에 선정된 주요 논문" },
  { id: "year", label: "연간 모아보기", description: "해당 연도에 선정된 주요 논문" },
];

const DAY_MS = 86_400_000;

function parseDate(value: string): Date {
  const [year, month, day] = value.slice(0, 10).split("-").map(Number);
  return new Date(Date.UTC(year, month - 1, day));
}

function addDays(value: Date, days: number): Date {
  return new Date(value.getTime() + days * DAY_MS);
}

function startOfIsoWeek(value: Date): Date {
  const weekday = value.getUTCDay() || 7;
  return addDays(value, 1 - weekday);
}

function isoWeekParts(value: Date): { year: number; week: number } {
  const thursday = addDays(startOfIsoWeek(value), 3);
  const year = thursday.getUTCFullYear();
  const firstThursday = addDays(
    startOfIsoWeek(new Date(Date.UTC(year, 0, 4))),
    3
  );
  return { year, week: Math.round((thursday.getTime() - firstThursday.getTime()) / (7 * DAY_MS)) + 1 };
}

function isoWeekStart(year: number, week: number): Date {
  const firstMonday = startOfIsoWeek(new Date(Date.UTC(year, 0, 4)));
  return addDays(firstMonday, (week - 1) * 7);
}

function monthIndex(year: number, month: number): number {
  return year * 12 + month;
}

function compactDateRange(start: Date, end: Date): string {
  return `${start.getUTCMonth() + 1}.${start.getUTCDate()}–${end.getUTCMonth() + 1}.${end.getUTCDate()}`;
}

function periodParts(data: PaperTrendResponse) {
  if (data.period === "week") {
    const match = /^(\d{4})-W(\d{2})$/.exec(data.period_key);
    return { year: Number(match?.[1] ?? 2026), week: Number(match?.[2] ?? 1), month: 1 };
  }
  if (data.period === "month") {
    const match = /^(\d{4})-(\d{2})$/.exec(data.period_key);
    return { year: Number(match?.[1] ?? 2026), month: Number(match?.[2] ?? 1), week: 1 };
  }
  return { year: Number(data.period_key), month: 1, week: 1 };
}

function dateParts(value: string) {
  const date = parseDate(value);
  return { year: date.getUTCFullYear(), month: date.getUTCMonth() + 1 };
}

function WeekCalendar({
  data,
  latestWeek,
  pending,
  onSelect,
}: {
  data: PaperTrendResponse;
  latestWeek: PaperTrendResponse;
  pending: boolean;
  onSelect: (year: number, week: number) => void;
}) {
  const selected = periodParts(data);
  const selectedAnchor = addDays(isoWeekStart(selected.year, selected.week), 3);
  const latest = periodParts(latestWeek);
  const latestStart = isoWeekStart(latest.year, latest.week);
  const latestAnchor = addDays(latestStart, 3);
  const [visible, setVisible] = useState(() => ({
    year: selectedAnchor.getUTCFullYear(),
    month: selectedAnchor.getUTCMonth(),
  }));

  useEffect(() => {
    const anchor = addDays(isoWeekStart(selected.year, selected.week), 3);
    setVisible({ year: anchor.getUTCFullYear(), month: anchor.getUTCMonth() });
  }, [selected.week, selected.year]);

  const monthWeeks = useMemo(() => {
    const first = new Date(Date.UTC(visible.year, visible.month, 1));
    let cursor = startOfIsoWeek(first);
    if (addDays(cursor, 3).getUTCMonth() !== visible.month) {
      cursor = addDays(cursor, 7);
    }

    const result: { monday: Date; sunday: Date; year: number; week: number; ordinal: number }[] = [];
    while (
      addDays(cursor, 3).getUTCFullYear() === visible.year
      && addDays(cursor, 3).getUTCMonth() === visible.month
    ) {
      const iso = isoWeekParts(cursor);
      result.push({
        monday: cursor,
        sunday: addDays(cursor, 6),
        year: iso.year,
        week: iso.week,
        ordinal: result.length + 1,
      });
      cursor = addDays(cursor, 7);
    }
    return result;
  }, [visible.month, visible.year]);

  const minMonth = monthIndex(2026, 0);
  const maxMonth = monthIndex(latestAnchor.getUTCFullYear(), latestAnchor.getUTCMonth());
  const currentMonth = monthIndex(visible.year, visible.month);

  function moveMonth(offset: number) {
    const next = new Date(Date.UTC(visible.year, visible.month + offset, 1));
    setVisible({ year: next.getUTCFullYear(), month: next.getUTCMonth() });
  }

  return (
    <div className="mt-4 border border-hairline bg-canvas p-3 sm:p-4">
      <div className="flex items-center justify-between border-b border-hairline pb-3">
        <button
          type="button"
          aria-label="이전 달"
          onClick={() => moveMonth(-1)}
          disabled={pending || currentMonth <= minMonth}
          className="inline-flex h-11 w-11 items-center justify-center rounded-[3px] border border-border-input text-[18px] text-ink transition-colors hover:bg-surface-muted focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary disabled:cursor-not-allowed disabled:opacity-30"
        >
          ←
        </button>
        <div className="text-center">
          <div className="text-[16px] font-semibold text-ink">
            {visible.year}년 {visible.month + 1}월
          </div>
          <div className="mt-0.5 text-[12px] text-muted">주차를 선택하세요</div>
        </div>
        <button
          type="button"
          aria-label="다음 달"
          onClick={() => moveMonth(1)}
          disabled={pending || currentMonth >= maxMonth}
          className="inline-flex h-11 w-11 items-center justify-center rounded-[3px] border border-border-input text-[18px] text-ink transition-colors hover:bg-surface-muted focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary disabled:cursor-not-allowed disabled:opacity-30"
        >
          →
        </button>
      </div>

      <div
        className="mt-3 grid grid-cols-2 gap-2 sm:grid-cols-3 lg:grid-cols-5"
        aria-label={`${visible.year}년 ${visible.month + 1}월 주차 선택`}
      >
        {monthWeeks.map(({ monday, sunday, year, week, ordinal }) => {
          const available = monday >= isoWeekStart(2026, 1) && monday <= latestStart;
          const active = data.period === "week" && year === selected.year && week === selected.week;
          const label = `${visible.year}년 ${visible.month + 1}월 ${ordinal}주차, ${monday.getUTCMonth() + 1}월 ${monday.getUTCDate()}일부터 ${sunday.getUTCMonth() + 1}월 ${sunday.getUTCDate()}일까지`;
          return (
            <button
              key={`${year}-${week}`}
              type="button"
              aria-label={label}
              aria-current={active ? "date" : undefined}
              disabled={pending || !available}
              onClick={() => onSelect(year, week)}
              className={`flex min-h-[68px] w-full flex-col items-start justify-center rounded-[3px] border px-3 py-2 text-left transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 disabled:cursor-not-allowed ${
                active
                  ? "border-primary bg-accent-surface text-ink"
                  : "border-hairline bg-canvas text-secondary hover:border-border-input hover:bg-surface-muted disabled:border-hairline disabled:bg-surface-muted disabled:text-faint"
              }`}
            >
              <span className="text-[14px] font-semibold text-ink">
                {visible.month + 1}월 {ordinal}주차
              </span>
              <span className="mt-1 text-[12px] tabular-nums text-muted">
                {compactDateRange(monday, sunday)}
              </span>
            </button>
          );
        })}
      </div>
    </div>
  );
}

function PeriodArrowNavigator({
  title,
  description,
  previousLabel,
  nextLabel,
  previousDisabled,
  nextDisabled,
  pending,
  onPrevious,
  onNext,
}: {
  title: string;
  description: string;
  previousLabel: string;
  nextLabel: string;
  previousDisabled: boolean;
  nextDisabled: boolean;
  pending: boolean;
  onPrevious: () => void;
  onNext: () => void;
}) {
  return (
    <div className="mt-4 border border-hairline bg-canvas p-3 sm:p-4">
      <div className="flex items-center justify-between">
        <button
          type="button"
          aria-label={previousLabel}
          onClick={onPrevious}
          disabled={pending || previousDisabled}
          className="inline-flex h-11 w-11 shrink-0 items-center justify-center rounded-[3px] border border-border-input text-[18px] text-ink transition-colors hover:bg-surface-muted focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary disabled:cursor-not-allowed disabled:opacity-30"
        >
          ←
        </button>
        <div className="min-w-0 px-3 text-center" aria-live="polite">
          <div className="truncate text-[16px] font-semibold text-ink">{title}</div>
          <div className="mt-0.5 text-[12px] text-muted">{description}</div>
        </div>
        <button
          type="button"
          aria-label={nextLabel}
          onClick={onNext}
          disabled={pending || nextDisabled}
          className="inline-flex h-11 w-11 shrink-0 items-center justify-center rounded-[3px] border border-border-input text-[18px] text-ink transition-colors hover:bg-surface-muted focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary disabled:cursor-not-allowed disabled:opacity-30"
        >
          →
        </button>
      </div>
    </div>
  );
}

export function PaperPeriodControls({
  data,
  latestWeek,
}: {
  data: PaperTrendResponse;
  latestWeek: PaperTrendResponse;
}) {
  const router = useRouter();
  const [pending, startTransition] = useTransition();
  const current = periodParts(data);
  const latest = periodParts(latestWeek);
  const latestPaperDate = latestWeek.items.reduce(
    (latestDate, item) => item.paper_published_at > latestDate ? item.paper_published_at : latestDate,
    latestWeek.items[0]?.paper_published_at ?? latestWeek.range.start
  );
  const latestMonth = dateParts(latestPaperDate);
  const firstAvailableMonth = monthIndex(2026, 0);
  const latestAvailableMonth = monthIndex(latestMonth.year, latestMonth.month - 1);
  const currentMonthIndex = monthIndex(current.year, current.month - 1);

  function navigate(period: PaperPeriod, year: number, month = 1, week = 1) {
    const params = new URLSearchParams({ period, year: String(year), page: "1" });
    if (period === "week") params.set("week", String(week));
    if (period === "month") params.set("month", String(month));
    startTransition(() => router.push(`/papers?${params.toString()}`));
  }

  function selectPeriod(period: PaperPeriod) {
    if (period === "week") {
      navigate("week", latest.year, 1, latest.week);
    } else if (period === "month") {
      navigate(
        "month",
        data.period === "month" ? current.year : latestMonth.year,
        data.period === "month" ? current.month : latestMonth.month
      );
    } else {
      navigate("year", data.period === "year" ? current.year : latest.year);
    }
  }

  function moveMonth(offset: number) {
    const target = new Date(Date.UTC(current.year, current.month - 1 + offset, 1));
    navigate("month", target.getUTCFullYear(), target.getUTCMonth() + 1);
  }

  return (
    <section aria-label="논문 기간 선택" className="mt-6 border-b border-hairline pb-[18px]" aria-busy={pending}>
      <div className="inline-flex flex-wrap gap-[3px] rounded-[4px] border border-hairline bg-surface-muted p-[3px]" role="group" aria-label="집계 기간">
        {PERIODS.map((period) => {
          const active = data.period === period.id;
          return (
            <button
              key={period.id}
              type="button"
              aria-pressed={active}
              title={period.description}
              onClick={() => selectPeriod(period.id)}
              disabled={pending}
              className={`min-h-11 rounded-[3px] px-4 text-[14px] font-semibold transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 disabled:opacity-60 ${
                active ? "bg-canvas text-ink" : "bg-transparent text-secondary hover:bg-canvas hover:text-ink"
              }`}
            >
              {period.label}
            </button>
          );
        })}
      </div>

      {data.period === "week" ? (
        <WeekCalendar
          data={data}
          latestWeek={latestWeek}
          pending={pending}
          onSelect={(year, week) => navigate("week", year, 1, week)}
        />
      ) : data.period === "month" ? (
        <PeriodArrowNavigator
          title={`${current.year}년 ${current.month}월`}
          description="월간 선정 논문"
          previousLabel="이전 달"
          nextLabel="다음 달"
          previousDisabled={currentMonthIndex <= firstAvailableMonth}
          nextDisabled={currentMonthIndex >= latestAvailableMonth}
          pending={pending}
          onPrevious={() => moveMonth(-1)}
          onNext={() => moveMonth(1)}
        />
      ) : (
        <PeriodArrowNavigator
          title={`${current.year}년`}
          description="연간 선정 논문"
          previousLabel="이전 해"
          nextLabel="다음 해"
          previousDisabled={current.year <= 2026}
          nextDisabled={current.year >= latestMonth.year}
          pending={pending}
          onPrevious={() => navigate("year", current.year - 1)}
          onNext={() => navigate("year", current.year + 1)}
        />
      )}
    </section>
  );
}

"use client";

import { useState } from "react";
import type { NewsItemV2 } from "@/lib/types";

interface WeekGroup {
  weekStart: string;
  items: NewsItemV2[];
}

function groupByWeek(items: NewsItemV2[]): WeekGroup[] {
  const grouped = new Map<string, NewsItemV2[]>();
  for (const item of items) {
    const week = grouped.get(item.week_start) ?? [];
    week.push(item);
    grouped.set(item.week_start, week);
  }

  return Array.from(grouped, ([weekStart, weekItems]) => ({
    weekStart,
    items: [...weekItems].sort((a, b) => a.rank - b.rank),
  })).sort((a, b) => b.weekStart.localeCompare(a.weekStart));
}

function formatDate(value: string): string {
  return new Intl.DateTimeFormat("ko-KR", {
    year: "numeric",
    month: "long",
    day: "numeric",
    timeZone: "UTC",
  }).format(new Date(`${value}T00:00:00Z`));
}

function formatCompactDate(value: Date): string {
  return new Intl.DateTimeFormat("ko-KR", {
    month: "numeric",
    day: "numeric",
    timeZone: "UTC",
  }).format(value);
}

function weekEnd(weekStart: string): Date {
  const end = new Date(`${weekStart}T00:00:00Z`);
  end.setUTCDate(end.getUTCDate() + 6);
  return end;
}

function formatWeekRange(weekStart: string): string {
  return `${formatDate(weekStart)}부터 ${formatDate(weekEnd(weekStart).toISOString().slice(0, 10))}까지`;
}

function formatWeekLabel(weekStart: string): string {
  const anchor = new Date(`${weekStart}T00:00:00Z`);
  anchor.setUTCDate(anchor.getUTCDate() + 3);
  return `${anchor.getUTCMonth() + 1}월 ${Math.ceil(anchor.getUTCDate() / 7)}주`;
}

function NewsTags({ tags }: { tags: string[] }) {
  return (
    <span className="flex flex-wrap items-center gap-1.5" aria-label="뉴스 태그">
      {tags.map((tag) => (
        <span
          key={tag}
          className="rounded-[3px] bg-tag-gray-bg px-1.5 py-0.5 text-[12px] font-medium text-tag-gray-text"
        >
          {tag}
        </span>
      ))}
    </span>
  );
}

function WeekControls({
  groups,
  activeWeek,
  onSelect,
}: {
  groups: WeekGroup[];
  activeWeek: string;
  onSelect: (weekStart: string) => void;
}) {
  return (
    <nav aria-label="주차별 뉴스 선택" className="mt-6 border-b border-hairline pb-[18px]">
      <div className="flex gap-2 overflow-x-auto pb-1 [scrollbar-width:none] [&::-webkit-scrollbar]:hidden">
        {[...groups].reverse().map((group) => {
          const start = new Date(`${group.weekStart}T00:00:00Z`);
          const end = weekEnd(group.weekStart);
          const active = group.weekStart === activeWeek;

          return (
            <button
              key={group.weekStart}
              type="button"
              aria-pressed={active}
              onClick={() => onSelect(group.weekStart)}
              className={`flex min-h-[68px] min-w-[116px] shrink-0 flex-col items-start justify-center rounded-[3px] border px-3 py-2 text-left transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 ${
                active
                  ? "border-primary bg-accent-surface text-ink"
                  : "border-hairline bg-canvas text-secondary hover:border-border-input hover:bg-surface-muted"
              }`}
            >
              <span className="text-[14px] font-semibold text-ink">{formatWeekLabel(group.weekStart)}</span>
              <span className="mt-1 text-[12px] tabular-nums text-muted">
                {formatCompactDate(start)}–{formatCompactDate(end)}
              </span>
            </button>
          );
        })}
      </div>
    </nav>
  );
}

function NewsListRow({
  item,
  selected,
  isLast,
  onSelect,
}: {
  item: NewsItemV2;
  selected: boolean;
  isLast: boolean;
  onSelect: () => void;
}) {
  return (
    <button
      type="button"
      onClick={onSelect}
      aria-pressed={selected}
      className={`w-full cursor-pointer px-[18px] py-4 text-left transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-primary ${
        selected ? "bg-surface-muted" : "bg-canvas hover:bg-surface-muted"
      } ${isLast ? "" : "border-b border-hairline"}`}
    >
      <span className="flex min-w-0 gap-3">
        <span className="w-5 shrink-0 pt-0.5 text-[12px] font-semibold tabular-nums text-faint">
          {String(item.rank).padStart(2, "0")}
        </span>
        <span className="min-w-0 flex-1">
          <span className="block text-[15px] font-semibold leading-[1.4] tracking-[-0.1px] text-ink">
            {item.title}
          </span>
          <span className="mt-1 block text-[13.5px] leading-[1.55] text-secondary">
            {item.tldr[0]}
          </span>
          <span className="mt-2 flex flex-wrap items-center gap-x-2 gap-y-1.5">
            <NewsTags tags={item.tags} />
            <span className="text-[12px] text-muted">{item.source_name}</span>
          </span>
        </span>
      </span>
    </button>
  );
}

function NewsReadingPanel({ item }: { item: NewsItemV2 | null }) {
  if (!item) {
    return (
      <div className="rounded-[8px] border border-hairline bg-canvas px-7 py-[26px]">
        <p className="text-[14px] text-muted">읽을 뉴스를 선택해 주세요.</p>
      </div>
    );
  }

  return (
    <article className="rounded-[8px] border border-hairline bg-canvas px-6 py-6 sm:px-7 sm:py-[26px]">
      <NewsTags tags={item.tags} />

      <h2 className="mt-3 text-[22px] font-bold leading-[1.3] tracking-[-0.2px] text-ink">
        {item.title}
      </h2>
      <p className="mt-2 text-[13px] leading-[1.55] text-muted">
        {item.source_name} · {formatDate(item.source_published_at)}
      </p>

      <div className="mt-5 border-t border-hairline pt-5">
        <div className="flex items-center justify-between gap-3">
          <div className="text-[12px] font-semibold text-ink">TL;DR</div>
          <div className="text-[12px] text-muted">핵심 포인트 {item.tldr.length}개</div>
        </div>
        <div className="mt-3 space-y-4">
          {item.tldr.map((line, index) => (
            <section key={line} className="grid grid-cols-[24px_minmax(0,1fr)] gap-2.5">
              <span aria-hidden className="pt-0.5 text-[11px] font-semibold tabular-nums text-faint">
                {String(index + 1).padStart(2, "0")}
              </span>
              <p className="text-[14.5px] leading-[1.72] text-ink">{line}</p>
            </section>
          ))}
        </div>
      </div>

      <div className="mt-5 flex flex-wrap items-center justify-between gap-3 border-t border-hairline pt-4">
        <span className="text-[12px] text-muted">공식 원문 · 새 창에서 열림</span>
        <a
          href={item.original_url}
          target="_blank"
          rel="noopener noreferrer"
          className="inline-flex min-h-11 items-center justify-center rounded-[4px] bg-primary px-4 text-[14px] font-semibold text-on-dark transition-colors hover:bg-primary-active focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
        >
          원문 보기&nbsp;↗
        </a>
      </div>
    </article>
  );
}

function NewsRightsNotice() {
  return (
    <aside className="mt-12 rounded-[8px] border border-hairline bg-surface-muted px-5 py-5 sm:px-6 sm:py-6" aria-labelledby="news-rights-title">
      <div className="flex flex-wrap items-center gap-2.5">
        <span className="rounded-[3px] bg-tag-green-bg px-2 py-1 text-[12px] font-semibold text-tag-green-text">
          공식 원문 연결
        </span>
        <h2 id="news-rights-title" className="text-[17px] font-semibold text-ink">출처와 권리 안내</h2>
      </div>
      <p className="mt-2.5 max-w-[980px] text-[14px] leading-[1.7] text-secondary">
        기사 본문·사진·도표는 게시하지 않습니다. 제목과 TL;DR은 정보 제공을 위해 새로 작성했으며 저작권과 상표는 각 원출처 및 권리자에게 있습니다.
      </p>
      <p className="mt-3 border-t border-hairline pt-3 text-[13px] leading-[1.65] text-secondary">
        정정·권리 요청은 <a className="font-semibold text-app-accent" href="mailto:support@ssenbai.dev">support@ssenbai.dev</a>로 보내 주세요. 확인 중인 항목은 즉시 비노출할 수 있습니다.
      </p>
    </aside>
  );
}

export function NewsTrends({ items }: { items: NewsItemV2[] }) {
  const groups = groupByWeek(items);
  const [activeWeek, setActiveWeek] = useState(groups[0]?.weekStart ?? "");
  const [selectedId, setSelectedId] = useState<string | null>(groups[0]?.items[0]?.id ?? null);
  const activeGroup = groups.find((group) => group.weekStart === activeWeek) ?? groups[0] ?? null;
  const selected = activeGroup?.items.find((item) => item.id === selectedId) ?? activeGroup?.items[0] ?? null;

  function selectWeek(weekStart: string) {
    const group = groups.find((candidate) => candidate.weekStart === weekStart);
    setActiveWeek(weekStart);
    setSelectedId(group?.items[0]?.id ?? null);
  }

  return (
    <div className="min-h-screen bg-canvas">
      <header className="mx-auto max-w-[1200px] px-5 pt-12 sm:px-6">
        <h1 className="m-0 text-[40px] font-bold leading-[1.08] tracking-[-0.8px] text-ink sm:text-[44px] sm:tracking-[-0.875px]">
          AI 관련 TECH 뉴스
        </h1>
        <p className="mt-3 max-w-[720px] text-[16px] leading-[1.55] text-secondary">
          주요 AI 기술·사회·GitHub 소식을 매주 10건 골라 3~5개의 핵심 포인트로 정리하고 공식 원문을 연결합니다.
        </p>
        {groups.length > 0 && (
          <WeekControls groups={groups} activeWeek={activeGroup?.weekStart ?? ""} onSelect={selectWeek} />
        )}
      </header>

      <main className="mx-auto max-w-[1200px] px-5 pb-24 pt-7 sm:px-6">
        {!activeGroup ? (
          <div className="rounded-[8px] border border-hairline bg-surface-muted px-6 py-12 text-center">
            <h2 className="text-[20px] font-semibold text-ink">아직 발행된 뉴스가 없습니다</h2>
            <p className="mt-2 text-[14px] text-secondary">첫 주간 AI 뉴스를 준비하고 있습니다.</p>
          </div>
        ) : (
          <>
            <div className="mb-4 flex flex-wrap items-end justify-between gap-3 border-b border-hairline pb-4">
              <div>
                <h2 className="text-[24px] font-bold leading-[1.25] tracking-[-0.2px] text-ink">
                  {formatWeekLabel(activeGroup.weekStart)} 주요 뉴스
                </h2>
                <p className="mt-1.5 max-w-[760px] text-[14px] leading-[1.6] text-secondary">
                  {formatWeekRange(activeGroup.weekStart)} 발행된 공식 소식 중 중요한 열 건을 골랐습니다.
                </p>
              </div>
              <div className="text-[12px] text-muted">10건 · 중요도 순</div>
            </div>

            <div className="grid grid-cols-1 items-start gap-8 lg:grid-cols-[4.5fr_5.5fr]">
              <div
                role="region"
                aria-label={`${formatWeekLabel(activeGroup.weekStart)} 뉴스 목록, 내부 스크롤`}
                tabIndex={0}
                className="min-w-0 overflow-hidden rounded-[8px] border border-hairline bg-canvas focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-primary lg:max-h-[calc(100dvh-128px)] lg:overflow-x-hidden lg:overflow-y-auto lg:overscroll-contain lg:[scrollbar-gutter:stable]"
              >
                <div className="sticky top-0 z-10 hidden items-center justify-between border-b border-hairline bg-canvas/95 px-[18px] py-2.5 text-[12px] text-muted backdrop-blur-sm lg:flex">
                  <span>뉴스 {activeGroup.items.length}건</span>
                  <span>목록 안에서 스크롤</span>
                </div>
                {activeGroup.items.map((item, index) => (
                  <NewsListRow
                    key={item.id}
                    item={item}
                    selected={item.id === selected?.id}
                    isLast={index === activeGroup.items.length - 1}
                    onSelect={() => setSelectedId(item.id)}
                  />
                ))}
              </div>
              <div className="min-w-0 lg:sticky lg:top-[81px]">
                <NewsReadingPanel item={selected} />
              </div>
            </div>
          </>
        )}

        <NewsRightsNotice />
      </main>
    </div>
  );
}

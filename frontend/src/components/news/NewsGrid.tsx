import type { NewsItemV2 } from "@/lib/types";
import { WeekNavigator } from "@/components/news/WeekNavigator";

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

function formatDate(isoDate: string): string {
  return new Intl.DateTimeFormat("ko-KR", {
    year: "numeric",
    month: "long",
    day: "numeric",
    timeZone: "UTC",
  }).format(new Date(`${isoDate}T00:00:00Z`));
}

function formatWeekRange(weekStart: string): string {
  const start = new Date(`${weekStart}T00:00:00Z`);
  const end = new Date(start);
  end.setUTCDate(end.getUTCDate() + 6);

  const startLabel = new Intl.DateTimeFormat("ko-KR", {
    year: "numeric",
    month: "long",
    day: "numeric",
    timeZone: "UTC",
  }).format(start);
  const endLabel = new Intl.DateTimeFormat("ko-KR", {
    month: "long",
    day: "numeric",
    timeZone: "UTC",
  }).format(end);

  return `${startLabel} – ${endLabel}`;
}

function formatWeekLabel(weekStart: string): string {
  const anchor = new Date(`${weekStart}T00:00:00Z`);
  anchor.setUTCDate(anchor.getUTCDate() + 3);
  const month = anchor.getUTCMonth() + 1;
  const week = Math.ceil(anchor.getUTCDate() / 7);

  return `${month}월 ${week}주`;
}

export function NewsGrid({ items }: { items: NewsItemV2[] }) {
  if (items.length === 0) {
    return (
      <div className="rounded-lg border border-hairline bg-canvas px-6 py-16 text-center">
        <p className="m-0 text-[12px] font-semibold tracking-[1px] text-primary">NEWS DESK</p>
        <p className="mt-3 text-[20px] font-semibold text-ink">아직 발행된 뉴스가 없습니다.</p>
        <p className="mx-auto mt-2 max-w-[520px] text-[15px] leading-[1.6] text-muted">
          첫 주간 AI 뉴스를 준비하고 있습니다. 발행되면 이곳에서 바로 보여드립니다.
        </p>
      </div>
    );
  }

  const groups = groupByWeek(items);
  const weeks = [...groups].reverse().map((group) => ({
    weekStart: group.weekStart,
    label: formatWeekLabel(group.weekStart),
  }));

  return (
    <div>
      <WeekNavigator weeks={weeks} latestWeekStart={groups[0]?.weekStart ?? ""} />

      <div className="mt-14 space-y-20 sm:mt-16 sm:space-y-28">
        {groups.map((group, groupIndex) => {
          const isLatest = groupIndex === 0;

          return (
          <section
            id={`week-${group.weekStart}`}
            key={group.weekStart}
            aria-labelledby={`week-title-${group.weekStart}`}
            className="scroll-mt-32"
          >
            <header className="flex flex-col gap-3 border-t border-hairline pt-5 sm:flex-row sm:items-end sm:justify-between">
              <div>
                <p className="m-0 text-[13px] font-semibold text-primary">
                  {isLatest ? "이번 주 주요 뉴스" : `${formatWeekLabel(group.weekStart)} 주요 뉴스`}
                </p>
                <h2 id={`week-title-${group.weekStart}`} className="mt-2 text-[25px] font-bold leading-[1.25] tracking-[-0.25px] text-ink sm:text-[30px] sm:tracking-[-0.4px]">
                  {formatWeekRange(group.weekStart)}
                </h2>
              </div>
              <p className="m-0 text-[13px] text-muted">핵심 소식 {group.items.length}건</p>
            </header>

            <div className="mt-7 grid gap-4 lg:grid-cols-2">
              {group.items.map((item) => (
                <NewsCard key={item.id} item={item} />
              ))}
            </div>
          </section>
          );
        })}
      </div>
    </div>
  );
}

function NewsCard({ item }: { item: NewsItemV2 }) {
  return (
    <article className="flex min-w-0 flex-col rounded-lg border border-hairline bg-canvas p-5 sm:p-6">
      <div className="flex flex-wrap gap-1.5" aria-label="뉴스 태그">
        {item.tags.map((tag) => (
          <span key={tag} className="rounded-slot bg-tag-gray-bg px-2 py-1 text-[12px] font-medium leading-none text-tag-gray-text">
            {tag}
          </span>
        ))}
      </div>

      <h3 className="mt-4 text-[20px] font-semibold leading-[1.4] tracking-[-0.1px] text-ink">{item.title}</h3>

      <ol className="mt-5 flex-1 space-y-3.5 text-[16px] leading-[1.62] text-secondary">
        {item.tldr.map((line, index) => (
          <li key={line} className="grid grid-cols-[24px_minmax(0,1fr)] gap-2.5">
            <span aria-hidden="true" className="pt-[2px] text-[11px] font-semibold tabular-nums text-faint">0{index + 1}</span>
            <span>{line}</span>
          </li>
        ))}
      </ol>

      <footer className="mt-6 flex flex-col gap-2 border-t border-divider pt-4 sm:flex-row sm:items-center sm:justify-between sm:gap-4">
        <p className="m-0 text-[13px] leading-[1.5] text-muted">
          <span className="font-semibold text-secondary">{item.source_name}</span>
          <span aria-hidden="true"> · </span>{formatDate(item.source_published_at)}
        </p>
        <a
          href={item.original_url}
          target="_blank"
          rel="noopener noreferrer"
          className="inline-flex min-h-11 items-center self-start text-[14px] font-semibold text-primary transition-transform active:scale-[0.97] sm:min-h-0 sm:self-auto"
        >
          원문 읽기 <span aria-hidden="true" className="ml-1">↗</span>
        </a>
      </footer>
    </article>
  );
}

/** 커리큘럼 로딩 스켈레톤 — 클릭 즉시 페이지 골격을 보여 전환 끊김을 없앤다. */
export default function CurriculumLoading() {
  return (
    <div className="mx-auto max-w-[1200px] px-6 pb-24 pt-8">
      <div className="flex flex-col lg:flex-row lg:items-start">
        {/* 교과목 카드 스켈레톤 */}
        <div className="flex w-full gap-3.5 overflow-hidden pb-3 lg:w-auto lg:flex-[0_0_340px] lg:flex-col lg:pb-0 lg:pr-6">
          {Array.from({ length: 4 }).map((_, i) => (
            <div
              key={i}
              className="h-[86px] w-[208px] shrink-0 animate-pulse rounded-card border border-hairline bg-surface-muted lg:w-full"
            />
          ))}
        </div>
        {/* 챕터 목록 스켈레톤 */}
        <div className="w-full min-w-0 border-hairline pt-6 lg:flex-[1_1_520px] lg:border-l lg:pl-10 lg:pr-2 lg:pt-0">
          <div className="h-7 w-32 animate-pulse rounded-sm bg-surface-muted" />
          <div className="mt-2 h-4 w-44 animate-pulse rounded-sm bg-surface-muted" />
          <div className="mt-6 flex flex-col gap-3">
            {Array.from({ length: 9 }).map((_, i) => (
              <div key={i} className="border-b border-border-soft pb-3">
                <div className="h-5 w-2/5 animate-pulse rounded-sm bg-surface-muted" />
                <div className="mt-2 h-3.5 w-3/5 animate-pulse rounded-sm bg-surface-muted" />
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

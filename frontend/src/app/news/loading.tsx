/** 뉴스 로딩 스켈레톤. */
export default function NewsLoading() {
  return (
    <div className="mx-auto max-w-[1200px] px-5 pb-24 pt-12 sm:px-6" aria-busy="true" aria-label="AI 뉴스를 불러오는 중">
      <div className="h-12 w-80 max-w-full animate-pulse rounded-[6px] bg-surface-muted" />
      <div className="mt-3 h-6 w-[680px] max-w-full animate-pulse rounded-[4px] bg-surface-muted" />
      <div className="mt-6 flex gap-2 overflow-hidden border-b border-hairline pb-[18px]">
        {Array.from({ length: 5 }).map((_, i) => (
          <div key={i} className="h-[68px] w-[116px] shrink-0 animate-pulse rounded-[3px] bg-surface-muted" />
        ))}
      </div>
      <div className="mt-7 h-16 animate-pulse border-b border-hairline bg-surface-muted" />
      <div className="mt-4 grid grid-cols-1 gap-8 lg:grid-cols-[4.5fr_5.5fr]">
        <div className="h-[720px] animate-pulse rounded-[8px] border border-hairline bg-surface-muted" />
        <div className="h-[560px] animate-pulse rounded-[8px] border border-hairline bg-surface-muted" />
      </div>
    </div>
  );
}

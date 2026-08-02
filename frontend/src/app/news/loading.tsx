/** 뉴스 로딩 스켈레톤. */
export default function NewsLoading() {
  return (
    <main aria-busy="true" aria-label="AI 뉴스를 불러오는 중">
      <div className="px-5 pb-10 pt-12 sm:px-6 sm:pb-12 sm:pt-16">
        <div className="mx-auto max-w-[1120px]">
          <div className="h-12 w-80 max-w-full animate-pulse rounded-md bg-surface-muted sm:h-14" />
          <div className="mt-4 h-5 w-[520px] max-w-full animate-pulse rounded-sm bg-surface-muted" />
        </div>
      </div>
      <div className="mx-auto max-w-[1120px] px-5 pb-24 sm:px-6">
        <div className="flex gap-2 overflow-hidden border-y border-hairline py-4">
          {Array.from({ length: 5 }).map((_, i) => (
            <div key={i} className="h-10 w-24 shrink-0 animate-pulse rounded-sm bg-surface-muted" />
          ))}
        </div>
        <div className="mt-14 border-t border-hairline pt-5 sm:mt-16">
          <div className="h-4 w-24 animate-pulse rounded-sm bg-accent-surface" />
          <div className="mt-3 h-8 w-72 max-w-full animate-pulse rounded-md bg-surface-muted" />
        </div>
        <div className="mt-7 grid gap-4 lg:grid-cols-2">
          {Array.from({ length: 10 }).map((_, i) => (
            <div key={i} className="h-[360px] animate-pulse rounded-lg border border-hairline bg-surface-muted" />
          ))}
        </div>
      </div>
    </main>
  );
}

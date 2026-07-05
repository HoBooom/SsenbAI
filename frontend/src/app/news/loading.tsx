/** 뉴스 로딩 스켈레톤. */
export default function NewsLoading() {
  return (
    <div className="mx-auto max-w-[1200px] px-6 pb-24 pt-10">
      <div className="flex flex-wrap gap-2.5">
        {Array.from({ length: 5 }).map((_, i) => (
          <div key={i} className="h-8 w-20 animate-pulse rounded-pill bg-surface-muted" />
        ))}
      </div>
      <div className="mt-8 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
        {Array.from({ length: 6 }).map((_, i) => (
          <div
            key={i}
            className="h-56 animate-pulse rounded-card border border-hairline bg-surface-muted"
          />
        ))}
      </div>
    </div>
  );
}

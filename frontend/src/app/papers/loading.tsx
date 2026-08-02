export default function PapersLoading() {
  return (
    <div className="mx-auto max-w-[1200px] px-6 pb-24 pt-14" aria-label="Paper 경향 불러오는 중">
      <div className="h-3 w-28 animate-pulse rounded-[2px] bg-surface-muted" />
      <div className="mt-4 h-11 w-52 animate-pulse rounded-[3px] bg-surface-muted" />
      <div className="mt-4 h-5 w-full max-w-[680px] animate-pulse rounded-sm bg-surface-muted" />
      <div className="mt-6 inline-flex gap-[3px] rounded-[4px] border border-hairline bg-surface-muted p-[3px]">
        {Array.from({ length: 3 }).map((_, index) => (
          <div key={index} className="h-11 w-28 animate-pulse rounded-[3px] bg-canvas" />
        ))}
      </div>
      <div className="mt-4 h-20 animate-pulse rounded-[4px] border border-hairline bg-surface-muted" />
      <div className="mt-[18px] border-b border-hairline" />

      <div className="mt-10 grid grid-cols-1 gap-10 lg:grid-cols-[minmax(0,4.5fr)_minmax(0,5.5fr)]">
        <div className="divide-y divide-hairline border-y border-hairline">
          {Array.from({ length: 5 }).map((_, index) => (
            <div key={index} className="space-y-3 py-6">
              <div className="h-3 w-20 animate-pulse rounded-[2px] bg-surface-muted" />
              <div className="h-7 w-11/12 animate-pulse rounded-[3px] bg-surface-muted" />
              <div className="h-4 w-3/4 animate-pulse rounded-[2px] bg-surface-muted" />
            </div>
          ))}
        </div>
        <div className="h-[620px] animate-pulse rounded-[8px] border border-hairline bg-surface-muted lg:sticky lg:top-24" />
      </div>
    </div>
  );
}

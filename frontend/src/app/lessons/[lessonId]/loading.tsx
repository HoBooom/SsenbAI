/** 레슨(개념+노트북 2단) 로딩 스켈레톤 — 콘텐츠 4종 API 응답 동안 골격 표시. */
export default function LessonLoading() {
  return (
    <div className="mx-auto max-w-[1400px] px-6 pb-24 pt-8">
      {/* 브레드크럼 + 제목 */}
      <div className="h-4 w-64 animate-pulse rounded-sm bg-surface-muted" />
      <div className="mt-4 h-9 w-96 animate-pulse rounded-sm bg-surface-muted" />
      <div className="mt-3 h-4 w-[520px] max-w-full animate-pulse rounded-sm bg-surface-muted" />

      {/* 좌 개념 / 우 노트북 */}
      <div className="mt-8 flex flex-col gap-8 lg:flex-row">
        <div className="min-w-0 flex-1">
          <div className="h-6 w-24 animate-pulse rounded-sm bg-surface-muted" />
          {Array.from({ length: 3 }).map((_, i) => (
            <div key={i} className="mt-6">
              <div className="h-5 w-52 animate-pulse rounded-sm bg-surface-muted" />
              <div className="mt-3 h-3.5 w-full animate-pulse rounded-sm bg-surface-muted" />
              <div className="mt-2 h-3.5 w-11/12 animate-pulse rounded-sm bg-surface-muted" />
              <div className="mt-2 h-3.5 w-4/5 animate-pulse rounded-sm bg-surface-muted" />
            </div>
          ))}
        </div>
        <div className="min-w-0 flex-1 lg:border-l lg:border-hairline lg:pl-9">
          <div className="h-6 w-36 animate-pulse rounded-sm bg-surface-muted" />
          {Array.from({ length: 2 }).map((_, i) => (
            <div
              key={i}
              className="mt-6 h-48 animate-pulse rounded-lg border border-hairline bg-surface-muted"
            />
          ))}
        </div>
      </div>
    </div>
  );
}

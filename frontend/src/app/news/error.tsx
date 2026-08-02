"use client";

export default function NewsError({ reset }: { error: Error & { digest?: string }; reset: () => void }) {
  return (
    <main className="mx-auto max-w-[760px] px-5 py-24 text-center sm:px-6">
      <p className="text-[12px] font-semibold tracking-[1px] text-primary">AI 관련 TECH 뉴스</p>
      <h1 className="mt-3 text-[32px] font-bold leading-tight text-ink">뉴스를 불러오지 못했습니다</h1>
      <p className="mx-auto mt-3 max-w-[520px] text-[15px] leading-[1.65] text-secondary">
        잠시 후 다시 시도해 주세요. 문제가 계속되면 support@ssenbai.dev로 알려 주세요.
      </p>
      <button
        type="button"
        onClick={reset}
        className="mt-6 min-h-11 rounded-[4px] bg-primary px-5 text-[14px] font-semibold text-on-dark focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
      >
        다시 시도
      </button>
    </main>
  );
}

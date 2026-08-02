"use client";

export default function NewsError({ reset }: { error: Error & { digest?: string }; reset: () => void }) {
  return (
    <main className="mx-auto max-w-[720px] px-5 py-24 text-center sm:px-6 sm:py-32">
      <p className="text-[12px] font-semibold tracking-[1px] text-primary">NEWS DESK</p>
      <h1 className="mt-4 text-[34px] font-bold leading-[1.15] tracking-[-0.5px] text-ink sm:text-[40px]">뉴스를 불러오지 못했습니다.</h1>
      <p className="mx-auto mt-4 max-w-[540px] text-[16px] leading-[1.65] text-muted">
        잠시 후 다시 시도해 주세요. 문제가 계속되면 support@ssenbai.dev로 알려주세요.
      </p>
      <button
        type="button"
        onClick={reset}
        className="mt-7 min-h-11 rounded-sm bg-primary px-5 text-[14px] font-medium text-on-dark transition-transform active:scale-95"
      >
        다시 시도
      </button>
    </main>
  );
}

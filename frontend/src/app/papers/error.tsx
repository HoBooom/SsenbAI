"use client";

import Link from "next/link";
import { useEffect } from "react";

export default function PapersError({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  useEffect(() => {
    console.error(error);
  }, [error]);

  return (
    <div className="mx-auto flex min-h-[520px] max-w-[720px] items-center px-6 py-20">
      <section className="w-full rounded-[8px] border border-err-border bg-err-surface p-7 text-center sm:p-10">
        <div className="text-[12px] font-semibold tracking-[1.5px] text-muted">PAPER TRENDS</div>
        <h1 className="mt-3 text-[32px] leading-tight text-ink">논문 목록을 불러오지 못했습니다</h1>
        <p className="mx-auto mt-4 max-w-[520px] text-[15px] leading-relaxed text-secondary">
          잠시 후 다시 시도해 주세요. 선택한 기간에 아직 발행된 목록이 없다면 최신 주간 목록으로 이동할 수
          있습니다.
        </p>
        <div className="mt-7 flex flex-wrap justify-center gap-3">
          <button
            type="button"
            onClick={reset}
            className="inline-flex min-h-11 items-center justify-center rounded-[4px] bg-primary px-5 text-[15px] font-semibold text-on-dark transition-transform duration-100 active:scale-95 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
          >
            다시 시도
          </button>
          <Link
            href="/papers"
            className="inline-flex min-h-11 items-center justify-center rounded-[4px] border border-border-input bg-canvas px-5 text-[15px] font-semibold text-strong transition-transform duration-100 active:scale-95 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
          >
            최신 주간 보기
          </Link>
        </div>
      </section>
    </div>
  );
}

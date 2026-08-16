import Image from "next/image";
import { MASCOT } from "@/lib/assets";

/**
 * MVP 운영 종료 안내 — 종료 모드에서 모든 경로가 여기로 rewrite된다(middleware.ts).
 *
 * 백엔드·DB를 내린 상태에서도 떠야 하므로 데이터 페치·클라이언트 상태가 전혀 없는
 * 정적 화면이다. 전역 내비/푸터도 붙이지 않는다(layout.tsx에서 Chrome 제외) — 로그인·
 * 커리큘럼 같은 죽은 링크를 남기지 않기 위해서다.
 */
export default function ClosedPage() {
  return (
    <main className="flex min-h-screen items-center justify-center bg-canvas-soft px-6 py-16">
      <div className="w-full max-w-[560px] text-center">
        <Image
          src={MASCOT.men}
          alt=""
          width={620}
          height={506}
          priority
          className="mx-auto mb-8 h-auto w-[220px] object-contain"
        />

        <p className="m-0 text-[13px] font-semibold uppercase tracking-[1.2px] text-muted">
          SsenbAI
        </p>

        <h1 className="mt-3 text-[clamp(26px,6vw,38px)] font-bold leading-[1.25] tracking-[-0.4px] text-ink">
          MVP 운영을 마쳤습니다
        </h1>

        <p className="mx-auto mt-6 max-w-[420px] text-[16px] leading-[1.75] text-secondary">
          부족한 부분들을 더 개선해서 더 나은 학습 경험을 만들어나가겠습니다.
          <br />
          감사합니다.
        </p>
      </div>
    </main>
  );
}

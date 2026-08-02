import { getNews } from "@/lib/api";
import { NewsGrid } from "@/components/news/NewsGrid";
import type { Metadata } from "next";

/* api 모드: 요청 시 렌더(빌드 시 백엔드 불요). 콘텐츠 fetch는 60s 데이터 캐시(lib/api.ts). */
export const dynamic = "force-dynamic";

export const metadata: Metadata = {
  title: "AI 뉴스 | SsenbAI",
  description: "매주 가장 중요한 AI 기술·산업 소식 10개를 세 줄로 정리해 소개합니다.",
};

export default async function NewsPage() {
  const news = await getNews();

  return (
    <main>
      <header className="px-5 pb-10 pt-12 sm:px-6 sm:pb-12 sm:pt-16">
        <div className="mx-auto max-w-[1120px]">
          <h1 className="text-[38px] font-bold leading-[1.12] tracking-[-0.8px] text-ink sm:text-[48px] sm:tracking-[-1px]">
            AI 관련 TECH 뉴스
          </h1>
          <p className="mt-4 text-[15px] leading-[1.65] text-secondary sm:text-[16px]">
            매주 중요한 AI 소식 10건을 공식 원문과 함께 세 줄로 정리합니다.
          </p>
        </div>
      </header>

      <div className="mx-auto max-w-[1120px] px-5 pb-24 sm:px-6">
        <NewsGrid items={news.items} />

        <aside className="mt-24 border-t border-hairline py-8 text-[13px] leading-[1.65] text-muted sm:flex sm:items-start sm:justify-between sm:gap-12" aria-label="출처 및 권리 안내">
          <div className="max-w-[720px]">
            <p className="m-0 font-semibold text-ink">출처·권리 안내</p>
            <p className="mt-2">
              뉴스 제목과 TL;DR은 정보 제공을 위해 SsenbAI가 독립적으로 작성한 요약입니다.
              저작권과 상표는 각 원출처 및 권리자에게 있으며, 자세한 내용은 연결된 공식 원문에서 확인해 주세요.
            </p>
          </div>
          <p className="mt-4 shrink-0 sm:mt-0 sm:text-right">
            정정·권리 요청<br />
            <a className="font-semibold text-primary" href="mailto:support@ssenbai.dev">support@ssenbai.dev</a>
          </p>
        </aside>
      </div>
    </main>
  );
}

import { getNews } from "@/lib/api";
import { NewsGrid } from "@/components/news/NewsGrid";

export default async function NewsPage() {
  const news = await getNews();

  return (
    <div className="mx-auto max-w-[1100px] px-[22px] pb-24 pt-14">
      <h1 className="m-0 text-[34px] font-semibold tracking-[-0.6px] text-ink">
        AI 뉴스
      </h1>
      <p className="mt-3 max-w-[680px] text-[17px] text-secondary">
        인공지능 관련 주요 뉴스, 이슈를 확인하세요
      </p>
      <NewsGrid items={news.items} />
    </div>
  );
}

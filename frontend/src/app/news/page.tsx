import { getNews } from "@/lib/api";
import { NewsV2 } from "@/components/news/NewsV2";

/* api 모드: 요청 시 렌더(빌드 시 백엔드 불요). 콘텐츠 fetch는 60s 데이터 캐시(lib/api.ts). */
export const dynamic = "force-dynamic";

export default async function NewsPage() {
  const news = await getNews();
  return <NewsV2 items={news.items} />;
}

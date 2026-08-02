import { getNews } from "@/lib/api";
import { NewsTrends } from "@/components/news/NewsTrends";
import type { Metadata } from "next";

/* api 모드: 요청 시 렌더(빌드 시 백엔드 불요). 콘텐츠 fetch는 60s 데이터 캐시(lib/api.ts). */
export const dynamic = "force-dynamic";

export const metadata: Metadata = {
  title: "AI 관련 TECH 뉴스 — SsenbAI",
  description: "매주 중요한 AI 기술·사회·GitHub 소식 10건을 3~5개의 핵심 포인트로 정리합니다.",
};

export default async function NewsPage() {
  const news = await getNews();
  return <NewsTrends items={news.items} />;
}

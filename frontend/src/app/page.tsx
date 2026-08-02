import { HomeV2 } from "@/components/home/HomeV2";
import { getNews } from "@/lib/api";
import type { NewsItemV2 } from "@/lib/types";

/* api 모드: 요청 시 렌더(빌드 시 백엔드 불요) — /news 페이지와 동일 패턴. */
export const dynamic = "force-dynamic";

/**
 * 홈 — Paper & Ink v3(Home.dc.html 전면 갱신본). 진단 중심 정적 마케팅 페이지 +
 * 뉴스 섹션만 실데이터(getNews 상위 3건). 실패/빈 배열 시 뉴스 섹션 비노출.
 */
export default async function HomePage() {
  let news: NewsItemV2[] = [];
  try {
    const doc = await getNews();
    news = (doc.items ?? []).slice(0, 3);
  } catch {
    news = [];
  }
  return <HomeV2 news={news} />;
}

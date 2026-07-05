import { getCurriculum } from "@/lib/api";
import { Hero } from "@/components/home/Hero";
import { Reveal } from "@/components/site/Reveal";
import { PopularLessons } from "@/components/home/PopularLessons";
import { WhyCards } from "@/components/home/WhyCards";
import { Testimonials } from "@/components/home/Testimonials";
import { CtaBanner } from "@/components/home/CtaBanner";

/* api 모드: 요청 시 렌더(빌드 시 백엔드 불요). 콘텐츠 fetch는 60s 데이터 캐시(lib/api.ts). */
export const dynamic = "force-dynamic";

export default async function HomePage() {
  const curriculum = await getCurriculum();

  return (
    <div className="overflow-x-hidden">
      {/* 히어로는 자체 스태거(rise), 아래 섹션들은 뷰포트 진입 시 순차 등장(Reveal) */}
      <Hero />
      <Reveal>
        <PopularLessons curriculum={curriculum} />
      </Reveal>
      <Reveal delay={80}>
        <WhyCards />
      </Reveal>
      <Reveal>
        <Testimonials />
      </Reveal>
      <Reveal>
        <CtaBanner />
      </Reveal>
    </div>
  );
}

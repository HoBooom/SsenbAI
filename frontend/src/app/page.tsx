import { getCurriculum } from "@/lib/api";
import { Hero } from "@/components/home/Hero";
import { PopularLessons } from "@/components/home/PopularLessons";
import { WhyCards } from "@/components/home/WhyCards";
import { Testimonials } from "@/components/home/Testimonials";
import { CtaBanner } from "@/components/home/CtaBanner";

export default async function HomePage() {
  const curriculum = await getCurriculum();

  return (
    <div className="overflow-x-hidden">
      <Hero />
      <PopularLessons curriculum={curriculum} />
      <WhyCards />
      <Testimonials />
      <CtaBanner />
    </div>
  );
}

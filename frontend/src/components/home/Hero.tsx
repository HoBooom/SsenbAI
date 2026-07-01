import Image from "next/image";
import { MASCOT } from "@/lib/assets";
import { ButtonLink } from "@/components/ui/Button";
import { FloatingCodeCard } from "./primitives";

const MODEL_LESSON = "/lessons/cv.image-classifier-cnn";

export function Hero() {
  return (
    <section className="bg-hero relative overflow-hidden">
      <div className="mx-auto flex max-w-[1200px] flex-wrap items-center gap-8  py-1 lg:py-1">
        {/* Left: copy (matches comp — no bullet list). nowrap keeps each
            headline line intact (breaks only at <br/>). */}
        <div className="relative min-w-0 flex-[1_1_540px]">
          <h1 className="m-0 whitespace-nowrap text-[40px] leading-[1.08] tracking-[-0.5px] text-ink sm:text-[60px]">
            SsenbAI가 알려주는
            <br />
            가장 효율적인 AI공부
          </h1>
          <p className="mt-5 max-w-[470px] text-[17px] leading-[1.6] text-muted">
            LLM? 컴퓨터 비전?
            <br />
            따라가기만 하면 성장하는 체계적인 커리큘럼
          </p>
          <p className="mb-4 mt-8 text-[16px] font-medium text-ink">
            지금 <span className="font-bold text-primary">첫 걸음</span>을 시작하세요
          </p>
          <div className="flex flex-wrap gap-3">
            <ButtonLink href={MODEL_LESSON} variant="primary">
              학습하기
            </ButtonLink>
            <ButtonLink href="/curriculum" variant="secondary">
              커리큘럼 보기
            </ButtonLink>
          </div>
        </div>

        {/* Right: mascot stage + 4 floating cards + arrow. Man + alphabet are
            large; the 3-card cluster hugs the far-right edge, 1 card at left. */}
        <div className="relative min-w-0 flex-[1_1_520px]">
          <div className="relative mx-auto h-[560px] w-full max-w-[740px] sm:h-[620px]">
            {/* man mascot (large) */}
            <Image
              src={MASCOT.men}
              alt=""
              width={620}
              height={506}
              priority
              className="absolute left-[4%] top-[7%] h-auto w-[86%] object-contain"
            />
            {/* Ssenbai alphabet characters — centered under the man, in front */}
            <Image
              src={MASCOT.alphabet}
              alt=""
              width={560}
              height={191}
              className="absolute bottom-[10%] left-[8%] z-10 h-auto w-[80%] object-contain"
            />

            {/* hand-drawn accent arrow — points toward the mascot */}
            <svg
              className="absolute left-[2%] top-[20%] h-[82px] w-[120px]"
              width="120"
              height="82"
              viewBox="0 0 120 82"
              fill="none"
              aria-hidden
            >
              <path
                d="M6 18C46 8 92 22 104 64"
                stroke="var(--color-primary)"
                strokeWidth="3"
                strokeLinecap="round"
              />
              <path
                d="M90 58L106 67L98 49"
                stroke="var(--color-primary)"
                strokeWidth="3"
                strokeLinecap="round"
                strokeLinejoin="round"
              />
            </svg>

            {/* Left of the person: 1 card */}
            <FloatingCodeCard
              title="All about AI study"
              className="animate-float absolute left-[2%] top-[44%] z-20 w-[172px]"
            />
            {/* Right of the person: 3 cards clustered at the far-right edge.
                Machine Learning in front (z-30); Computer Vision peeks out
                from behind-left (z-10); Large Language Model below. */}
            <FloatingCodeCard
              title="Computer Vision"
              className="animate-float absolute right-[14%] top-[38%] z-10 w-[164px]"
              style={{ animationDelay: "0.8s" }}
            />
            <FloatingCodeCard
              title="Machine Learning"
              className="animate-float absolute right-0 top-[29%] z-30 w-[182px]"
              style={{ animationDelay: "1.4s" }}
            />
            <FloatingCodeCard
              title="Large Language Model"
              className="animate-float absolute right-0 top-[48%] z-20 w-[200px]"
              style={{ animationDelay: "2.1s" }}
            />
          </div>
        </div>
      </div>
    </section>
  );
}

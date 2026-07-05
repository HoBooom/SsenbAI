import Image from "next/image";
import { MASCOT } from "@/lib/assets";
import { ButtonLink } from "@/components/ui/Button";
import { FloatingCodeCard } from "./primitives";

const MODEL_LESSON = "/lessons/cv.image-classifier-cnn";

/* Two-column hero only above 1200px — below that the copy and stage stack
   and center. 1200 (not lg) because the 60px nowrap headline needs ~600px. */

export function Hero() {
  return (
    <section className="bg-hero relative overflow-hidden">
      <div className="mx-auto flex max-w-[1200px] flex-col items-center gap-8 px-6 pb-5 pt-10 min-[1200px]:flex-row min-[1200px]:py-1">
        {/* Left: copy (matches comp — no bullet list). nowrap keeps each
            headline line intact (breaks only at <br/>); clamp() shrinks the
            type before it can overflow narrow viewports. */}
        <div className="w-full min-w-0 text-center min-[1200px]:flex-[1_1_540px] min-[1200px]:text-left">
          <h1 className="rise m-0 whitespace-nowrap text-[clamp(28px,8.5vw,60px)] leading-[1.08] tracking-[-0.5px] text-ink">
            SsenbAI가 알려주는
            <br />
            가장 효율적인 AI공부
          </h1>
          <p className="rise rise-d1 mx-auto mt-5 max-w-[470px] text-[17px] leading-[1.6] text-muted min-[1200px]:mx-0">
            LLM? 컴퓨터 비전?
            <br />
            따라가기만 하면 성장하는 체계적인 커리큘럼
          </p>
          <p className="rise rise-d2 mb-4 mt-8 text-[16px] font-medium text-ink">
            지금 <span className="font-bold text-primary">첫 걸음</span>을 시작하세요
          </p>
          <div className="rise rise-d3 flex flex-wrap justify-center gap-3 min-[1200px]:justify-start">
            <ButtonLink href={MODEL_LESSON} variant="primary">
              학습하기
            </ButtonLink>
            <ButtonLink href="/curriculum" variant="secondary">
              커리큘럼 보기
            </ButtonLink>
          </div>
        </div>

        {/* Right: mascot stage + 4 floating cards + arrow, composed on a
            560×570 design canvas (the desktop rendering, bottom dead space
            trimmed). The wrapper is a size container; children are positioned
            in % and sized in cqw (1cqw = 5.6px at full width), so the whole
            composition scales down as one image without drifting apart. */}
        <div className="rise rise-d2 w-full min-w-0 min-[1200px]:flex-[1_1_520px]">
          <div className="@container relative mx-auto w-full max-w-[560px]">
            <div className="relative aspect-[560/570]">
              {/* man mascot (large) */}
              <Image
                src={MASCOT.men}
                alt=""
                width={620}
                height={506}
                priority
                className="absolute left-[4%] top-[7.6%] h-auto w-[86%] object-contain"
              />
              {/* Ssenbai alphabet characters — centered under the man, in front */}
              <Image
                src={MASCOT.alphabet}
                alt=""
                width={560}
                height={191}
                className="absolute bottom-[2.1%] left-[8%] z-10 h-auto w-[80%] object-contain"
              />

              {/* hand-drawn accent arrow — points toward the mascot */}
              <svg
                className="absolute left-[2%] top-[21.8%] h-[14.6cqw] w-[21.4cqw]"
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
                className="animate-float absolute left-[2%] top-[47.9%] z-20 w-[30.7cqw]"
              />
              {/* Right of the person: 3 cards clustered at the far-right edge.
                  Machine Learning in front (z-30); Computer Vision peeks out
                  from behind-left (z-10); Large Language Model below. */}
              <FloatingCodeCard
                title="Computer Vision"
                className="animate-float absolute right-[14%] top-[41.3%] z-10 w-[29.3cqw]"
                style={{ animationDelay: "0.8s" }}
              />
              <FloatingCodeCard
                title="Machine Learning"
                className="animate-float absolute right-0 top-[31.5%] z-30 w-[32.5cqw]"
                style={{ animationDelay: "1.4s" }}
              />
              <FloatingCodeCard
                title="Large Language Model"
                className="animate-float absolute right-0 top-[52.2%] z-20 w-[35.7cqw]"
                style={{ animationDelay: "2.1s" }}
              />
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}

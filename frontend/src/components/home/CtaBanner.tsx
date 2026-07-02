import { ButtonLink } from "@/components/ui/Button";

const MODEL_LESSON = "/lessons/cv.image-classifier-cnn";

export function CtaBanner() {
  return (
    <section className="bg-canvas px-6 pb-[92px] pt-4">
      <div className="mx-auto max-w-[1200px]">
        <div className="bg-cta relative flex flex-col items-center gap-8 overflow-hidden rounded-cta px-6 py-10 sm:px-8 sm:py-[52px] lg:flex-row lg:justify-between lg:px-14">
          <div className="cta-dots absolute inset-0 opacity-[0.14]" aria-hidden />
          <div className="relative z-10 min-w-0 text-center text-on-dark lg:flex-[1_1_480px] lg:text-left">
            <h2 className="m-0 text-[28px] leading-[1.18] sm:text-[36px]">지금 실력을 끌어올리세요</h2>
            <p className="mx-auto mt-3.5 max-w-[480px] text-[15px] leading-relaxed text-white/90 lg:mx-0">
              데모 레슨 하나면 충분합니다. 개념을 읽고 블록을 맞춰, 오늘 바로 CNN
              이미지 분류기를 손으로 완성해 보세요.
            </p>
            <div className="mt-6 flex flex-wrap items-center justify-center gap-5 lg:justify-start">
              <ButtonLink href={MODEL_LESSON} variant="onCta">
                무료로 시작하기 →
              </ButtonLink>
              <div className="flex items-center gap-3">
                <div className="flex">
                  <span className="grad-a h-[34px] w-[34px] rounded-full border-2 border-white" />
                  <span className="grad-b -ml-2.5 h-[34px] w-[34px] rounded-full border-2 border-white" />
                  <span className="grad-c -ml-2.5 h-[34px] w-[34px] rounded-full border-2 border-white" />
                  <span className="grad-d -ml-2.5 h-[34px] w-[34px] rounded-full border-2 border-white" />
                </div>
                <span className="text-[13px] text-white/90">15,000+ 학습자와 함께</span>
              </div>
            </div>
          </div>
          <div className="relative z-10 flex-none">
            <div className="flex h-[154px] w-[154px] items-center justify-center rounded-full bg-white/[0.14]">
              <div className="flex h-[98px] w-[98px] items-center justify-center rounded-xl bg-canvas shadow-cta-icon">
                <svg width="46" height="46" viewBox="0 0 24 24" fill="none" aria-hidden>
                  <path
                    d="M13 2L4.5 13.5H11L10 22L19.5 10.5H13L13 2Z"
                    fill="var(--color-primary)"
                  />
                </svg>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}

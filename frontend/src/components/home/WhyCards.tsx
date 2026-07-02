import { SectionEyebrow, WindowDots } from "./primitives";

const CARDS = [
  {
    title: "개념 + 실습 한 화면",
    desc: "왼쪽에서 개념을 읽고 오른쪽에서 바로 블록을 배치합니다. 맥락 전환 없이 이해가 곧 손끝으로 이어집니다.",
    bg: "bg-pastel-blue",
  },
  {
    title: "결정론적 즉시 채점",
    desc: "슬롯 매칭으로 LLM 비용 0, 지연 0. 정답을 구성하면 기대 출력이 바로 공개됩니다.",
    bg: "bg-pastel-amber",
  },
  {
    title: "순차 졸업 난이도",
    desc: "easy를 다 풀면 medium, 그다음 hard가 시스템에 의해 열립니다. 무리 없이 한 계단씩.",
    bg: "bg-pastel-green",
  },
];

export function WhyCards() {
  return (
    <section className="bg-why py-[86px]">
      <div className="mx-auto flex max-w-[1200px] flex-col items-center gap-11 px-6 lg:flex-row">
        <div className="order-2 flex w-full min-w-0 flex-wrap gap-[18px] lg:order-1 lg:flex-[1_1_620px]">
          {CARDS.map((c) => (
            <div
              key={c.title}
              className="min-w-0 flex-[1_1_180px] overflow-hidden rounded-lg bg-canvas shadow-why"
            >
              <div className="bg-tone-d relative h-[118px]">
                <div className="absolute left-3 top-3">
                  <WindowDots size={7} />
                </div>
                <div className="absolute left-3 right-3 top-[38px] flex flex-col gap-[7px]">
                  <span className="skel h-[6px] w-[75%] rounded" />
                  <span className="skel h-[6px] w-[55%] rounded opacity-70" />
                  <span className="skel h-[6px] w-[64%] rounded opacity-60" />
                </div>
              </div>
              <div className={`p-[18px] ${c.bg}`}>
                <h3 className="m-0 text-[17px] font-bold text-ink">{c.title}</h3>
                <p className="mt-2 text-[13px] leading-relaxed text-body-muted">
                  {c.desc}
                </p>
              </div>
            </div>
          ))}
        </div>

        <div className="order-1 w-full min-w-0 max-w-[520px] text-center lg:order-2 lg:max-w-none lg:flex-[1_1_300px] lg:text-left">
          <SectionEyebrow>WHY SSENBAI</SectionEyebrow>
          <h2 className="mt-2.5 text-[34px] leading-[1.14] text-ink sm:text-[42px]">
            왜{" "}
            <span className="inline-block rounded-md bg-primary px-3 text-on-dark">
              SsenbAI
            </span>
            <br />
            인가?
          </h2>
          <p className="mt-4 text-[15px] leading-relaxed text-muted">
            이론만 배우지 마세요. 배운 개념을 실습하고, 주기적으로 복습해 한 걸음씩
            실력을 쌓습니다.
          </p>
          <div className="mt-6 flex items-center justify-center gap-3 lg:justify-start">
            <span className="bg-brand inline-flex h-[58px] w-[58px] items-center justify-center rounded-2xl">
              <svg width="26" height="26" viewBox="0 0 24 24" fill="none" aria-hidden>
                <path d="M13 2L4.5 13.5H11L10 22L19.5 10.5H13L13 2Z" fill="white" />
              </svg>
            </span>
            <span className="bg-pastel-amber inline-block h-[46px] w-[46px] rounded-full" />
            <span className="bg-pastel-green inline-block h-10 w-10 rounded-[13px]" />
          </div>
        </div>
      </div>
    </section>
  );
}

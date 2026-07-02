"use client";

import { useState } from "react";
import { SectionEyebrow } from "./primitives";

const ITEMS = [
  {
    quote:
      "GPU도 없고 설치도 막막했는데, 개념을 읽고 바로 옆에서 블록을 맞추니 CNN이 손에 잡혔어요. 하루 만에 이미지 분류기를 완성했습니다.",
    name: "김서연",
    role: "비전공 취업 준비생",
  },
  {
    quote:
      "수식만 보던 논문 개념이 실습 셀과 1:1로 연결되어 있어 이해가 빨랐습니다. Master 토글로 유도까지 파고들 수 있는 점이 좋았어요.",
    name: "이도현",
    role: "컴퓨터공학과 3학년",
  },
  {
    quote:
      "오답 블록이 섞인 medium 단계가 특히 도움이 됐어요. 헷갈리는 축 순서를 직접 틀려보며 확실히 익혔습니다.",
    name: "박지우",
    role: "데이터 분석가",
  },
];

export function Testimonials() {
  const [index, setIndex] = useState(0);
  const t = ITEMS[index];
  const move = (d: number) => setIndex((i) => (i + d + ITEMS.length) % ITEMS.length);

  return (
    <section className="bg-canvas py-[90px]">
      <div className="mx-auto max-w-[1200px] px-6 text-center">
        <SectionEyebrow>TESTIMONIALS</SectionEyebrow>
        <h2 className="mt-2 text-[34px] text-ink">수강 후기</h2>
        <div className="bg-testimonial relative mx-auto mt-9 max-w-[760px] rounded-xl px-7 py-10 sm:px-[60px] sm:py-[50px]">
          <div className="quote-mark absolute left-6 top-3 font-heading text-[56px] leading-none sm:left-8 sm:top-4 sm:text-[76px]">
            &ldquo;
          </div>
          <div className="grad-avatar mx-auto mb-5 h-[66px] w-[66px] rounded-full border-4 border-white shadow-avatar" />
          <p className="relative z-10 m-0 text-[17px] font-medium italic leading-relaxed text-ink-2 sm:text-[20px]">
            {t.quote}
          </p>
          <div className="mt-5 font-bold text-ink">{t.name}</div>
          <div className="text-[13px] text-muted-2">{t.role}</div>

          <button
            onClick={() => move(-1)}
            aria-label="이전 후기"
            className="absolute left-[-22px] top-1/2 flex h-[46px] w-[46px] -translate-y-1/2 items-center justify-center rounded-full border border-border-arrow bg-canvas text-[20px] text-primary shadow-arrow-prev"
          >
            ‹
          </button>
          <button
            onClick={() => move(1)}
            aria-label="다음 후기"
            className="absolute right-[-22px] top-1/2 flex h-[46px] w-[46px] -translate-y-1/2 items-center justify-center rounded-full bg-primary text-[20px] text-on-dark shadow-arrow-next"
          >
            ›
          </button>
        </div>
      </div>
    </section>
  );
}

import { Logo } from "./Logo";

/** Blue footer (comp): centered brand + tagline + copyright. */
export function Footer() {
  return (
    <footer className="bg-footer text-on-dark">
      <div className="mx-auto flex max-w-[1200px] flex-col items-center gap-4 px-6 py-[50px] text-center">
        <Logo onDark />
        <p className="m-0 max-w-[660px] text-[13px] leading-relaxed text-white/85">
          GPU 없이 체화하는 AI 교육 플랫폼 · 홈 · 커리큘럼 · 개념+블록 배치 노트북 · 뉴스
        </p>
        <p className="m-0 text-[12px] text-white/60">
          © 2026 SsenbAI · 블록 검증은 결정론적 슬롯 매칭(LLM 0)
        </p>
      </div>
    </footer>
  );
}

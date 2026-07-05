import { Logo } from "./Logo";

/** Blue footer (comp): centered brand + tagline + copyright. */
export function Footer() {
  return (
    <footer className="bg-footer text-on-dark">
      <div className="mx-auto flex max-w-[1200px] flex-col items-center gap-4 px-6 py-[50px] text-center">
        <Logo onDark />
        <p className="m-0 max-w-[660px] text-[13px] leading-relaxed text-white/85">
          가장 효율적인 인공지능 교육 플랫폼
        </p>
        <p className="m-0 text-[12px] text-white/60">© 2026 SsenbAI</p>
      </div>
    </footer>
  );
}

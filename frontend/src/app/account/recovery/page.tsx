import Link from "next/link";
import { Logo } from "@/components/site/Logo";

/** ID/비밀번호 찾기 — 이메일 발송 인프라 도입 전 안내 페이지 (후속 기능). */
export default function AccountRecoveryPage() {
  return (
    <div className="bg-hero flex min-h-[calc(100vh-56px)] items-start justify-center px-6 py-16">
      <div className="w-full max-w-[420px] rounded-card border border-hairline bg-canvas px-8 py-10 text-center shadow-card-idle">
        <div className="flex justify-center">
          <Logo />
        </div>
        <h1 className="mt-6 text-[22px] text-ink">ID / 비밀번호 찾기</h1>
        <p className="mt-3 text-[14px] leading-relaxed text-muted">
          이메일 인증 기반 계정 찾기 기능을 준비 중입니다.
          <br />
          도움이 필요하시면 관리자에게 문의해주세요.
        </p>
        <p className="mt-2 text-[13px] text-faint">support@ssenbai.dev</p>
        <Link
          href="/login"
          className="mt-7 inline-flex rounded-btn bg-primary px-6 py-2.5 text-[15px] font-bold text-on-dark transition-transform duration-100 active:scale-95"
        >
          로그인으로 돌아가기
        </Link>
      </div>
    </div>
  );
}

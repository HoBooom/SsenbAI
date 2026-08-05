"use client";

import { usePathname } from "next/navigation";
import { GlobalNav } from "@/components/nav/GlobalNav";
import { SideRail } from "@/components/nav/SideRail";
import { Footer } from "@/components/site/Footer";
import { OnboardingModal } from "@/components/auth/OnboardingModal";

/** 학습(레슨) 페이지는 상단 내비 대신 우측 사이드 레일(md+) + 좌측 드로어 목차를 쓴다.
    모바일은 상단 바 유지. 커리큘럼은 시안(Curriculum.dc.html)대로 전역 상단 내비를 쓴다. */
function usesSideRail(pathname: string): boolean {
  return pathname.startsWith("/lessons");
}

export function Chrome({ children }: { children: React.ReactNode }) {
  const pathname = usePathname() ?? "/";
  // 푸터(브랜드 마감 영역)는 홈에서만 — 학습/커리큘럼/뉴스 등 기능 페이지에선 숨긴다.
  const showFooter = pathname === "/";

  // 관리 콘솔(자체 콘솔 상단바)·실력 진단(자체 상단 바)·미리보기(자체 레일)는
  // 독립 화면 — 전역 사이트 내비·푸터를 숨긴다.
  if (
    pathname.startsWith("/admin") ||
    pathname.startsWith("/diagnosis") ||
    pathname.startsWith("/preview")
  ) {
    return (
      <div className="flex min-h-screen flex-col">
        <main className="flex-1">{children}</main>
      </div>
    );
  }

  if (usesSideRail(pathname)) {
    return (
      <>
        {/* 모바일(<md)에서는 상단 바 + 햄버거 그대로 */}
        <div className="md:hidden">
          <GlobalNav />
        </div>
        <SideRail />
        {/* 본문은 접힘 레일 폭(60px)만큼 우측 여백 — 펼침은 오버레이 */}
        <div className="flex min-h-screen flex-col md:pr-[60px]">
          <main className="flex-1">{children}</main>
        </div>
        <OnboardingModal />
      </>
    );
  }

  return (
    <div className="flex min-h-screen flex-col">
      <GlobalNav />
      <main className="flex-1">{children}</main>
      {showFooter && <Footer />}
      {/* 프로필 미완료 계정(주로 소셜 로그인)에게만 뜬다. 진단·관리 콘솔·미리보기
          같은 집중 화면에서는 흐름을 끊지 않도록 위쪽 분기에서 제외했다. */}
      <OnboardingModal />
    </div>
  );
}

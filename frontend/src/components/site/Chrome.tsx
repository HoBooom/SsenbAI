"use client";

import { usePathname } from "next/navigation";
import { GlobalNav } from "@/components/nav/GlobalNav";
import { SideRail } from "@/components/nav/SideRail";
import { SubNav } from "@/components/nav/SubNav";
import { Footer } from "@/components/site/Footer";

/** 커리큘럼·학습 페이지는 상단 내비 대신 우측 사이드 레일(md+)을 쓴다. 모바일은 기존 상단 바 유지. */
function usesSideRail(pathname: string): boolean {
  return pathname.startsWith("/curriculum") || pathname.startsWith("/lessons");
}

export function Chrome({ children }: { children: React.ReactNode }) {
  const pathname = usePathname() ?? "/";
  // 푸터(브랜드 마감 영역)는 홈에서만 — 학습/커리큘럼/뉴스 등 기능 페이지에선 숨긴다.
  const showFooter = pathname === "/";

  if (usesSideRail(pathname)) {
    return (
      <>
        {/* 모바일(<md)에서는 상단 바 + 햄버거 그대로 */}
        <div className="md:hidden">
          <GlobalNav />
          <SubNav />
        </div>
        <SideRail />
        {/* 본문은 접힘 레일 폭(60px)만큼 우측 여백 — 펼침은 오버레이 */}
        <div className="flex min-h-screen flex-col md:pr-[60px]">
          <main className="flex-1">{children}</main>
        </div>
      </>
    );
  }

  return (
    <div className="flex min-h-screen flex-col">
      <GlobalNav />
      <SubNav />
      <main className="flex-1">{children}</main>
      {showFooter && <Footer />}
    </div>
  );
}

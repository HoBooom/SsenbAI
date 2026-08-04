"use client";

import { useEffect, useState } from "react";
import Image from "next/image";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { BRAND } from "@/lib/assets";
import { DATA_SOURCE } from "@/lib/config";
import { AUTH_EVENT, getStoredUser, logout, type StoredUser } from "@/lib/auth";
import { ConfirmDialog } from "@/components/ui/ConfirmDialog";
import { MVP_PRICING_ENABLED } from "@/lib/mvp-scope";

// 데모용 cv 레슨은 폐기됐다(2026-08-05) — 레일의 [학습하기]는 과목을 고르는
// 커리큘럼으로 보낸다. 상단 내비처럼 마지막 학습 지점으로 보내지 않는 이유는,
// 이 레일은 이미 레슨 안에서만 뜨기 때문이다(현재 위치가 곧 마지막 지점).
const MODEL_LESSON = "/curriculum";
const IS_API = DATA_SOURCE === "api";

/** 레일 폭 — Chrome의 본문 pr과 짝을 이룬다 (접힘 60px 고정, 펼침은 오버레이). */
export const RAIL_WIDTH = 60;

const NAV_ITEMS = [
  { label: "홈", href: "/", match: (p: string) => p === "/" },
  { label: "커리큘럼", href: "/curriculum", match: (p: string) => p.startsWith("/curriculum") },
  { label: "학습하기", href: MODEL_LESSON, match: (p: string) => p.startsWith("/lessons") },
  { label: "Tech 뉴스", href: "/news", match: (p: string) => p.startsWith("/news") },
  { label: "Paper 경향", href: "/papers", match: (p: string) => p.startsWith("/papers") },
  // 가격은 MVP에서 생략(lib/mvp-scope.ts) — 라우트가 홈으로 리다이렉트된다.
  ...(MVP_PRICING_ENABLED
    ? [{ label: "가격", href: "/pricing", match: (p: string) => p.startsWith("/pricing") }]
    : []),
];

const navRowCls = (active: boolean) =>
  `block rounded-[3px] px-2.5 py-2 text-[13.5px] text-ink ${
    active ? "bg-surface-muted font-bold" : "font-semibold hover:bg-surface-muted"
  }`;

const accountRowCls =
  "block rounded-[3px] px-2.5 py-[7px] text-[13px] font-semibold text-ink hover:bg-surface-muted";

/**
 * 커리큘럼/학습 페이지 전용 우측 사이드 레일 (md+) — 상단 내비 대체.
 * Paper & Ink 글로벌 레일(SectionML.dc.html) 스타일: 무아이콘 텍스트 행,
 * 활성 = 크림(bg-surface-muted)·semibold, 하단 아바타 칩 + 계정 링크.
 * 접힘(60px) 기본 — 로고만 표시, 토글로 펼침(232px, 본문 위 오버레이).
 */
export function SideRail() {
  const pathname = usePathname() ?? "/";
  const [open, setOpen] = useState(false);
  const [confirmOpen, setConfirmOpen] = useState(false);

  const [user, setUser] = useState<StoredUser | null>(null);
  useEffect(() => {
    if (!IS_API) return;
    const sync = () => setUser(getStoredUser());
    sync();
    window.addEventListener(AUTH_EVENT, sync);
    return () => window.removeEventListener(AUTH_EVENT, sync);
  }, []);

  if (!open) {
    return (
      <aside
        aria-label="사이드 내비게이션"
        className="chrome-enter fixed right-0 top-0 z-50 hidden h-screen w-[60px] flex-col items-center gap-2.5 border-l border-hairline bg-canvas py-3 md:flex"
      >
        <button
          type="button"
          onClick={() => setOpen(true)}
          aria-label="사이드바 펼치기"
          aria-expanded={false}
          className="cursor-pointer p-1 text-[12px] text-muted hover:text-ink"
        >
          ◀
        </button>
        <Link href="/" title="SsenbAI 홈">
          <Image src={BRAND.icon} alt="SsenbAI" width={22} height={22} className="h-[22px] w-[22px] rounded-[4px] object-contain" />
        </Link>
      </aside>
    );
  }

  return (
    <aside
      aria-label="사이드 내비게이션"
      className="chrome-enter fixed right-0 top-0 z-50 hidden h-screen w-[232px] flex-col border-l border-hairline bg-canvas px-3 pb-4 pt-3.5 shadow-why md:flex"
    >
      {/* 상단: 접기 + 로고 */}
      <div className="flex items-center gap-0.5">
        <button
          type="button"
          onClick={() => setOpen(false)}
          aria-label="사이드바 접기"
          aria-expanded
          className="shrink-0 cursor-pointer px-1 py-1.5 text-[12px] text-muted hover:text-ink"
        >
          ▶
        </button>
        <Link href="/" title="SsenbAI 홈" className="flex items-center gap-2 px-1 py-1.5">
          <Image src={BRAND.icon} alt="SsenbAI" width={26} height={26} className="h-[26px] w-[26px] rounded-[5px] object-contain" />
          <span className="text-[15px] font-bold tracking-[-0.3px] text-ink">SsenbAI</span>
        </Link>
      </div>

      {/* 내비 항목 */}
      <nav className="mt-3.5 flex flex-col gap-0.5">
        {NAV_ITEMS.map((it) => (
          <Link key={it.label} href={it.href} className={navRowCls(it.match(pathname))}>
            {it.label}
          </Link>
        ))}
      </nav>

      {/* 하단: 계정 */}
      <div className="mt-auto border-t border-hairline pt-3">
        {!IS_API ? (
          <Link href="/me" className={accountRowCls}>
            내 정보
          </Link>
        ) : user ? (
          <>
            <div className="flex items-center gap-2 px-2.5 pb-2.5">
              <span className="inline-flex h-[26px] w-[26px] shrink-0 items-center justify-center rounded-full bg-tag-blue-bg text-[12px] font-bold text-tag-blue-text">
                {user.name.slice(0, 1)}
              </span>
              <span className="min-w-0">
                <span className="block text-[12.5px] font-bold leading-[1.3] text-ink">{user.name}</span>
                <span className="block overflow-hidden text-ellipsis whitespace-nowrap text-[11px] leading-[1.3] text-muted">
                  {user.email}
                </span>
              </span>
            </div>
            <Link href="/me" className={accountRowCls}>
              계정 설정
            </Link>
            <button
              type="button"
              onClick={() => setConfirmOpen(true)}
              className={`${accountRowCls} w-full cursor-pointer text-left`}
            >
              로그아웃
            </button>
          </>
        ) : (
          <>
            <Link href="/login" className={accountRowCls}>
              로그인
            </Link>
            <Link href="/signup" className={accountRowCls}>
              회원가입
            </Link>
          </>
        )}
      </div>

      <ConfirmDialog
        open={confirmOpen}
        title="로그아웃"
        message="정말 로그아웃 하시겠습니까?"
        confirmLabel="로그아웃"
        tone="danger"
        onCancel={() => setConfirmOpen(false)}
        onConfirm={() => {
          setConfirmOpen(false);
          void logout();
        }}
      />
    </aside>
  );
}

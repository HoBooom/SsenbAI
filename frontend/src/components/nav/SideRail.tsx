"use client";

import { useEffect, useState } from "react";
import Image from "next/image";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { BRAND } from "@/lib/assets";
import { DATA_SOURCE } from "@/lib/config";
import { AUTH_EVENT, getStoredUser, logout, type StoredUser } from "@/lib/auth";
import { ConfirmDialog } from "@/components/ui/ConfirmDialog";

const MODEL_LESSON = "/lessons/cv.image-classifier-cnn";
const IS_API = DATA_SOURCE === "api";

/** 레일 폭 — Chrome의 본문 pr과 짝을 이룬다 (접힘 60px 고정, 펼침은 오버레이). */
export const RAIL_WIDTH = 60;

/* ---- 아이콘 (stroke=currentColor, 20px) ---- */

function HomeIcon() {
  return (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden>
      <path d="m3 11 9-8 9 8" />
      <path d="M5 9.5V21h14V9.5" />
    </svg>
  );
}
function CurriculumIcon() {
  return (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden>
      <path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z" />
      <path d="M4 19a2 2 0 0 1 2-2h13" />
    </svg>
  );
}
function LearnIcon() {
  return (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden>
      <circle cx="12" cy="12" r="9" />
      <path d="m10 8.5 5 3.5-5 3.5z" />
    </svg>
  );
}
function NewsIcon() {
  return (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden>
      <rect x="3" y="4" width="15" height="16" rx="2" />
      <path d="M18 8h1.5a1.5 1.5 0 0 1 1.5 1.5V18a2 2 0 0 1-2 2H5M7 8h7M7 12h7M7 16h4" />
    </svg>
  );
}
function GearIcon() {
  return (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden>
      <circle cx="12" cy="12" r="3" />
      <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z" />
    </svg>
  );
}
function LoginIcon() {
  return (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden>
      <circle cx="12" cy="8" r="3.6" />
      <path d="M5 20c1.4-3.2 4-4.8 7-4.8s5.6 1.6 7 4.8" />
    </svg>
  );
}
function LogoutIcon() {
  return (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden>
      <path d="M14 4H6a1 1 0 0 0-1 1v14a1 1 0 0 0 1 1h8" />
      <path d="m16 8 4 4-4 4M20 12H9" />
    </svg>
  );
}
/** 접기/펼치기 — 오른쪽 레일이므로 펼침 화살표는 왼쪽을 향한다. */
function CollapseIcon({ open }: { open: boolean }) {
  return (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden
      className={`transition-transform duration-150 ${open ? "" : "rotate-180"}`}>
      <path d="m9 6 6 6-6 6" />
    </svg>
  );
}

const NAV_ITEMS = [
  { label: "홈", href: "/", icon: <HomeIcon />, match: (p: string) => p === "/" },
  { label: "커리큘럼", href: "/curriculum", icon: <CurriculumIcon />, match: (p: string) => p.startsWith("/curriculum") },
  { label: "학습하기", href: MODEL_LESSON, icon: <LearnIcon />, match: (p: string) => p.startsWith("/lessons") },
  { label: "뉴스", href: "/news", icon: <NewsIcon />, match: (p: string) => p.startsWith("/news") },
];

/**
 * 커리큘럼/학습 페이지 전용 우측 사이드 레일 (md+) — 상단 내비 대체.
 * 접힘(60px) 기본, 토글로 펼침(224px, 본문 위 오버레이).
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

  const itemCls = (active: boolean) =>
    `flex items-center rounded-md transition-colors ${open ? "gap-3 px-3 py-2.5" : "h-10 w-10 justify-center"} ${
      active ? "bg-accent-surface text-primary" : "text-ink-nav hover:bg-surface-muted"
    }`;

  return (
    <aside
      aria-label="사이드 내비게이션"
      className={`chrome-enter fixed right-0 top-0 z-50 hidden h-screen flex-col border-l border-border-nav bg-canvas transition-[width] duration-200 md:flex ${
        open ? "w-[224px] shadow-why" : "w-[60px]"
      }`}
    >
      {/* 상단: 로고 + 접기/펼치기 */}
      <div className={`flex items-center py-4 ${open ? "justify-between px-3" : "flex-col gap-3"}`}>
        <Link href="/" title="SsenbAI 홈" className="flex items-center gap-2.5">
          <Image src={BRAND.icon} alt="SsenbAI" width={30} height={30} className="h-[30px] w-[30px] rounded-md object-contain" />
          {open && <span className="font-heading text-[18px] text-ink">SsenbAI</span>}
        </Link>
        <button
          type="button"
          onClick={() => setOpen((o) => !o)}
          aria-label={open ? "사이드바 접기" : "사이드바 펼치기"}
          aria-expanded={open}
          className="flex h-8 w-8 items-center justify-center rounded-md text-faint transition-colors hover:bg-surface-muted hover:text-ink"
        >
          <CollapseIcon open={open} />
        </button>
      </div>

      {/* 내비 항목 */}
      <nav className={`flex flex-col gap-1 ${open ? "px-3" : "items-center"}`}>
        {NAV_ITEMS.map((it) => (
          <Link key={it.label} href={it.href} title={it.label} className={itemCls(it.match(pathname))}>
            {it.icon}
            {open && <span className="text-[14px] font-semibold">{it.label}</span>}
          </Link>
        ))}
      </nav>

      {/* 하단: 계정 */}
      <div className={`mt-auto flex flex-col gap-1 border-t border-border-soft py-3 ${open ? "px-3" : "items-center"}`}>
        {IS_API && user && open && (
          <div className="px-3 pb-2">
            <div className="truncate text-[13px] font-bold text-ink">{user.name}</div>
            <div className="truncate text-[11.5px] text-faint">{user.email}</div>
          </div>
        )}
        {!IS_API ? (
          <Link href="/me" title="내 정보" className={itemCls(pathname.startsWith("/me"))}>
            <LoginIcon />
            {open && <span className="text-[14px] font-semibold">내 정보</span>}
          </Link>
        ) : user ? (
          <>
            <Link href="/me" title="계정 설정" className={itemCls(pathname.startsWith("/me"))}>
              <GearIcon />
              {open && <span className="text-[14px] font-semibold">계정 설정</span>}
            </Link>
            <button type="button" title="로그아웃" onClick={() => setConfirmOpen(true)} className={itemCls(false)}>
              <LogoutIcon />
              {open && <span className="text-[14px] font-semibold">로그아웃</span>}
            </button>
          </>
        ) : (
          <Link href="/login" title="로그인" className={itemCls(false)}>
            <LoginIcon />
            {open && <span className="text-[14px] font-semibold">로그인</span>}
          </Link>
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

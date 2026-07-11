"use client";

import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Logo } from "@/components/site/Logo";
import { DATA_SOURCE } from "@/lib/config";
import { AUTH_EVENT, getStoredUser, logout, type StoredUser } from "@/lib/auth";
import { ConfirmDialog } from "@/components/ui/ConfirmDialog";

const MODEL_LESSON = "/lessons/cv.image-classifier-cnn";

type NavItem = { label: string; href: string; match: (p: string) => boolean };

const ITEMS: NavItem[] = [
  { label: "홈", href: "/", match: (p) => p === "/" },
  { label: "커리큘럼", href: "/curriculum", match: (p) => p.startsWith("/curriculum") },
  { label: "학습하기", href: MODEL_LESSON, match: (p) => p.startsWith("/lessons") },
  { label: "뉴스", href: "/news", match: (p) => p.startsWith("/news") },
];

const ADMIN_ROLES = new Set(["instructor", "org_admin", "super_admin"]);
const IS_API = DATA_SOURCE === "api";

/* ---- 내 정보 드롭다운 아이콘 (작은 인라인 SVG, 토큰 색상 상속) ---- */

function PersonIcon() {
  return (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" aria-hidden>
      <circle cx="12" cy="8" r="3.6" />
      <path d="M5 20c1.4-3.2 4-4.8 7-4.8s5.6 1.6 7 4.8" />
    </svg>
  );
}
function GearIcon() {
  // Feather "settings" (MIT) — 표준 패스 사용(수제 패스는 형태 깨짐)
  return (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden>
      <circle cx="12" cy="12" r="3" />
      <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z" />
    </svg>
  );
}
function ProgressIcon() {
  return (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" aria-hidden>
      <path d="M4 20V10M10 20V4M16 20v-7M22 20H2" />
    </svg>
  );
}
function ConsoleIcon() {
  return (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden>
      <rect x="3" y="4" width="18" height="16" rx="2" />
      <path d="m7.5 9.5 3 2.5-3 2.5M12.5 14.5h4" />
    </svg>
  );
}
function HomeIcon() {
  return (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden>
      <path d="m3 11 9-8 9 8" />
      <path d="M5 9.5V21h14V9.5" />
    </svg>
  );
}
function LogoutIcon() {
  return (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden>
      <path d="M14 4H6a1 1 0 0 0-1 1v14a1 1 0 0 0 1 1h8" />
      <path d="m16 8 4 4-4 4M20 12H9" />
    </svg>
  );
}

/** 로그인 후 "내 정보" 드롭다운 — 서비스가 제공하는 항목만 노출한다. */
function AccountMenu({
  user,
  onNavigate,
  onLogout,
}: {
  user: StoredUser;
  onNavigate: () => void;
  onLogout: () => void;
}) {
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!open) return;
    function onOutside(e: MouseEvent) {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false);
    }
    document.addEventListener("mousedown", onOutside);
    return () => document.removeEventListener("mousedown", onOutside);
  }, [open]);

  const itemCls =
    "flex w-full items-center gap-2.5 rounded-sm px-3 py-2.5 text-left text-[14px] font-medium text-ink transition-colors hover:bg-surface-muted";

  function closeAnd(fn?: () => void) {
    setOpen(false);
    onNavigate();
    fn?.();
  }

  return (
    <div ref={ref} className="relative">
      <button
        type="button"
        onClick={() => setOpen((o) => !o)}
        aria-expanded={open}
        aria-haspopup="menu"
        className="flex items-center gap-2 rounded-md bg-black px-5 py-[11px] text-[15px] font-bold text-on-dark transition-transform duration-100 active:scale-95"
      >
        <PersonIcon />
        내 정보
      </button>

      {open && (
        <div
          role="menu"
          className="absolute right-0 top-[calc(100%+10px)] w-[264px] rounded-card border border-hairline bg-canvas p-2 shadow-why"
        >
          {/* 사용자 정보 */}
          <div className="px-3 pb-3 pt-2">
            <div className="truncate text-[16px] font-bold text-ink">{user.name}</div>
            <div className="truncate text-[13px] text-faint">{user.email}</div>
          </div>

          <div className="mx-1 border-t border-border-soft" />

          <div className="py-1.5">
            <Link href="/me" role="menuitem" className={itemCls} onClick={() => closeAnd()}>
              <GearIcon />계정 설정
            </Link>
            <Link href="/curriculum" role="menuitem" className={itemCls} onClick={() => closeAnd()}>
              <ProgressIcon />내 학습 진도
            </Link>
            {ADMIN_ROLES.has(user.role) && (
              <Link href="/admin" role="menuitem" className={itemCls} onClick={() => closeAnd()}>
                <ConsoleIcon />관리 콘솔
              </Link>
            )}
            <Link href="/" role="menuitem" className={itemCls} onClick={() => closeAnd()}>
              <HomeIcon />홈페이지로 가기
            </Link>
          </div>

          <div className="mx-1 border-t border-border-soft" />

          <div className="pt-1.5">
            <button
              type="button"
              role="menuitem"
              onClick={() => closeAnd(onLogout)}
              className={itemCls}
            >
              <LogoutIcon />로그아웃
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

/* Below md the bar collapses to logo + hamburger; links and actions move
   into a dropdown panel under the header. */

export function GlobalNav() {
  const pathname = usePathname() ?? "/";
  const [open, setOpen] = useState(false);
  const [confirmOpen, setConfirmOpen] = useState(false);
  const close = () => setOpen(false);

  // Session state — api mode only. SSR renders logged-out; hydrated on mount
  // and kept in sync via the AUTH_EVENT window event (login/logout/expiry).
  const [user, setUser] = useState<StoredUser | null>(null);
  useEffect(() => {
    if (!IS_API) return;
    const sync = () => setUser(getStoredUser());
    sync();
    window.addEventListener(AUTH_EVENT, sync);
    return () => window.removeEventListener(AUTH_EVENT, sync);
  }, []);

  function handleLogout() {
    close();
    setConfirmOpen(true);
  }

  const blackPill =
    "rounded-md bg-black px-5 py-[11px] text-[15px] font-bold text-on-dark transition-transform duration-100 active:scale-95";

  return (
    <header className="frosted chrome-enter sticky top-0 z-50 border-b border-border-nav">
      <nav className="mx-auto flex h-[72px] max-w-[1200px] items-center gap-6 px-4 sm:px-6">
        <Link
          href="/"
          onClick={close}
          className="shrink-0 transition-transform duration-100 active:scale-[0.97]"
        >
          <Logo />
        </Link>

        <div className="hidden min-w-0 flex-1 items-center justify-center gap-[26px] md:flex">
          {ITEMS.map((it) => {
            const active = it.match(pathname);
            return (
              <Link
                key={it.label}
                href={it.href}
                className={`whitespace-nowrap py-1 text-[15px] font-medium transition-transform duration-100 active:scale-[0.96] ${
                  active ? "text-primary" : "text-ink-nav"
                }`}
              >
                {it.label}
              </Link>
            );
          })}
        </div>

        <div className="hidden shrink-0 items-center gap-2.5 md:flex">
          {!IS_API ? (
            <Link href="/me" className={blackPill}>
              내 정보
            </Link>
          ) : user ? (
            <AccountMenu user={user} onNavigate={close} onLogout={() => setConfirmOpen(true)} />
          ) : (
            <Link href="/login" className={blackPill}>
              로그인
            </Link>
          )}
          <Link
            href={MODEL_LESSON}
            className="whitespace-nowrap rounded-md bg-coral px-5 py-[11px] text-[15px] font-bold text-on-dark transition-transform duration-100 hover:bg-coral-active active:scale-95"
          >
            학습하기
          </Link>
        </div>

        {/* mobile: hamburger on the far right */}
        <button
          type="button"
          onClick={() => setOpen((o) => !o)}
          aria-label="메뉴"
          aria-expanded={open}
          className="ml-auto flex h-11 w-11 items-center justify-center rounded-md text-ink-nav transition-transform duration-100 active:scale-95 md:hidden"
        >
          <svg width="22" height="22" viewBox="0 0 22 22" fill="none" aria-hidden>
            {open ? (
              <path
                d="M4 4L18 18M18 4L4 18"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
              />
            ) : (
              <path
                d="M3 5.5H19M3 11H19M3 16.5H19"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
              />
            )}
          </svg>
        </button>
      </nav>

      {open && (
        <div className="absolute inset-x-0 top-full border-b border-border-nav bg-canvas md:hidden">
          <div className="mx-auto flex max-w-[1200px] flex-col px-4 py-3 sm:px-6">
            {ITEMS.map((it) => {
              const active = it.match(pathname);
              return (
                <Link
                  key={it.label}
                  href={it.href}
                  onClick={close}
                  className={`border-b border-border-soft py-3.5 text-[16px] font-medium ${
                    active ? "text-primary" : "text-ink-nav"
                  }`}
                >
                  {it.label}
                </Link>
              );
            })}
            {IS_API && user && (
              <>
                <div className="border-b border-border-soft py-3.5">
                  <div className="text-[14px] font-semibold text-ink-nav">{user.name}</div>
                  <div className="text-[12px] font-medium text-faint">{user.email}</div>
                </div>
                <Link
                  href="/me"
                  onClick={close}
                  className="flex items-center gap-2.5 border-b border-border-soft py-3.5 text-[15px] font-medium text-ink-nav"
                >
                  <GearIcon />계정 설정
                </Link>
                <Link
                  href="/curriculum"
                  onClick={close}
                  className="flex items-center gap-2.5 border-b border-border-soft py-3.5 text-[15px] font-medium text-ink-nav"
                >
                  <ProgressIcon />내 학습 진도
                </Link>
                {ADMIN_ROLES.has(user.role) && (
                  <Link
                    href="/admin"
                    onClick={close}
                    className="flex items-center gap-2.5 border-b border-border-soft py-3.5 text-[15px] font-medium text-ink-nav"
                  >
                    <ConsoleIcon />관리 콘솔
                  </Link>
                )}
              </>
            )}
            <div className="flex gap-2.5 pb-2 pt-4">
              {!IS_API ? (
                <Link
                  href="/me"
                  onClick={close}
                  className="flex-1 rounded-md bg-black py-[11px] text-center text-[15px] font-bold text-on-dark transition-transform duration-100 active:scale-95"
                >
                  내 정보
                </Link>
              ) : user ? (
                <button
                  type="button"
                  onClick={handleLogout}
                  className="flex-1 rounded-md bg-black py-[11px] text-center text-[15px] font-bold text-on-dark transition-transform duration-100 active:scale-95"
                >
                  로그아웃
                </button>
              ) : (
                <Link
                  href="/login"
                  onClick={close}
                  className="flex-1 rounded-md bg-black py-[11px] text-center text-[15px] font-bold text-on-dark transition-transform duration-100 active:scale-95"
                >
                  로그인
                </Link>
              )}
              <Link
                href={MODEL_LESSON}
                onClick={close}
                className="flex-1 rounded-md bg-coral py-[11px] text-center text-[15px] font-bold text-on-dark transition-transform duration-100 hover:bg-coral-active active:scale-95"
              >
                학습하기
              </Link>
            </div>
          </div>
        </div>
      )}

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
    </header>
  );
}

"use client";

import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Logo } from "@/components/site/Logo";
import { DATA_SOURCE } from "@/lib/config";
import { AUTH_EVENT, getStoredUser, logout, type StoredUser } from "@/lib/auth";
import { ConfirmDialog } from "@/components/ui/ConfirmDialog";
import { getProgress } from "@/lib/api";
import { LEARN_FALLBACK_HREF, resumeHrefFrom } from "@/lib/resume";
import { MVP_PRICING_ENABLED } from "@/lib/mvp-scope";
import { ACTIVITY_TAB_HREF } from "@/components/account/AccountV2";

type NavItem = { label: string; href: string; match: (p: string) => boolean };

/** 비로그인에도 보이는 항목 — [학습하기]는 로그인 후에만 끼워 넣는다. */
const PUBLIC_ITEMS: NavItem[] = [
  { label: "홈", href: "/", match: (p) => p === "/" },
  { label: "커리큘럼", href: "/curriculum", match: (p) => p.startsWith("/curriculum") },
  // 가격은 MVP에서 생략 — 라우트 자체가 홈으로 리다이렉트된다(lib/mvp-scope.ts).
  ...(MVP_PRICING_ENABLED
    ? [{ label: "가격", href: "/pricing", match: (p: string) => p.startsWith("/pricing") }]
    : []),
  { label: "Tech 뉴스", href: "/news", match: (p) => p.startsWith("/news") },
  { label: "Paper 경향", href: "/papers", match: (p) => p.startsWith("/papers") },
];

/** [학습하기]가 들어갈 자리 — 커리큘럼 바로 뒤(학습 흐름 순서). */
const LEARN_AT = 2;

const ADMIN_ROLES = new Set(["instructor", "org_admin", "super_admin"]);
const IS_API = DATA_SOURCE === "api";

/* ---- 내 정보 드롭다운 아이콘 (작은 인라인 SVG, 토큰 색상 상속) ---- */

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

/** 시안의 로그인 상태 표시 — 이니셜 아바타 칩(26px, 옅은 블루) + 이름. */
function AvatarChip({ name }: { name: string }) {
  return (
    <span className="flex items-center gap-2">
      <span className="inline-flex h-[26px] w-[26px] items-center justify-center rounded-full bg-tag-blue-bg text-[12px] font-bold text-tag-blue-text">
        {name.charAt(0) || "학"}
      </span>
      <span className="text-[14px] font-medium text-muted">{name}</span>
    </span>
  );
}

/** 로그인 후 "내 정보" 드롭다운 — 트리거는 시안의 아바타 칩+이름, 항목은 서비스 제공분만. */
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
    "group flex w-full items-center gap-2.5 rounded-[4px] px-2.5 py-2 text-left text-[14px] font-medium text-ink transition-colors hover:bg-surface-muted";
  const iconCls = "flex shrink-0 items-center text-muted transition-colors group-hover:text-ink";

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
        className="flex items-center rounded-md transition-transform duration-100 active:scale-[0.97]"
      >
        <AvatarChip name={user.name} />
      </button>

      {open && (
        <div
          role="menu"
          className="absolute right-0 top-[calc(100%+10px)] w-[264px] rounded-[6px] border border-hairline bg-canvas p-1.5 shadow-why"
        >
          {/* 사용자 정보 — 아바타 + 이름/이메일 (Notion식 계정 헤더) */}
          <div className="flex items-center gap-3 px-2.5 pb-3 pt-2.5">
            <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-tag-blue-bg text-[15px] font-bold text-tag-blue-text">
              {user.name.charAt(0) || "학"}
            </span>
            <div className="min-w-0">
              <div className="truncate text-[14px] font-semibold leading-tight text-ink">
                {user.name}
              </div>
              <div className="mt-0.5 truncate text-[12px] leading-tight text-muted">
                {user.email}
              </div>
            </div>
          </div>

          <div className="mx-2.5 border-t border-hairline" />

          <div className="py-1.5">
            <Link href="/me" role="menuitem" className={itemCls} onClick={() => closeAnd()}>
              <span className={iconCls}><GearIcon /></span>계정 설정
            </Link>
            <Link href={ACTIVITY_TAB_HREF} role="menuitem" className={itemCls} onClick={() => closeAnd()}>
              <span className={iconCls}><ProgressIcon /></span>내 학습 진도
            </Link>
            {ADMIN_ROLES.has(user.role) && (
              <Link href="/admin" role="menuitem" className={itemCls} onClick={() => closeAnd()}>
                <span className={iconCls}><ConsoleIcon /></span>관리 콘솔
              </Link>
            )}
            <Link href="/" role="menuitem" className={itemCls} onClick={() => closeAnd()}>
              <span className={iconCls}><HomeIcon /></span>홈페이지로 가기
            </Link>
          </div>

          <div className="mx-2.5 border-t border-hairline" />

          <div className="pt-1.5">
            <button
              type="button"
              role="menuitem"
              onClick={() => closeAnd(onLogout)}
              className="group flex w-full items-center gap-2.5 rounded-[4px] px-2.5 py-2 text-left text-[14px] font-medium text-ink transition-colors hover:bg-[#FCF3F3] hover:text-[#D64545]"
            >
              <span className="flex shrink-0 items-center text-muted transition-colors group-hover:text-[#D64545]">
                <LogoutIcon />
              </span>
              로그아웃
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

  // 마지막에 학습하던 곳 — [학습하기]·[이어서 학습]의 목적지(사용자 확정 2026-08-05).
  // 진도를 아직 못 읽었거나 이력이 없으면 커리큘럼으로 보낸다. 로그아웃 시 비운다.
  const [resumeHref, setResumeHref] = useState<string | null>(null);
  useEffect(() => {
    if (!user) {
      setResumeHref(null);
      return;
    }
    let alive = true;
    void getProgress().then((p) => {
      if (alive) setResumeHref(resumeHrefFrom(p));
    });
    return () => {
      alive = false;
    };
  }, [user]);

  const learnHref = resumeHref ?? LEARN_FALLBACK_HREF;

  // [학습하기]는 로그인 상태에서만 노출한다 — 비로그인에게는 진단이 먼저다.
  const items: NavItem[] =
    IS_API && user
      ? [
          ...PUBLIC_ITEMS.slice(0, LEARN_AT),
          {
            label: "학습하기",
            href: learnHref,
            match: (p: string) => p.startsWith("/lessons"),
          },
          ...PUBLIC_ITEMS.slice(LEARN_AT),
        ]
      : PUBLIC_ITEMS;

  function handleLogout() {
    close();
    setConfirmOpen(true);
  }

  // 마케팅 CTA(디자인 v3) — 비로그인: 코랄 "무료 실력 진단"(→/diagnosis, 홈 포함 전 페이지 동일).
  // 로그인(api 모드): 기존 "이어서 학습"(→학습) 유지.
  const cta =
    IS_API && user
      ? { label: "이어서 학습", href: learnHref }
      : { label: "무료 실력 진단", href: "/diagnosis" };

  const linkCls = (active: boolean) =>
    `whitespace-nowrap text-[14px] transition-colors hover:text-coral ${
      active ? "text-muted" : "text-ink"
    }`;
  const ctaCls =
    "whitespace-nowrap rounded-[4px] bg-coral px-4 py-[9px] text-[14px] font-medium leading-none text-on-dark transition-colors hover:bg-coral-active";

  return (
    <header className="chrome-enter sticky top-0 z-50 bg-canvas">
      <nav className="mx-auto flex max-w-[1200px] items-center gap-6 px-4 py-3 sm:px-6 md:gap-8 md:py-3.5">
        <Link
          href="/"
          onClick={close}
          className="shrink-0 transition-transform duration-100 active:scale-[0.97]"
        >
          <Logo />
        </Link>

        {/* 시안: 링크는 로고 옆 좌측 정렬, 현재 페이지 = muted */}
        <div className="hidden min-w-0 items-center gap-6 md:flex">
          {items.map((it) => (
            <Link key={it.label} href={it.href} className={linkCls(it.match(pathname))}>
              {it.label}
            </Link>
          ))}
        </div>

        <div className="ml-auto hidden shrink-0 items-center gap-[18px] md:flex">
          {!IS_API ? (
            <Link href="/me" className="text-[14px] text-ink transition-colors hover:text-coral">
              내 정보
            </Link>
          ) : user ? (
            <AccountMenu user={user} onNavigate={close} onLogout={() => setConfirmOpen(true)} />
          ) : (
            <Link href="/login" className="text-[14px] text-ink transition-colors hover:text-coral">
              로그인
            </Link>
          )}
          <Link href={cta.href} className={ctaCls}>
            {cta.label}
          </Link>
        </div>

        {/* mobile: hamburger on the far right */}
        <button
          type="button"
          onClick={() => setOpen((o) => !o)}
          aria-label="메뉴"
          aria-expanded={open}
          className="ml-auto flex h-10 w-10 items-center justify-center rounded-md text-ink transition-transform duration-100 active:scale-95 md:hidden"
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
        <div className="absolute inset-x-0 top-full border-b border-hairline bg-canvas md:hidden">
          <div className="mx-auto flex max-w-[1200px] flex-col px-4 py-3 sm:px-6">
            {items.map((it) => {
              const active = it.match(pathname);
              return (
                <Link
                  key={it.label}
                  href={it.href}
                  onClick={close}
                  className={`border-b border-border-soft py-3.5 text-[15px] font-medium ${
                    active ? "text-muted" : "text-ink"
                  }`}
                >
                  {it.label}
                </Link>
              );
            })}
            {IS_API && user && (
              <>
                <div className="border-b border-border-soft py-3.5">
                  <AvatarChip name={user.name} />
                  <div className="mt-1 text-[12px] font-medium text-faint">{user.email}</div>
                </div>
                <Link
                  href="/me"
                  onClick={close}
                  className="flex items-center gap-2.5 border-b border-border-soft py-3.5 text-[14px] font-medium text-ink"
                >
                  <GearIcon />계정 설정
                </Link>
                <Link
                  href={ACTIVITY_TAB_HREF}
                  onClick={close}
                  className="flex items-center gap-2.5 border-b border-border-soft py-3.5 text-[14px] font-medium text-ink"
                >
                  <ProgressIcon />내 학습 진도
                </Link>
                {ADMIN_ROLES.has(user.role) && (
                  <Link
                    href="/admin"
                    onClick={close}
                    className="flex items-center gap-2.5 border-b border-border-soft py-3.5 text-[14px] font-medium text-ink"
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
                  className="flex-1 rounded-[4px] border border-border-input py-[11px] text-center text-[14px] font-medium text-ink transition-colors hover:bg-surface-muted"
                >
                  내 정보
                </Link>
              ) : user ? (
                <button
                  type="button"
                  onClick={handleLogout}
                  className="flex-1 rounded-[4px] border border-border-input py-[11px] text-center text-[14px] font-medium text-ink transition-colors hover:bg-surface-muted"
                >
                  로그아웃
                </button>
              ) : (
                <Link
                  href="/login"
                  onClick={close}
                  className="flex-1 rounded-[4px] border border-border-input py-[11px] text-center text-[14px] font-medium text-ink transition-colors hover:bg-surface-muted"
                >
                  로그인
                </Link>
              )}
              <Link
                href={cta.href}
                onClick={close}
                className="flex-1 rounded-[4px] bg-coral py-[11px] text-center text-[14px] font-medium text-on-dark transition-colors hover:bg-coral-active"
              >
                {cta.label}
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

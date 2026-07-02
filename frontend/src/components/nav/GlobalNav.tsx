"use client";

import { useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Logo } from "@/components/site/Logo";

const MODEL_LESSON = "/lessons/cv.image-classifier-cnn";

const ITEMS: { label: string; href: string; match: (p: string) => boolean }[] = [
  { label: "홈", href: "/", match: (p) => p === "/" },
  { label: "커리큘럼", href: "/curriculum", match: (p) => p.startsWith("/curriculum") },
  { label: "학습하기", href: MODEL_LESSON, match: (p) => p.startsWith("/lessons") },
  { label: "뉴스", href: "/news", match: (p) => p.startsWith("/news") },
];

/* Below md the bar collapses to logo + hamburger; links and actions move
   into a frosted dropdown panel under the header. */

export function GlobalNav() {
  const pathname = usePathname() ?? "/";
  const [open, setOpen] = useState(false);
  const close = () => setOpen(false);

  return (
    <header className="frosted sticky top-0 z-50 border-b border-border-nav">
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
          <Link
            href="/me"
            className="rounded-md bg-black px-5 py-[11px] text-[15px] font-bold text-on-dark transition-transform duration-100 active:scale-95"
          >
            내 정보
          </Link>
          <Link
            href={MODEL_LESSON}
            className="whitespace-nowrap rounded-md bg-primary px-5 py-[11px] text-[15px] font-bold text-on-dark transition-transform duration-100 active:scale-95"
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
            <div className="flex gap-2.5 pb-2 pt-4">
              <Link
                href="/me"
                onClick={close}
                className="flex-1 rounded-md bg-black py-[11px] text-center text-[15px] font-bold text-on-dark transition-transform duration-100 active:scale-95"
              >
                내 정보
              </Link>
              <Link
                href={MODEL_LESSON}
                onClick={close}
                className="flex-1 rounded-md bg-primary py-[11px] text-center text-[15px] font-bold text-on-dark transition-transform duration-100 active:scale-95"
              >
                학습하기
              </Link>
            </div>
          </div>
        </div>
      )}
    </header>
  );
}

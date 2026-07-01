"use client";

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

export function GlobalNav() {
  const pathname = usePathname() ?? "/";

  return (
    <header className="frosted sticky top-0 z-50 border-b border-border-nav">
      <nav className="mx-auto flex h-[72px] max-w-[1200px] items-center gap-6 px-6">
        <Link
          href="/"
          className="transition-transform duration-100 active:scale-[0.97]"
        >
          <Logo />
        </Link>

        <div className="flex flex-1 items-center justify-center gap-[26px]">
          {ITEMS.map((it) => {
            const active = it.match(pathname);
            return (
              <Link
                key={it.label}
                href={it.href}
                className={`py-1 text-[15px] font-medium transition-transform duration-100 active:scale-[0.96] ${
                  active ? "text-primary" : "text-ink-nav"
                }`}
              >
                {it.label}
              </Link>
            );
          })}
        </div>

        <div className="flex items-center gap-2.5">
          <Link
            href="/me"
            className="rounded-md bg-black px-5 py-[11px] text-[15px] font-bold text-on-dark transition-transform duration-100 active:scale-95"
          >
            내 정보
          </Link>
          <Link
            href={MODEL_LESSON}
            className="rounded-md bg-primary px-5 py-[11px] text-[15px] font-bold text-on-dark transition-transform duration-100 active:scale-95"
          >
            학습하기
          </Link>
        </div>
      </nav>
    </header>
  );
}

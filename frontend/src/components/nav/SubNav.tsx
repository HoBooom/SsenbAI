"use client";

import { usePathname } from "next/navigation";

const LABELS: { match: (p: string) => boolean; label: string }[] = [
  { match: (p) => p.startsWith("/curriculum"), label: "커리큘럼" },
  { match: (p) => p.startsWith("/news"), label: "AI 뉴스" },
];

/** Frosted sub-nav bar — shows only on curriculum & news (comp behavior). */
export function SubNav() {
  const pathname = usePathname() ?? "/";
  const entry = LABELS.find((l) => l.match(pathname));
  if (!entry) return null;

  return (
    <div className="frosted-sub sticky top-[72px] z-40 border-b border-border-nav">
      <div className="mx-auto flex h-[52px] max-w-[1200px] items-center px-6">
        <span className="font-heading text-[19px] text-ink">{entry.label}</span>
      </div>
    </div>
  );
}

"use client";

import { useState } from "react";
import Link from "next/link";
import type { NewsCategory, NewsItem } from "@/lib/types";

type Filter = "all" | NewsCategory;

const FILTERS: { id: Filter; label: string }[] = [
  { id: "all", label: "전체" },
  { id: "research", label: "연구" },
  { id: "industry", label: "산업" },
  { id: "policy", label: "정책" },
  { id: "oss", label: "오픈소스" },
];

const CAT_LABEL: Record<NewsCategory, string> = {
  research: "연구",
  industry: "산업",
  policy: "정책",
  oss: "오픈소스",
};

export function NewsGrid({ items }: { items: NewsItem[] }) {
  const [cat, setCat] = useState<Filter>("all");
  const visible = cat === "all" ? items : items.filter((n) => n.category === cat);

  return (
    <div>
      <div className="mt-6 flex flex-wrap gap-2.5">
        {FILTERS.map((f) => {
          const on = f.id === cat;
          return (
            <button
              key={f.id}
              onClick={() => setCat(f.id)}
              className={`rounded-pill border px-4 py-[7px] text-[14px] transition-transform duration-100 active:scale-95 ${
                on
                  ? "border-primary bg-primary text-on-dark"
                  : "border-border-chip bg-canvas text-strong"
              }`}
            >
              {f.label}
            </button>
          );
        })}
      </div>

      {visible.length === 0 ? (
        <p className="mt-10 text-[14px] text-faint">해당 분류의 뉴스가 없습니다.</p>
      ) : (
        <div className="mt-[30px] grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {visible.map((n) => (
            <NewsCard key={n.id} item={n} />
          ))}
        </div>
      )}
    </div>
  );
}

function NewsCard({ item }: { item: NewsItem }) {
  const href = item.related_lesson ? `/lessons/${item.related_lesson}` : "/curriculum";
  const label = item.related_lesson ? "관련 레슨 →" : "자세히 →";

  return (
    <article className="flex flex-col rounded-lg border border-hairline bg-canvas p-[22px]">
      <div className="flex items-center gap-2">
        <span className="text-[11px] font-semibold text-primary">
          {CAT_LABEL[item.category]}
        </span>
        <span className="text-[11px] text-faint">· {item.level}</span>
      </div>
      <h3 className="mt-2.5 text-[18px] font-semibold leading-tight tracking-[-0.3px] text-ink">
        {item.title}
      </h3>
      <p className="mt-2 flex-1 text-[14px] leading-normal text-secondary">
        {item.summary}
      </p>
      <div className="mt-4 flex items-center justify-between border-t border-divider pt-3">
        <span className="text-[12px] text-faint">
          {item.source} · {item.date}
        </span>
        <Link href={href} className="text-[13px] text-primary">
          {label}
        </Link>
      </div>
    </article>
  );
}

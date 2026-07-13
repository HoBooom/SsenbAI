"use client";

/**
 * Tech 뉴스 (Claude Design "News.dc.html" 충실 구현, 2026-07-11).
 * 헤더 + 카테고리 필터 탭 → 2단 grid(4.5fr/5.5fr):
 *   좌 = 기간 세그먼트 컨트롤 + 헤어라인 뉴스 리스트(행 클릭 시 선택)
 *   우 = sticky 상시 열람 패널(선택 뉴스를 카드뉴스로 표시)
 * Paper & Ink 규범. 실데이터(getNews → NewsItem)만 사용 — body 없으면 summary, period 없으면 최신순 전체.
 */
import { useMemo, useState } from "react";
import type { NewsCategory, NewsItem } from "@/lib/types";

/* ── 칩 색상표(시안 스펙) ── */
const CATS: Record<NewsCategory, { label: string; bg: string; fg: string }> = {
  research: { label: "연구", bg: "#EAE4F2", fg: "#6940A5" },
  industry: { label: "산업", bg: "#DDEBF1", fg: "#0B6E99" },
  oss: { label: "오픈소스", bg: "#DDEDEA", fg: "#0F7B6C" },
  policy: { label: "정책", bg: "#EBECED", fg: "#64645F" },
};
const LEVELS: Record<string, { bg: string; fg: string }> = {
  입문: { bg: "#DDEDEA", fg: "#0F7B6C" },
  중급: { bg: "#FBF3DB", fg: "#DFAB01" },
  심화: { bg: "#FBE4E4", fg: "#E03E3E" },
};

type CatFilter = "all" | NewsCategory;
const CAT_TABS: { id: CatFilter; label: string }[] = [
  { id: "all", label: "전체" },
  { id: "research", label: "연구" },
  { id: "industry", label: "산업" },
  { id: "oss", label: "오픈소스" },
  { id: "policy", label: "정책" },
];

type Period = "week" | "month" | "year";
const PERIODS: { id: Period; label: string }[] = [
  { id: "week", label: "이번 주 주요 뉴스" },
  { id: "month", label: "이번 달 주요 뉴스" },
  { id: "year", label: "올해 주요 뉴스" },
];

function Chip({ bg, fg, children }: { bg: string; fg: string; children: React.ReactNode }) {
  return (
    <span
      className="inline-block rounded-[3px] px-1.5 py-0.5 text-[12px] font-medium leading-[1.2]"
      style={{ background: bg, color: fg }}
    >
      {children}
    </span>
  );
}

function CatChip({ category }: { category: NewsCategory }) {
  const c = CATS[category];
  return (
    <Chip bg={c.bg} fg={c.fg}>
      {c.label}
    </Chip>
  );
}

function LevelChip({ level }: { level: string }) {
  const l = LEVELS[level] ?? { bg: "#EBECED", fg: "#64645F" };
  return (
    <Chip bg={l.bg} fg={l.fg}>
      {level}
    </Chip>
  );
}

/* ── 우: 상시 열람 패널 ── */
function ReadingPanel({ item }: { item: NewsItem | null }) {
  if (!item) {
    return (
      <div className="rounded-[8px] border border-hairline bg-canvas px-7 py-[26px]">
        <p className="text-[14px] text-muted">읽을 뉴스를 선택하세요.</p>
      </div>
    );
  }
  // 실데이터에 body 문단이 없으므로 summary를 문단으로 사용.
  const paragraphs = [item.summary];

  return (
    <div className="rounded-[8px] border border-hairline bg-canvas px-7 py-[26px]">
      <div className="mb-3.5 flex flex-wrap items-center gap-1.5">
        <CatChip category={item.category} />
        <LevelChip level={item.level} />
        <Chip bg="#EBECED" fg="#64645F">
          SsenbAI 재구성
        </Chip>
      </div>
      <h2 className="mb-2 text-[22px] font-bold leading-[1.3] tracking-[-0.15px] text-ink">
        {item.title}
      </h2>
      <p className="text-[13px]" style={{ color: "#9B9A97" }}>
        {item.source} · {item.date} · SsenbAI 에디터가 다시 썼습니다
      </p>

      <div className="mt-4 flex flex-col gap-3 border-t border-hairline pt-4">
        {paragraphs.map((p, i) => (
          <p key={i} className="text-[14.5px] leading-[1.65] text-ink">
            {p}
          </p>
        ))}
      </div>

      <p className="mt-4 text-[12px] leading-[1.5]" style={{ color: "#C4C3C0" }}>
        이 카드뉴스는 공개 소식을 SsenbAI가 학습 관점으로 재구성한 자체 콘텐츠로, 원문 저작물을
        포함하지 않습니다.
      </p>
    </div>
  );
}

/* ── 좌: 뉴스 리스트 행 ── */
function NewsRow({
  item,
  no,
  selected,
  isLast,
  onSelect,
}: {
  item: NewsItem;
  no: number;
  selected: boolean;
  isLast: boolean;
  onSelect: () => void;
}) {
  return (
    <button
      type="button"
      onClick={onSelect}
      className="flex w-full cursor-pointer gap-3 border-none px-[18px] py-4 text-left"
      style={{
        background: selected ? "#F7F6F3" : "#FFFFFF",
        borderBottom: isLast ? "none" : "1px solid #E9E9E7",
      }}
    >
      <span
        className="w-[22px] shrink-0 pt-[2px] text-[13px] font-semibold"
        style={{ color: "#C4C3C0" }}
      >
        {no}
      </span>
      <span className="min-w-0 flex-1">
        <span className="block">
          <span className="text-[15px] font-semibold leading-[1.4] text-ink">{item.title}</span>{" "}
          <span className="text-[12px] font-normal" style={{ color: "#9B9A97" }}>
            {item.source}
          </span>
        </span>
        <span className="mt-[3px] block text-[13.5px] leading-[1.5]" style={{ color: "#787774" }}>
          {item.summary}
        </span>
        <span className="mt-2 flex flex-wrap items-center gap-1.5">
          <CatChip category={item.category} />
          <LevelChip level={item.level} />
          <span className="text-[12px]" style={{ color: "#9B9A97" }}>
            {item.date}
          </span>
        </span>
      </span>
    </button>
  );
}

export function NewsV2({ items }: { items: NewsItem[] }) {
  const [filter, setFilter] = useState<CatFilter>("all");
  const [period, setPeriod] = useState<Period>("week");
  const [selectedId, setSelectedId] = useState<string | null>(items[0]?.id ?? null);

  // 카테고리 + 기간(현재 데이터에 period 없음 → 최신순 전체) 큐레이션.
  const visible = useMemo(() => {
    const byCat = filter === "all" ? items : items.filter((n) => n.category === filter);
    return byCat;
  }, [items, filter, period]);

  const selected = visible.find((n) => n.id === selectedId) ?? null;

  // 필터/기간 전환 시 선택이 목록에 없으면 첫 항목으로.
  function pickFirstOf(list: NewsItem[]) {
    setSelectedId(list[0]?.id ?? null);
  }
  function changeFilter(id: CatFilter) {
    setFilter(id);
    const next = id === "all" ? items : items.filter((n) => n.category === id);
    if (!next.some((n) => n.id === selectedId)) pickFirstOf(next);
  }
  function changePeriod(id: Period) {
    setPeriod(id);
    if (!visible.some((n) => n.id === selectedId)) pickFirstOf(visible);
  }

  return (
    <div className="min-h-screen bg-canvas">
      {/* 헤더 */}
      <div className="mx-auto max-w-[1200px] px-6 pt-12">
        <div className="flex flex-wrap items-center gap-3">
          <h1 className="m-0 font-heading text-[44px] font-bold leading-[1.08] tracking-[-0.875px] text-ink">
            Tech 뉴스
          </h1>
          <span
            className="inline-block rounded-[3px] px-2 py-0.5 text-[12px] font-medium leading-[1.2]"
            style={{ background: "#DDEDEA", color: "#0F7B6C" }}
          >
            매주 화 · 금 업데이트
          </span>
        </div>
        <p className="mt-3 max-w-[640px] text-[16px] leading-[1.55]" style={{ color: "#787774" }}>
          AI·테크 소식을 SsenbAI가 자체 카드뉴스로 재구성해 공부거리로 연결합니다. 원문 저작물을
          옮기지 않고 핵심만 새로 씁니다.
        </p>

        {/* 카테고리 필터 탭 */}
        <div
          className="mt-6 flex flex-wrap gap-1.5"
          style={{ borderBottom: "1px solid #E9E9E7", paddingBottom: "18px" }}
        >
          {CAT_TABS.map((t) => {
            const on = t.id === filter;
            return (
              <button
                key={t.id}
                type="button"
                onClick={() => changeFilter(t.id)}
                className="cursor-pointer rounded-[4px] px-3.5 py-[7px] text-[13px] font-medium leading-none"
                style={{
                  border: on ? "1px solid #37352F" : "1px solid #D3D1CB",
                  background: on ? "#37352F" : "#FFFFFF",
                  color: on ? "#FFFFFF" : "#37352F",
                }}
              >
                {t.label}
              </button>
            );
          })}
        </div>
      </div>

      {/* 본문: 좌 리스트 + 우 상시 열람 */}
      <div className="mx-auto grid max-w-[1200px] grid-cols-1 items-start gap-8 px-6 pb-24 pt-6 lg:grid-cols-[4.5fr_5.5fr]">
        {/* 좌 */}
        <div className="min-w-0">
          {/* 기간 세그먼트 컨트롤 */}
          <div
            className="mb-3 inline-flex gap-[3px] rounded-[4px] p-[3px]"
            style={{ background: "#F7F6F3", border: "1px solid #E9E9E7" }}
          >
            {PERIODS.map((p) => {
              const on = p.id === period;
              return (
                <button
                  key={p.id}
                  type="button"
                  onClick={() => changePeriod(p.id)}
                  className="cursor-pointer rounded-[3px] border-none px-3 py-[7px] text-[12.5px] leading-none"
                  style={
                    on
                      ? {
                          fontWeight: 700,
                          color: "#37352F",
                          background: "#FFFFFF",
                          boxShadow:
                            "rgba(15,15,15,0.06) 0 0 0 1px, rgba(15,15,15,0.06) 0 2px 4px",
                        }
                      : { fontWeight: 600, color: "#787774", background: "transparent" }
                  }
                >
                  {p.label}
                </button>
              );
            })}
          </div>

          {/* 뉴스 리스트 */}
          <div className="overflow-hidden rounded-[8px]" style={{ border: "1px solid #E9E9E7" }}>
            {visible.length === 0 ? (
              <p className="px-[18px] py-5 text-[14px]" style={{ color: "#9B9A97" }}>
                이 조건에 해당하는 주요 뉴스가 없습니다.
              </p>
            ) : (
              visible.map((n, i) => (
                <NewsRow
                  key={n.id}
                  item={n}
                  no={i + 1}
                  selected={n.id === selectedId}
                  isLast={i === visible.length - 1}
                  onSelect={() => setSelectedId(n.id)}
                />
              ))
            )}
          </div>
        </div>

        {/* 우: sticky 상시 열람 */}
        <div className="lg:sticky lg:top-[81px]">
          <ReadingPanel item={selected} />
        </div>
      </div>
    </div>
  );
}

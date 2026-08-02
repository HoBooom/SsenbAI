"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import type { PaperTrendResponse } from "@/lib/types";
import { PaperPeriodControls } from "./PaperPeriodControls";
import { PaperListRow, PaperReadingPanel, formatKoreanDate } from "./PaperCard";

function periodTitle(data: PaperTrendResponse): string {
  if (data.period === "week") {
    const match = /^(\d{4})-W(\d{2})$/.exec(data.period_key);
    return `${match?.[1] ?? ""}년 ${Number(match?.[2] ?? 0)}주차 선정 논문`;
  }
  if (data.period === "month") {
    const match = /^(\d{4})-(\d{2})$/.exec(data.period_key);
    return `${match?.[1] ?? ""}년 ${Number(match?.[2] ?? 0)}월 주요 논문`;
  }
  return `${data.period_key}년 주요 논문`;
}

function periodDescription(data: PaperTrendResponse): string {
  if (data.period === "week") {
    return `${formatKoreanDate(data.range.start)}부터 ${formatKoreanDate(data.range.end)}까지 발행된 논문 중 다섯 편을 골랐습니다.`;
  }
  const asOf = data.ranking_as_of ? `${formatKoreanDate(data.ranking_as_of)}에 정리` : "";
  return `주간에 선정된 논문을 이 기간에 맞춰 한곳에 모았습니다. ${asOf}`.trim();
}

function pageHref(data: PaperTrendResponse, page: number): string {
  const params = new URLSearchParams({ period: data.period, page: String(page) });
  if (data.period === "week") {
    const match = /^(\d{4})-W(\d{2})$/.exec(data.period_key);
    if (match) {
      params.set("year", match[1]);
      params.set("week", String(Number(match[2])));
    }
  } else if (data.period === "month") {
    const match = /^(\d{4})-(\d{2})$/.exec(data.period_key);
    if (match) {
      params.set("year", match[1]);
      params.set("month", String(Number(match[2])));
    }
  } else {
    params.set("year", data.period_key);
  }
  if (data.ranking_version !== null) {
    params.set("ranking_version", String(data.ranking_version));
  }
  return `/papers?${params.toString()}`;
}

function Pagination({ data }: { data: PaperTrendResponse }) {
  if (data.period === "week") return null;
  const totalPages = Math.max(1, Math.ceil(data.total / data.page_size));
  if (totalPages <= 1) return null;
  const pages = [...new Set([1, totalPages, data.page - 1, data.page, data.page + 1])]
    .filter((page) => page >= 1 && page <= totalPages)
    .sort((a, b) => a - b);

  return (
    <nav aria-label="논문 목록 페이지" className="mt-5 flex flex-wrap items-center justify-center gap-1.5">
      {data.page > 1 && (
        <Link
          href={pageHref(data, data.page - 1)}
          className="inline-flex min-h-11 items-center justify-center rounded-[4px] border border-border-input bg-canvas px-3 text-[13px] font-medium text-ink focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
        >
          ← 이전
        </Link>
      )}
      {pages.map((page, index) => {
        const previous = pages[index - 1];
        return (
          <span key={page} className="contents">
            {previous !== undefined && page - previous > 1 && (
              <span aria-hidden className="px-1 text-faint">…</span>
            )}
            {page === data.page ? (
              <span
                aria-current="page"
                className="inline-flex h-11 min-w-11 items-center justify-center rounded-[4px] bg-ink-solid px-3 text-[13px] font-semibold text-on-dark"
              >
                {page}
              </span>
            ) : (
              <Link
                href={pageHref(data, page)}
                aria-label={`${page}페이지로 이동`}
                className="inline-flex h-11 min-w-11 items-center justify-center rounded-[4px] border border-border-input bg-canvas px-3 text-[13px] font-medium text-ink focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
              >
                {page}
              </Link>
            )}
          </span>
        );
      })}
      {data.page < totalPages && (
        <Link
          href={pageHref(data, data.page + 1)}
          className="inline-flex min-h-11 items-center justify-center rounded-[4px] border border-border-input bg-canvas px-3 text-[13px] font-medium text-ink focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
        >
          다음 →
        </Link>
      )}
    </nav>
  );
}

function EmptyPapers() {
  return (
    <div className="rounded-[8px] border border-hairline bg-surface-muted px-6 py-12 text-center">
      <h3 className="text-[20px] font-semibold text-ink">이 기간에 선정된 논문이 없습니다</h3>
      <p className="mx-auto mt-2 max-w-[520px] text-[14px] leading-[1.6] text-secondary">
        다른 기간을 선택하거나 가장 최근에 발행된 주간 다섯 편을 확인해 주세요.
      </p>
      <Link
        href="/papers"
        className="mt-5 inline-flex min-h-11 items-center justify-center rounded-[4px] bg-primary px-5 text-[14px] font-semibold text-on-dark focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
      >
        최신 주간 보기
      </Link>
    </div>
  );
}

const LEGAL_REFERENCE_LINKS = [
  {
    label: "저작권법 제28조(인용)",
    href: "https://law.go.kr/lsLinkCommonInfo.do?chrClsCd=010202&lsJoLnkSeq=1025517657",
  },
  {
    label: "저작권법 제35조의5(공정 이용)",
    href: "https://law.go.kr/lsLinkCommonInfo.do?lsJoLnkSeq=1020155981",
  },
  {
    label: "저작권법 제37조(출처 명시)",
    href: "https://law.go.kr/lsLinkCommonInfo.do?chrClsCd=010202&lsJoLnkSeq=1033063901",
  },
  {
    label: "Crossref 메타데이터 이용 정책",
    href: "https://www.crossref.org/documentation/retrieve-metadata/",
  },
  {
    label: "OpenAlex 데이터 라이선스(CC0)",
    href: "https://developers.openalex.org/",
  },
  {
    label: "arXiv 논문·메타데이터 라이선스",
    href: "https://info.arxiv.org/help/license/index.html",
  },
] as const;

function PaperCopyrightNotice() {
  return (
    <aside
      aria-labelledby="paper-copyright-title"
      className="mt-12 rounded-[8px] border border-hairline bg-surface-muted px-5 py-5 sm:px-6 sm:py-6"
    >
      <div className="flex flex-wrap items-center gap-2.5">
        <span className="rounded-[3px] bg-tag-green-bg px-2 py-1 text-[12px] font-semibold text-tag-green-text">
          원문 미게시
        </span>
        <h2 id="paper-copyright-title" className="text-[17px] font-semibold text-ink">
          출처와 저작권 안내
        </h2>
      </div>
      <p className="mt-2.5 max-w-[980px] text-[14px] leading-[1.7] text-secondary">
        SsenbAI는 논문을 대신 배포하는 서비스가 아닙니다. 이 페이지에는 논문을 찾고 이해하는 데 필요한
        서지정보·공식 링크와 SsenbAI가 새로 작성한 한국어 해설만 제공합니다.
      </p>
      <p className="mt-3 max-w-[1040px] border-t border-hairline pt-3 text-[13px] leading-[1.65] text-secondary">
        대한민국 저작권법은 공표된 저작물의 정당한 범위 내 인용, 공정 이용의 판단 요소, 출처 명시 원칙을
        규정합니다. Crossref는 서지 메타데이터와 저작권이 남는 초록을 구분하고, OpenAlex는 데이터셋을
        CC0로 제공합니다. arXiv도 메타데이터는 CC0이지만 논문별 재사용 조건은 저자가 선택한 라이선스를
        따르도록 안내합니다. SsenbAI는 이 기준보다 보수적으로 원문을 재게시하지 않는 방식을 적용합니다.
      </p>
      <div className="mt-2.5 flex flex-wrap gap-x-4 gap-y-1">
        {LEGAL_REFERENCE_LINKS.map((link) => (
          <a
            key={link.href}
            href={link.href}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex min-h-11 items-center text-[12px] font-medium text-app-accent underline decoration-app-accent/40 underline-offset-2 hover:decoration-app-accent focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-app-accent focus-visible:ring-offset-2"
          >
            {link.label} ↗
          </a>
        ))}
      </div>
    </aside>
  );
}

export function PaperTrends({
  data,
  latestWeek,
}: {
  data: PaperTrendResponse;
  latestWeek: PaperTrendResponse;
}) {
  const firstItemId = data.items[0]?.id ?? null;
  const [selectedId, setSelectedId] = useState<string | null>(firstItemId);

  useEffect(() => {
    setSelectedId(firstItemId);
  }, [data.period_key, data.page, data.ranking_version, firstItemId]);

  const selected = data.items.find((item) => item.id === selectedId) ?? data.items[0] ?? null;
  const isCollectionView = data.period !== "week";

  return (
    <div className="min-h-screen bg-canvas">
      <header className="mx-auto max-w-[1200px] px-6 pt-12">
        <div className="flex flex-wrap items-center gap-3">
          <h1 className="m-0 text-[44px] font-bold leading-[1.08] tracking-[-0.875px] text-ink">
            Paper 경향
          </h1>
          <span className="rounded-[3px] bg-tag-green-bg px-2 py-1 text-[12px] font-medium text-tag-green-text">
            매주 5편 업데이트
          </span>
        </div>
        <p className="mt-3 max-w-[720px] text-[16px] leading-[1.55] text-secondary">
          주요 AI 논문을 한글 제목과 구체적인 한국어 TL;DR로 정리합니다. 월간·연간에서는
          그동안 선정된 논문을 기간별로 모아볼 수 있습니다.
        </p>

        {data.content_status !== "published" && (
          <div
            role="status"
            className="mt-5 rounded-[6px] border border-hairline bg-surface-muted px-4 py-3 text-[13.5px] leading-[1.6] text-secondary"
          >
            <span className="rounded-[3px] bg-tag-yellow-bg px-1.5 py-0.5 text-[12px] font-semibold text-tag-yellow-text">
              검수 중
            </span>
            <span className="ml-2">
              사람 최종 검수 전 미리보기이며 선정 목록과 문구가 바뀔 수 있습니다.
            </span>
          </div>
        )}

        <PaperPeriodControls data={data} latestWeek={latestWeek} />
      </header>

      <main className="mx-auto max-w-[1200px] px-6 pb-24 pt-7">
        <div className="mb-4 flex flex-wrap items-end justify-between gap-3 border-b border-hairline pb-4">
          <div>
            <h2 className="text-[24px] font-bold leading-[1.25] tracking-[-0.2px] text-ink">
              {periodTitle(data)}
            </h2>
            <p className="mt-1.5 max-w-[760px] text-[14px] leading-[1.6] text-secondary">
              {periodDescription(data)}
            </p>
          </div>
          <div className="text-[12px] text-muted">
            {data.period === "week" ? "5편" : `총 ${data.total.toLocaleString("ko-KR")}편`} · 업데이트 {formatKoreanDate(data.updated_at)}
          </div>
        </div>

        {data.items.length === 0 ? (
          <EmptyPapers />
        ) : (
          <div className="grid grid-cols-1 items-start gap-8 lg:grid-cols-[4.5fr_5.5fr]">
            <div className="min-w-0">
              <div
                role={isCollectionView ? "region" : undefined}
                aria-label={isCollectionView ? `${periodTitle(data)} 목록, 내부 스크롤` : undefined}
                tabIndex={isCollectionView ? 0 : undefined}
                className={`rounded-[8px] border border-hairline bg-canvas ${
                  isCollectionView
                    ? "max-h-[calc(100dvh-128px)] overflow-x-hidden overflow-y-auto overscroll-contain [scrollbar-gutter:stable] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-app-accent"
                    : "overflow-hidden"
                }`}
              >
                {isCollectionView && (
                  <div className="sticky top-0 z-10 flex items-center justify-between gap-3 border-b border-hairline bg-surface-muted px-[18px] py-2.5 text-[12px] text-muted">
                    <span>현재 페이지 {data.items.length}편</span>
                    <span>목록 안에서 스크롤</span>
                  </div>
                )}
                {data.items.map((item, index) => (
                  <PaperListRow
                    key={item.id}
                    item={item}
                    selected={item.id === selected?.id}
                    isLast={index === data.items.length - 1}
                    onSelect={() => setSelectedId(item.id)}
                  />
                ))}
              </div>
              <Pagination data={data} />
            </div>
            <div className="min-w-0 lg:sticky lg:top-[81px]">
              <PaperReadingPanel item={selected} />
            </div>
          </div>
        )}

        <PaperCopyrightNotice />
      </main>
    </div>
  );
}

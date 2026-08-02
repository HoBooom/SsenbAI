import Link from "next/link";
import type { PaperTrendItem } from "@/lib/types";

const PROVIDER_LABEL: Record<
  PaperTrendItem["primary_publication"]["metadata_source"],
  string
> = {
  arxiv: "arXiv",
  openalex: "OpenAlex",
  crossref: "Crossref",
  publisher: "출판사",
  manual: "사람 검수",
  other: "기타 메타데이터",
};

const PUBLICATION_TAG: Record<
  PaperTrendItem["primary_publication"]["publication_type"],
  { label: string; className: string }
> = {
  journal: {
    label: "Journal",
    className: "bg-tag-blue-bg text-tag-blue-text",
  },
  conference: {
    label: "Conference",
    className: "bg-tag-purple-bg text-tag-purple-text",
  },
  preprint: {
    label: "Preprint",
    className: "bg-tag-orange-bg text-tag-orange-text",
  },
  other: {
    label: "Other",
    className: "bg-tag-gray-bg text-tag-gray-text",
  },
};

const REVIEW_TAG: Record<
  PaperTrendItem["primary_publication"]["review_status"],
  { label: string; className: string }
> = {
  peer_reviewed: {
    label: "Peer-reviewed",
    className: "bg-tag-green-bg text-tag-green-text",
  },
  preprint: {
    label: "Preprint",
    className: "bg-tag-orange-bg text-tag-orange-text",
  },
  unknown: {
    label: "Review status unverified",
    className: "bg-tag-yellow-bg text-tag-yellow-text",
  },
};

const PRIMARY_LINK_LABEL: Record<
  PaperTrendItem["primary_publication"]["publication_type"],
  string
> = {
  journal: "저널 공식 페이지 보기",
  conference: "학회 공식 페이지 보기",
  preprint: "arXiv 프리프린트 보기",
  other: "대표 출판 페이지 보기",
};

const ACCESS_LABEL: Partial<
  Record<PaperTrendItem["primary_publication"]["access_status"], string>
> = {
  free: "무료 원문",
  open_access: "오픈 액세스",
  subscription: "구독형 원문",
};

function visibleLicenseLabel(code: string | null): string | null {
  if (!code) return null;
  const normalized = code.trim().toLowerCase();
  if (
    normalized === "unknown" ||
    normalized.includes("copyright retained") ||
    normalized.includes("all rights reserved")
  ) {
    return null;
  }
  if (normalized.startsWith("cc-")) {
    return normalized.toUpperCase().replaceAll("-", " ");
  }
  return code;
}

export function formatKoreanDate(value: string): string {
  const match = /^(\d{4})-(\d{2})-(\d{2})/.exec(value);
  if (!match) return value;
  const [, year, month, day] = match;
  return `${Number(year)}년 ${Number(month)}월 ${Number(day)}일`;
}

function authorLine(authors: string[]): string {
  if (authors.length <= 3) return authors.join(", ");
  return `${authors.slice(0, 3).join(", ")} 외 ${authors.length - 3}명`;
}

function PublicationTags({ item }: { item: PaperTrendItem }) {
  const publication = PUBLICATION_TAG[item.primary_publication.publication_type];
  const review = REVIEW_TAG[item.primary_publication.review_status];
  const tags = publication.label === review.label ? [publication] : [publication, review];

  return (
    <span className="flex flex-wrap items-center gap-1.5" aria-label="출판 유형과 심사 상태">
      {tags.map((tag) => (
        <span
          key={tag.label}
          className={`rounded-[3px] px-1.5 py-0.5 text-[12px] font-medium ${tag.className}`}
        >
          {tag.label}
        </span>
      ))}
    </span>
  );
}

function PrimaryPublicationLink({ item }: { item: PaperTrendItem }) {
  const publication = item.primary_publication;
  const label = PRIMARY_LINK_LABEL[publication.publication_type];
  return (
    <a
      href={publication.landing_url}
      target="_blank"
      rel="noopener noreferrer"
      className="inline-flex min-h-11 items-center justify-center rounded-[4px] bg-primary px-4 text-[14px] font-semibold text-on-dark transition-colors hover:bg-primary-active focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
      aria-label={`${item.title_ko} ${label} 새 창에서 보기`}
    >
      {label}&nbsp;↗
    </a>
  );
}

function PaperMeta({ item }: { item: PaperTrendItem }) {
  const publication = item.primary_publication;
  const venue = publication.venue ?? publication.publisher ?? PUBLICATION_TAG[publication.publication_type].label;
  return (
    <div className="mt-2.5 text-[13px] leading-[1.55] text-muted">
      <p>{authorLine(item.authors)}</p>
      <p className="mt-0.5">
        {venue} · 최초 공개 {formatKoreanDate(item.paper_published_at)}
      </p>
    </div>
  );
}

export function PaperListRow({
  item,
  selected,
  isLast,
  onSelect,
}: {
  item: PaperTrendItem;
  selected: boolean;
  isLast: boolean;
  onSelect: () => void;
}) {
  return (
    <button
      type="button"
      onClick={onSelect}
      aria-pressed={selected}
      className={`w-full cursor-pointer px-[18px] py-4 text-left transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-primary ${
        selected ? "bg-surface-muted" : "bg-canvas hover:bg-surface-muted"
      } ${isLast ? "" : "border-b border-hairline"}`}
    >
      <span className="block min-w-0">
        <span className="block text-[15px] font-semibold leading-[1.4] tracking-[-0.1px] text-ink">
          {item.title_ko}
        </span>
        <span className="mt-0.5 block text-[12.5px] leading-[1.45] text-muted">
          {item.title}
        </span>
        <span className="mt-1 block text-[13.5px] leading-[1.5] text-secondary">
          {item.tldr[0]}
        </span>
        <span className="mt-2 flex flex-wrap items-center gap-1.5">
          <PublicationTags item={item} />
          {(item.primary_publication.venue || item.primary_publication.publisher) && (
            <span className="text-[12px] text-muted">
              {item.primary_publication.venue ?? item.primary_publication.publisher}
            </span>
          )}
          <span className="text-[12px] text-muted">{formatKoreanDate(item.paper_published_at)}</span>
        </span>
      </span>
    </button>
  );
}

function SelectionContext({ item }: { item: PaperTrendItem }) {
  return (
    <div className="mt-5 border-l-2 border-strong bg-surface-muted px-4 py-3.5">
      <div className="text-[12px] font-semibold text-ink">선정 맥락</div>
      <p className="mt-1 text-[13.5px] leading-[1.65] text-secondary">
        {item.weekly_rationale}
      </p>
    </div>
  );
}

function SourceFooter({ item }: { item: PaperTrendItem }) {
  const publication = item.primary_publication;
  const licensedLink = publication.license_code
    ? publication
    : item.alternate_links.find((link) => link.license_code);
  const accessLabel = ACCESS_LABEL[licensedLink?.access_status ?? publication.access_status];
  const licenseLabel = visibleLicenseLabel(licensedLink?.license_code ?? null);
  const licenseUrl = licensedLink?.license_url ?? null;
  return (
    <div className="mt-5 border-t border-hairline pt-4">
      <div className="flex flex-wrap items-center gap-x-3 gap-y-1 text-[12px] text-muted">
        <span>서지정보: {PROVIDER_LABEL[publication.metadata_source]}</span>
        {accessLabel && <span>{accessLabel}</span>}
        {licenseUrl ? (
          <a
            href={licenseUrl}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex min-h-11 items-center text-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
          >
            이용허락{licenseLabel ? ` · ${licenseLabel}` : ""}&nbsp;↗
          </a>
        ) : licenseLabel ? (
          <span>이용허락: {licenseLabel}</span>
        ) : null}
      </div>
      <div className="mt-3 flex flex-wrap items-center justify-end gap-2">
        {item.related_lesson && (
          <Link
            href={`/lessons/${item.related_lesson}`}
            className="inline-flex min-h-11 items-center px-2 text-[14px] font-semibold text-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
          >
            관련 레슨 →
          </Link>
        )}
        {item.alternate_links.map((link) => (
          <a
            key={link.url}
            href={link.url}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex min-h-11 items-center justify-center rounded-[4px] border border-border-input bg-canvas px-4 text-[14px] font-semibold text-ink focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
            aria-label={`${item.title_ko} ${link.label} 새 창에서 보기`}
          >
            {link.label}&nbsp;↗
          </a>
        ))}
        <PrimaryPublicationLink item={item} />
      </div>
    </div>
  );
}

export function PaperReadingPanel({ item }: { item: PaperTrendItem | null }) {
  if (!item) {
    return (
      <div className="rounded-[8px] border border-hairline bg-canvas px-7 py-[26px]">
        <p className="text-[14px] text-muted">읽을 논문을 선택해 주세요.</p>
      </div>
    );
  }

  return (
    <article className="rounded-[8px] border border-hairline bg-canvas px-6 py-6 sm:px-7 sm:py-[26px]">
      <div className="flex flex-wrap items-center gap-1.5">
        <span className="rounded-[3px] bg-tag-gray-bg px-2 py-1 text-[12px] font-medium text-tag-gray-text">
          {item.issue_key}
        </span>
        <PublicationTags item={item} />
      </div>

      <h2 className="mt-3 text-[22px] font-bold leading-[1.3] tracking-[-0.2px] text-ink">
        {item.title_ko}
      </h2>
      <p className="mt-1 text-[13px] leading-[1.5] text-muted">{item.title}</p>
      <PaperMeta item={item} />

      <div className="mt-5 border-t border-hairline pt-5">
        <div className="text-[12px] font-semibold text-ink">TL;DR</div>
        <div className="mt-3 space-y-4">
          {item.tldr.map((line, index) => (
            <section key={`${index}-${line}`} aria-labelledby={`tldr-${item.id}-${index}`}>
              <h3
                id={`tldr-${item.id}-${index}`}
                className="text-[12px] font-semibold tracking-[0.02em] text-muted"
              >
                {(["문제와 배경", "핵심 접근", "실험과 결과", "의미와 활용"] as const)[index]}
              </h3>
              <p className="mt-1 text-[14.5px] leading-[1.72] text-ink">{line}</p>
            </section>
          ))}
        </div>
      </div>

      <SelectionContext item={item} />
      <SourceFooter item={item} />
    </article>
  );
}

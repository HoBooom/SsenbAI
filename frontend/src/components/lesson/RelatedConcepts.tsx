"use client";

import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import type {
  ConceptDoc,
  RelatedLessonRef,
  VizBundle,
  VizIndexDoc,
} from "@/lib/types";
import { API_BASE_URL, DATA_SOURCE } from "@/lib/config";
import { getConcept, getViz, vizAssetBaseUrl } from "@/lib/api";
import { authFetch } from "@/lib/auth";
import { ConceptFlow } from "@/components/concept/ConceptFlow";
import { MarkdownKatex } from "@/components/concept/MarkdownKatex";
import { SummaryCard } from "@/components/concept/SummaryCard";
import { VisualizationFrame } from "@/components/concept/VisualizationFrame";
import { CodeIllustration } from "@/components/concept/CodeIllustration";

/**
 * "관련 개념 같이보기"(2026-07-21, v2 사이드 피크) — lesson.metadata.related_lessons
 * (content-schema §2)를 노션식 사이드 피크 드로어로 띄운다.
 *
 * v1(주피터식 탭)은 폐기(2026-07-21 사용자 결정): 노트북 영역은 이 기능 이전의
 * "코드로 이해하기" UI 그대로 두고, 관련 개념은 화면 우측에서 미끄러져 들어오는
 * 드로어 한 장으로 본다.
 *
 * 레이아웃 규칙(SectionView가 분기):
 *  - 개념+노트북 챕터: 드로어는 **고정 오버레이** — 개념 영역을 침범하지 않는 선
 *    (좌측 경계 = 노트북 페인의 왼쪽 끝)까지만 확장되어 노트북 위에 얹힌다.
 *  - 개념 전용 챕터: 드로어는 **인플로우 패널** — 나온 폭만큼 개념 영역이 왼쪽으로
 *    밀려나 기존 개념이 가려지지 않는다.
 *  - lg 미만(세로 스택): 우측 시트 오버레이 + 어둑한 배경, 어디서든 동일.
 */

/** 드로어에 띄울 관련 챕터 문서 — 연 시점에 1회 로드해 세션 내 캐시. */
export interface RelatedDoc {
  state: "loading" | "ready" | "error";
  concept?: ConceptDoc;
  viz?: VizBundle | null;
}

/** 드롭다운 목록에 필요한 표시 정보 — SectionView가 커리큘럼에서 만든다. */
export interface RelatedTitleMap {
  [lessonId: string]: { title: string; trackTitle: string };
}

/**
 * 관련 챕터의 개념 문서 로드. api 모드는 authFetch(무토큰이면 일반 fetch로 강등) —
 * 발행본은 누구나, 미발행(in_review)은 검수 권한 세션만 열린다(서버 404 가드).
 */
export async function fetchRelatedConcept(
  lessonId: string
): Promise<{ concept: ConceptDoc; viz: VizBundle | null } | null> {
  if (DATA_SOURCE !== "api") {
    const [concept, viz] = await Promise.all([getConcept(lessonId), getViz(lessonId)]);
    return concept ? { concept, viz } : null;
  }
  const base = `${API_BASE_URL}/lessons/${encodeURIComponent(lessonId)}`;
  const conceptRes = await authFetch(`${base}/concept`);
  if (!conceptRes.ok) return null;
  const concept = (await conceptRes.json()) as ConceptDoc;

  let viz: VizBundle | null = null;
  const idxRes = await authFetch(`${base}/visualizations`);
  if (idxRes.ok) {
    const index = (await idxRes.json()) as VizIndexDoc;
    const assets: Record<string, string> = {};
    await Promise.all(
      index.items.map(async (item) => {
        // frames는 HTML 문서가 아님 — 이미지가 assetBaseUrl(정적 경로)로 해석된다(§6.1)
        if (item.type === "frames") return;
        const r = await authFetch(`${base}/visualizations/${encodeURIComponent(item.id)}`);
        if (r.ok) assets[item.id] = await r.text();
      })
    );
    viz = { index, assets, assetBaseUrl: vizAssetBaseUrl(lessonId) };
  }
  return { concept, viz };
}

/** 편집 바의 [관련 개념 같이보기] 버튼 + 드롭다운. */
export function RelatedConceptsButton({
  related,
  titles,
  openId,
  onOpen,
}: {
  related: RelatedLessonRef[];
  titles: RelatedTitleMap;
  /** 현재 드로어에 열린 챕터 — 목록에 "보는 중" 표시 */
  openId: string | null;
  onOpen: (lessonId: string) => void;
}) {
  const [open, setOpen] = useState(false);
  const rootRef = useRef<HTMLDivElement>(null);

  // 바깥 클릭으로 닫기
  useEffect(() => {
    if (!open) return;
    const onDown = (e: MouseEvent) => {
      if (!rootRef.current?.contains(e.target as Node)) setOpen(false);
    };
    document.addEventListener("mousedown", onDown);
    return () => document.removeEventListener("mousedown", onDown);
  }, [open]);

  if (related.length === 0) return null;

  return (
    <div ref={rootRef} className="relative">
      <button
        type="button"
        onClick={() => setOpen((v) => !v)}
        aria-expanded={open}
        className="rounded-[3px] border border-border-input px-3 py-[6px] text-[13px] font-medium leading-none text-ink transition-colors hover:bg-surface-muted"
      >
        📖 관련 개념 같이보기
      </button>

      {open && (
        <div className="absolute right-0 top-[calc(100%+6px)] z-20 w-[340px] rounded-card border border-hairline bg-canvas p-1.5 shadow-card">
          <p className="m-0 px-2.5 pb-1.5 pt-2 text-[11.5px] font-semibold uppercase tracking-[0.5px] text-faint">
            이 챕터와 연관된 개념
          </p>
          {related.map((ref) => {
            const info = titles[ref.lesson_id];
            const isOpen = openId === ref.lesson_id;
            return (
              <button
                key={ref.lesson_id}
                type="button"
                onClick={() => {
                  onOpen(ref.lesson_id);
                  setOpen(false);
                }}
                className="block w-full rounded-[3px] px-2.5 py-2 text-left transition-colors hover:bg-surface-muted"
              >
                <span className="flex items-baseline gap-2">
                  <span className="min-w-0 truncate text-[13.5px] font-semibold text-ink">
                    {info?.title ?? ref.lesson_id}
                  </span>
                  <span className="shrink-0 text-[11.5px] text-faint">
                    {info?.trackTitle ?? ref.lesson_id.split(".")[0]}
                  </span>
                  {isOpen && (
                    <span className="ml-auto shrink-0 text-[11.5px] font-medium text-primary">
                      보는 중
                    </span>
                  )}
                </span>
                {ref.note && (
                  <span className="mt-0.5 block text-[12.5px] leading-snug text-muted">
                    {ref.note}
                  </span>
                )}
              </button>
            );
          })}
        </div>
      )}
    </div>
  );
}

/* ------------------------------------------------------------------ peek */

/** 드로어 본문 — 헤더(닫기·출처·전체 열기) + 자체 스크롤 콘텐츠. 셸이 높이를 준다. */
export function RelatedPeekBody({
  lessonId,
  title,
  trackTitle,
  doc,
  onClose,
}: {
  lessonId: string;
  title: string;
  trackTitle: string;
  doc: RelatedDoc | undefined;
  onClose: () => void;
}) {
  return (
    <div className="flex h-full min-h-0 flex-col bg-canvas">
      {/* 헤더 — 노션 사이드 피크 관례: 좌측 닫기, 우측 전체 열기 */}
      <div className="flex shrink-0 items-center gap-2.5 border-b border-hairline px-4 py-2.5">
        <button
          type="button"
          onClick={onClose}
          aria-label="관련 개념 닫기"
          className="flex h-7 w-7 shrink-0 items-center justify-center rounded-[3px] text-[16px] leading-none text-muted transition-colors hover:bg-surface-muted hover:text-ink"
        >
          ×
        </button>
        <div className="min-w-0 flex-1">
          <span className="block truncate text-[11px] font-semibold uppercase tracking-[0.5px] text-faint">
            관련 개념 · {trackTitle}
          </span>
          <span className="block truncate text-[14px] font-bold leading-snug text-ink">
            {title}
          </span>
        </div>
        <Link
          href={`/lessons/${lessonId}/s/1`}
          target="_blank"
          className="shrink-0 rounded-[3px] border border-border-input px-2.5 py-[5px] text-[12px] font-medium leading-none text-ink transition-colors hover:bg-surface-muted"
        >
          전체 챕터 열기 ↗
        </Link>
      </div>

      {/* 콘텐츠 — 드로어 자체 스크롤(본문 스크롤과 독립) */}
      <div className="ssb-scroll min-h-0 flex-1 overflow-y-auto px-5 py-5">
        {(!doc || doc.state === "loading") && (
          <div>
            <div className="h-4 w-3/4 animate-pulse rounded-sm bg-surface-muted" />
            <div className="mt-2 h-4 w-full animate-pulse rounded-sm bg-surface-muted" />
            <div className="mt-2 h-4 w-5/6 animate-pulse rounded-sm bg-surface-muted" />
          </div>
        )}
        {doc?.state === "error" && (
          <p className="m-0 text-[13.5px] text-muted">
            이 챕터의 개념을 불러오지 못했습니다. 미발행 콘텐츠는 검수 권한 로그인이
            필요합니다.
          </p>
        )}
        {doc?.state === "ready" && doc.concept && (
          <div className="flex flex-col gap-7">
            {doc.concept.sections.map((s, i) => {
              const body = s.body ?? s.depth?.easy;
              const flow = s.body?.flow;
              return (
                <article key={s.id}>
                  <h3 className="mb-3 mt-0 text-[17px] font-bold text-ink">
                    {i + 1}. {s.title}
                  </h3>
                  {flow?.length ? (
                    <ConceptFlow flow={flow} viz={doc.viz ?? null} />
                  ) : (
                    <>
                      {s.summary && <SummaryCard summary={s.summary} />}
                      <MarkdownKatex body={body?.body_md ?? ""} />
                      {body?.media?.map((vizId) => {
                        const item = doc.viz?.index.items.find((v) => v.id === vizId);
                        const html = doc.viz?.assets[vizId];
                        if (!item || !html) return null;
                        return (
                          <VisualizationFrame key={vizId} item={item} html={html} />
                        );
                      })}
                      {s.code_illustration && (
                        <CodeIllustration code={s.code_illustration} />
                      )}
                    </>
                  )}
                </article>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}

/*
 * 드로어 폭(개념 전용 챕터, lg) = clamp(400px,42vw,640px) — Tailwind 정적 분석 때문에
 * 클래스에 리터럴로 쓴다. SectionView의 본문 우측 패딩(lg:pr-[calc(20px+clamp(...))])과
 * 짝을 이루는 값이므로 한쪽을 바꾸면 반드시 함께 바꾼다.
 * 개념+노트북 챕터는 폭 대신 좌측 경계(--peek-left, 노트북 페인 왼쪽 끝)를 쓴다.
 */

/**
 * 고정 오버레이 셸(노션 사이드 피크) — 화면 우측에서 미끄러져 들어오는 전고(全高) 시트.
 * 두 챕터 유형이 같은 UI·UX를 쓴다(2026-07-21 통일).
 *
 * - 우측 경계: md+에서는 SideRail(접힘 60px, z-50) **안쪽**에 붙는다 — 레일에 짤리지 않게.
 * - lg + 개념+노트북 챕터(leftPx 지정): 좌측 경계 = 노트북 페인의 왼쪽 끝 — 개념
 *   영역은 결코 덮지 않는다.
 * - lg + 개념 전용 챕터(leftPx null): 고정 폭(PEEK_WIDTH_CLAMP) — SectionView가 같은
 *   값만큼 본문 우측 패딩을 넣어 개념이 자연스럽게 밀려난다(가림 없음).
 * - lg 미만: 우측 시트(min(480px, 94vw)) + 어둑한 배경, 배경 클릭·Esc로 닫기.
 */
export function RelatedPeekOverlay({
  leftPx,
  onClose,
  children,
}: {
  /** lg에서의 드로어 왼쪽 경계(px, 뷰포트 기준). null이면 고정 폭 모드(개념 전용) */
  leftPx: number | null;
  onClose: () => void;
  children: React.ReactNode;
}) {
  // Esc 닫기 — 오버레이가 떠 있는 동안만
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [onClose]);

  return (
    <>
      {/* 배경 — lg 미만 전용(lg는 개념과 병행 읽기라 어둡게 하지 않는다) */}
      <div aria-hidden onClick={onClose} className="fixed inset-0 z-[39] bg-ink/25 lg:hidden" />
      <aside
        role="complementary"
        aria-label="관련 개념 사이드 피크"
        style={{ "--peek-left": leftPx === null ? "auto" : `${leftPx}px` } as React.CSSProperties}
        className={`fixed inset-y-0 right-0 z-[40] w-[min(480px,94vw)] animate-[ssb-peek-in_0.18s_ease-out] border-l border-border-input bg-canvas shadow-[-12px_0_32px_rgba(20,20,19,0.13)] md:right-[60px] ${
          leftPx === null
            ? "lg:w-[clamp(400px,42vw,640px)]"
            : "lg:left-[var(--peek-left)] lg:w-auto"
        }`}
      >
        {children}
      </aside>
    </>
  );
}

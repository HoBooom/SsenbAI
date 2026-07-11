"use client";

import type { ReactNode } from "react";
import type { ConceptNarrative, ConceptSummary } from "@/lib/types";
import { MarkdownKatex } from "./MarkdownKatex";
import { FormulaDisplay } from "./FormulaDisplay";
import { EditableMarkdown } from "@/components/lesson/edit/EditableMarkdown";
import { InlineEditor } from "@/components/lesson/edit/InlineEditor";
import { useConceptEdit } from "@/components/lesson/edit/ConceptEditContext";

/**
 * 섹션 상단 "정리" 카드 (content-schema §3.1). 두 렌더 모드로 분기:
 *
 * ── 서사형(신형, 2026-07-06 신설 — `summary.narrative` 존재 시) ──
 * What·Why·When·How 문답 세로 흐름. 표/좌측 라벨 열/행 구분선(grid) 없음.
 * 순서 고정: What?(산문 + 대표 공식 중앙 display + vars 보조 텍스트) → Why? →
 * When? → How? → 간략 정리(recap — surface-muted 패널로 마무리 구분).
 * narrative 존재 시 기존 one_liner/formulas/cautions/symbols 행은 렌더하지 않는다
 * (데이터 공존 가능, 신형 우선 — §3.1).
 *
 * ── 표형(기존 폴백 — narrative 부재 시) ──
 * 고등학교 개념서 표 형식. 좌측 항목명 열 + 우측 내용 열의 표. 행 구성:
 *   ① 용어 행 — one_liner의 "용어 = 뜻" 줄들이 각각 한 행
 *   ② 공식 행 — label(항목명) | 공식(확대 폰트, 가운데) + 바로 아래 변수 설명 vars(작은 폰트,
 *      공식↔변수 크기 위계로 공식에 눈이 가게) + note(직역)·point!(붉은 강조)·plain(쉽게 말하면)
 *   ③ 주의 행 — cautions  ④ 기호 행 — 공식에 속하지 않는 잔여 symbols
 *
 * 공통: 단원 제목은 카드 밖 섹션 제목이 담당. summary.media는 본문과 중복이라 미렌더.
 */

/* ================= 서사형 (narrative) ================= */

function QaHeading({ children }: { children: ReactNode }) {
  return (
    <div className="text-[11.5px] font-bold uppercase tracking-[0.08em] text-primary">
      {children}
    </div>
  );
}

function QaProse({ body, path }: { body: string; path: string }) {
  return (
    <div className="mt-2 text-left text-[14px] leading-relaxed text-ink">
      <EditableMarkdown path={path} body={body} dense />
    </div>
  );
}

function QaBlock({ heading, body, path }: { heading: string; body: string; path: string }) {
  return (
    <div>
      <QaHeading>{heading}</QaHeading>
      <QaProse body={body} path={path} />
    </div>
  );
}

function NarrativeBody({ narrative }: { narrative: ConceptNarrative }) {
  return (
    <div className="flex flex-col gap-4 px-4 py-4 sm:px-5">
      {/* What? — 산문 + 대표 공식 display */}
      <div>
        <QaHeading>What?</QaHeading>
        <QaProse body={narrative.what_md} path="summary.narrative.what_md" />
        {narrative.what_formulas?.map((f, i) => (
          <div key={i} className="mt-3">
            <FormulaDisplay formula={f} extras={false} />
          </div>
        ))}
      </div>

      <QaBlock heading="Why?" body={narrative.why_md} path="summary.narrative.why_md" />
      <QaBlock heading="When?" body={narrative.when_md} path="summary.narrative.when_md" />
      <QaBlock heading="How?" body={narrative.how_md} path="summary.narrative.how_md" />

      {/* 간략 정리 — surface-muted 패널로 마무리 구분 */}
      <div className="rounded-sm bg-surface-muted px-4 py-3">
        <QaHeading>간략 정리</QaHeading>
        <QaProse body={narrative.recap_md} path="summary.narrative.recap_md" />
      </div>
    </div>
  );
}

/* ================= 표형 (grid, 기존 폴백) ================= */

function Row({
  label,
  labelClass = "text-strong",
  last = false,
  children,
}: {
  label: string;
  labelClass?: string;
  last?: boolean;
  children: ReactNode;
}) {
  return (
    <div
      className={`grid grid-cols-[96px_1fr] sm:grid-cols-[120px_1fr] ${
        last ? "" : "border-b border-hairline"
      }`}
    >
      <dt
        className={`flex items-center justify-center border-r border-hairline bg-surface-muted px-2 py-3 text-center text-[13px] font-bold leading-snug ${labelClass}`}
      >
        {label}
      </dt>
      <dd className="m-0 min-w-0 px-4 py-3">{children}</dd>
    </div>
  );
}

function GridBody({ summary }: { summary: ConceptSummary }) {
  const { editing } = useConceptEdit();
  const oneLines = summary.one_liner
    .split("\n")
    .map((l) => l.trim())
    .filter(Boolean);
  const formulas = summary.formulas ?? [];
  const cautions = summary.cautions ?? [];
  const symbols = summary.symbols ?? [];

  // 마지막 행 판정용
  const rowFlags = [
    ...oneLines.map((_, i) => `t${i}`),
    ...formulas.map((_, i) => `f${i}`),
    ...(cautions.length ? ["c"] : []),
    ...(symbols.length ? ["s"] : []),
  ];
  const lastKey = rowFlags[rowFlags.length - 1];

  return (
    <dl className="m-0">
      {/* ① 용어 행 — "용어 = 뜻" (편집 모드: one_liner 전체를 단일 소스 에디터로) */}
      {editing ? (
        <Row label="한줄정리" last={formulas.length === 0 && !cautions.length && !symbols.length}>
          <InlineEditor path="summary.one_liner" value={summary.one_liner} dense />
        </Row>
      ) : (
        oneLines.map((line, i) => {
          const eq = line.indexOf(" = ");
          const term = eq > 0 ? line.slice(0, eq).trim() : null;
          const def = eq > 0 ? line.slice(eq + 3).trim() : line;
          return (
            <Row key={`t${i}`} label={term ?? "정리"} last={lastKey === `t${i}`}>
              <div className="flex min-h-full items-center text-[14px] leading-relaxed text-ink">
                <MarkdownKatex body={def} inheritSize />
              </div>
            </Row>
          );
        })
      )}

      {/* ② 공식 행 — 공식(크게) + 변수 설명(작게, 바로 아래) — FormulaDisplay 공용 마크업 */}
      {formulas.map((f, i) => (
        <Row key={`f${i}`} label={f.label ?? "공식"} last={lastKey === `f${i}`}>
          <FormulaDisplay formula={f} pathPrefix={editing ? `summary.formulas.${i}` : undefined} />
        </Row>
      ))}

      {/* ③ 주의 행 */}
      {cautions.length > 0 && (
        <Row label="주의" labelClass="text-emphasis" last={lastKey === "c"}>
          <ul className="m-0 flex list-none flex-col gap-1 p-0">
            {cautions.map((c, i) => (
              <li
                key={i}
                className="flex items-baseline gap-2 text-[13px] leading-snug text-strong"
              >
                <div aria-hidden className="shrink-0 font-bold text-emphasis">
                  !
                </div>
                <div className="min-w-0">
                  <MarkdownKatex body={c} inheritSize />
                </div>
              </li>
            ))}
          </ul>
        </Row>
      )}

      {/* ④ 기호 행 — 공식 vars에 속하지 않는 잔여 기호만 */}
      {symbols.length > 0 && (
        <Row label="기호" labelClass="text-muted" last={lastKey === "s"}>
          <dl className="m-0 grid grid-cols-[auto_1fr] gap-x-4 gap-y-1.5">
            {symbols.map((s, i) => (
              <div key={i} className="contents">
                <dt className="min-w-0 self-baseline text-[13.5px] text-ink">
                  <MarkdownKatex body={`$${s.sym}$`} inheritSize />
                </dt>
                <dd className="m-0 self-baseline text-[12.5px] leading-snug text-secondary">
                  <MarkdownKatex body={s.meaning} inheritSize />
                </dd>
              </div>
            ))}
          </dl>
        </Row>
      )}
    </dl>
  );
}

/* ================= 카드 셸 + 분기 ================= */

export function SummaryCard({ summary }: { summary: ConceptSummary }) {
  return (
    <div className="mb-5 overflow-hidden rounded-card border border-hairline bg-canvas shadow-none">
      <div className="border-b border-hairline bg-surface-code px-4 py-2.5">
        <span className="text-[11px] font-bold uppercase tracking-[0.08em] text-primary">
          정리
        </span>
      </div>

      {summary.narrative ? (
        <NarrativeBody narrative={summary.narrative} />
      ) : (
        <GridBody summary={summary} />
      )}
    </div>
  );
}

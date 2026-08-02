"use client";

import type { ConceptFormula } from "@/lib/types";
import { MarkdownKatex } from "./MarkdownKatex";
import { EditableMarkdown } from "@/components/lesson/edit/EditableMarkdown";
import { LockBadge } from "@/components/lesson/edit/LockBadge";

/**
 * 대표 공식 중앙 display 마크업 — 정리 카드(SummaryCard 표형·서사형)와
 * math flow의 formula 블록(ConceptFlow)이 공유한다(중복 구현 금지).
 * 공식(21px, 가운데) → vars(작은 보조) → note(해석) → point!(붉은 강조) → plain(쉽게 말하면).
 * `extras=false`면 공식+vars만 렌더(서사형 What 공식 — 기존 렌더와 동일).
 *
 * `pathPrefix` 지정 시(편집 모드) note/plain을 그 자리 편집한다(katex는 1차 잠금).
 */
export function FormulaDisplay({
  formula,
  extras = true,
  pathPrefix,
}: {
  formula: ConceptFormula;
  extras?: boolean;
  /** 편집 경로 접두사(예: "body.flow.2" · "summary.formulas.0"). 없으면 읽기 전용. */
  pathPrefix?: string;
}) {
  return (
    <div className="relative min-w-0 max-w-full text-center">
      {pathPrefix && <LockBadge label="공식" />}
      {/* 긴 공식은 카드 안에서만 가로 스크롤한다. KaTeX의 숨김 MathML 폭이
          좁은 화면의 문서 전체를 밀어내지 않도록 이 래퍼가 경계를 맡는다. */}
      <div className="ssb-scroll min-w-0 max-w-full overflow-x-auto overflow-y-hidden text-[18px] sm:text-[21px]">
        <MarkdownKatex body={`$$${formula.katex}$$`} inheritSize />
      </div>
      {!!formula.vars?.length && (
        <div className="mt-1 flex flex-col gap-0.5">
          {formula.vars.map((v, i) => (
            <div key={i} className="text-[12.5px] leading-snug text-secondary">
              <MarkdownKatex body={`$${v.sym}$ : ${v.meaning}`} inheritSize />
            </div>
          ))}
        </div>
      )}
      {extras && formula.note && (
        <div className="mt-1.5 text-[12.5px] leading-snug text-faint">
          {pathPrefix ? (
            <EditableMarkdown path={`${pathPrefix}.note`} body={formula.note} dense />
          ) : (
            <MarkdownKatex body={formula.note} inheritSize />
          )}
        </div>
      )}
      {extras && formula.point && (
        <div className="mt-1.5 flex flex-wrap items-baseline justify-center gap-1.5 text-[13px] font-semibold leading-snug text-emphasis">
          <div className="shrink-0 font-bold">point!</div>
          <div className="min-w-0">
            <MarkdownKatex body={formula.point} inheritSize />
          </div>
        </div>
      )}
      {extras && formula.plain && (
        <div className="mt-1 flex flex-wrap items-baseline justify-center gap-1.5 text-[12.5px] font-semibold leading-snug text-primary">
          <div className="shrink-0">쉽게 말하면 ·</div>
          <div className="min-w-0">
            {pathPrefix ? (
              <EditableMarkdown path={`${pathPrefix}.plain`} body={formula.plain} dense />
            ) : (
              <MarkdownKatex body={formula.plain} inheritSize />
            )}
          </div>
        </div>
      )}
    </div>
  );
}

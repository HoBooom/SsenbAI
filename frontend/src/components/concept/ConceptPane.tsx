"use client";

import { useState } from "react";
import type { ConceptDoc, Depth, VizBundle } from "@/lib/types";
import { DepthToggle } from "./DepthToggle";
import { MarkdownKatex } from "./MarkdownKatex";
import { VisualizationFrame } from "./VisualizationFrame";
import { SummaryCard } from "./SummaryCard";
import { CodeIllustration } from "./CodeIllustration";
import { ConceptFlow } from "./ConceptFlow";

/**
 * Left pane (v2): stacked concept sections (no section-nav) + global Easy/Master
 * depth toggle. Master depth reveals citation lines.
 */
export function ConceptPane({
  concept,
  viz = null,
  showResources = true,
}: {
  concept: ConceptDoc;
  /** 섹션 media에 바인딩된 시각화(index+에셋) — 없으면 텍스트만 렌더 */
  viz?: VizBundle | null;
  /** 하단 "관련 논문·자료 보기" 노출 여부 — 개념 전용(수학) 레슨은 숨김 */
  showResources?: boolean;
}) {
  const [depth, setDepth] = useState<Depth>("easy");
  const hasAnyDepth = concept.sections.some((s) => Boolean(s.depth));

  return (
    <div>
      <div className="sticky top-0 z-[2] flex items-center justify-between gap-3 border-b-2 border-ink bg-canvas px-0 pb-2.5 pt-0.5">
        <h2 className="m-0 text-[18px] font-bold text-ink">개념</h2>
        {hasAnyDepth && <DepthToggle depth={depth} onChange={setDepth} />}
      </div>

      <div className="mt-[22px] flex flex-col gap-[30px]">
        {concept.sections.map((s, i) => {
          const body = s.body ?? s.depth?.[depth];
          // math 신규 표준: flow 존재 시 렌더 정본(레거시 필드 미렌더, content-schema §3.2)
          const flow = s.body?.flow;
          return (
            /* id: 커리큘럼 세부 목차 링크 앵커(#concept-N, sub_topics와 1:1 순서) */
            <article key={s.id} id={`concept-${i + 1}`} className="scroll-mt-24">
              <h3 className="mb-3 mt-0 text-[20px] font-bold text-ink">
                {i + 1}. {s.title}
              </h3>
              {flow?.length ? (
                <ConceptFlow flow={flow} viz={viz} />
              ) : (
                <>
                  {/* 상단 정리 카드 — depth 토글과 무관하게 항상 표시(시각자료는 아래 본문 것만 렌더) */}
                  {s.summary && <SummaryCard summary={s.summary} />}
                  <MarkdownKatex body={body?.body_md ?? ""} />
                  {/* 섹션에 바인딩된 시각화(media) — sandbox iframe */}
                  {body?.media?.map((vizId) => {
                    const item = viz?.index.items.find((v) => v.id === vizId);
                    const html = viz?.assets[vizId];
                    if (!item || !html) return null;
                    return (
                      <VisualizationFrame key={vizId} item={item} html={html} />
                    );
                  })}
                  {/* 읽기 전용 예시 코드 셀 — depth 토글과 무관하게 항상 표시 */}
                  {s.code_illustration && (
                    <CodeIllustration code={s.code_illustration} />
                  )}
                </>
              )}
              {/* citations는 내부 검수·근거 추적용으로 데이터에만 보존 — 사용자에게 미표시(운영 결정 2026-07-05) */}
            </article>
          );
        })}

        {showResources && (
          <div className="border-t border-hairline pt-[18px]">
            <span className="inline-flex cursor-pointer items-center gap-[7px] rounded-md border border-hairline px-[15px] py-2.5 text-[13px] font-semibold text-ink">
              ↗ 관련 논문·자료 보기
            </span>
          </div>
        )}
      </div>
    </div>
  );
}

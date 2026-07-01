"use client";

import { useState } from "react";
import type { ConceptDoc, Depth } from "@/lib/types";
import { DepthToggle } from "./DepthToggle";
import { MarkdownKatex } from "./MarkdownKatex";

/**
 * Left pane (v2): stacked concept sections (no section-nav) + global Easy/Master
 * depth toggle. Master depth reveals citation lines.
 */
export function ConceptPane({ concept }: { concept: ConceptDoc }) {
  const [depth, setDepth] = useState<Depth>("easy");

  return (
    <div>
      <div className="sticky top-0 z-[2] flex items-center justify-between gap-3 border-b-2 border-ink bg-canvas px-0 pb-2.5 pt-0.5">
        <h2 className="m-0 text-[18px] font-bold text-ink">개념</h2>
        <DepthToggle depth={depth} onChange={setDepth} />
      </div>

      <div className="mt-[22px] flex flex-col gap-[30px]">
        {concept.sections.map((s, i) => {
          const body = s.depth[depth];
          const citations = depth === "master" ? body?.citations : undefined;
          return (
            <article key={s.id}>
              <h3 className="mb-3 mt-0 text-[20px] font-bold text-ink">
                {i + 1}. {s.title}
              </h3>
              <MarkdownKatex body={body?.body_md ?? ""} />
              {citations && citations.length > 0 && (
                <p className="mt-3 text-[12px] text-faint">
                  참고 문헌: {citations.join(" · ")}
                </p>
              )}
            </article>
          );
        })}

        <div className="border-t border-hairline pt-[18px]">
          <span className="inline-flex cursor-pointer items-center gap-[7px] rounded-md border border-hairline px-[15px] py-2.5 text-[13px] font-semibold text-ink">
            ↗ 관련 논문·자료 보기
          </span>
        </div>
      </div>
    </div>
  );
}

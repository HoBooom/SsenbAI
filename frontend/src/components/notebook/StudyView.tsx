"use client";

import type { Framework, Notebook } from "@/lib/types";
import { classifyOutput } from "@/lib/verify";
import { MarkdownKatex } from "@/components/concept/MarkdownKatex";
import { PyCode, DictHintBadge } from "./PyCode";

const OUT_LABEL: Record<string, string> = {
  stream: "Out (stdout)",
  table: "Out (표)",
  chart: "Out (차트)",
  error: "Out (에러 트레이스백)",
};

/**
 * STUDY mode (v2): read the completed solutions cell-by-cell (Jupyter In/Out),
 * before switching to block placement. Uses the easy variant's full_solution.
 */
export function StudyView({
  notebook,
  framework,
  onGoProblem,
}: {
  notebook: Notebook;
  framework: Framework;
  onGoProblem: () => void;
}) {
  let inCounter = 0;

  return (
    <div className="mt-5">
      <p className="mb-[18px] text-[14px] leading-relaxed text-muted">
        완성된 코드를 셀 단위로 읽으며 흐름을 익히세요. 다 이해했다면 아래{" "}
        <span className="font-bold text-primary">문제 풀기</span>로 넘어가 직접
        블록을 배치합니다.
      </p>

      <div className="flex flex-col gap-[18px]">
        {notebook.cells.map((cell) => {
          if (cell.type === "markdown") {
            return (
              <div
                key={cell.id}
                className="rounded-card border border-hairline bg-surface-muted px-5 py-[18px]"
              >
                <MarkdownKatex body={cell.source} />
              </div>
            );
          }
          const variant = cell.frameworks[framework].variants.easy;
          const out = variant.static_output;
          const type = classifyOutput(out, cell.intentional_error);
          const isError = type === "error";
          inCounter += 1;
          return (
            <div key={cell.id} className="flex items-start gap-3.5">
              <span className="w-[52px] shrink-0 pt-[3px] font-mono text-[12px] text-faint">
                In [{inCounter}]
              </span>
              <div className="min-w-0 flex-1">
                <p className="mb-2 text-[13px] leading-snug text-muted">
                  {cell.learning_objective}
                </p>
                <div className="relative rounded-md border border-hairline bg-surface-code p-3.5">
                  <DictHintBadge code={variant.full_solution} className="absolute -top-2.5 right-3 z-[1]" />
                  <PyCode code={variant.full_solution} />
                </div>
                {out && (
                  <div
                    className={`mt-2 rounded-md border p-3 ${
                      isError ? "border-err-border bg-err-surface" : "border-hairline bg-canvas"
                    }`}
                  >
                    <p className="mb-1.5 text-[11px] text-faint">{OUT_LABEL[type]}</p>
                    <pre
                      className={`ssb-scroll m-0 overflow-x-auto whitespace-pre-wrap font-mono text-[12px] leading-relaxed ${
                        isError ? "text-err" : "text-secondary"
                      }`}
                    >
                      {out}
                    </pre>
                  </div>
                )}
              </div>
            </div>
          );
        })}
      </div>

      <div className="mt-[26px] flex flex-wrap items-center justify-between gap-3.5 border-t border-hairline pt-5">
        <span className="text-[13px] text-faint">
          코드를 다 읽었다면 이제 직접 풀어볼 차례예요.
        </span>
        <button
          onClick={onGoProblem}
          className="rounded-md bg-primary px-[26px] py-3 text-[16px] font-bold text-on-dark transition-transform duration-100 active:scale-95"
        >
          문제 풀기 →
        </button>
      </div>
    </div>
  );
}

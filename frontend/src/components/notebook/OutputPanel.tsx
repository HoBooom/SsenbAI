"use client";

import type { OutputType } from "@/lib/types";
import { classifyOutput } from "@/lib/verify";

const TYPE_LABEL: Record<OutputType, string> = {
  stream: "출력 (stdout)",
  table: "출력 (표)",
  chart: "출력 (차트)",
  error: "출력 (에러 트레이스백)",
};

/**
 * static_output renderer. Visibility follows reveal_on_complete:
 *   false (easy)       -> always visible
 *   true (medium/hard) -> visible only once the placement is correct.
 */
export function OutputPanel({
  staticOutput,
  revealOnComplete,
  correct,
  intentionalError,
}: {
  staticOutput: string;
  revealOnComplete: boolean;
  correct: boolean;
  intentionalError: boolean;
}) {
  const visible = revealOnComplete === false || correct;
  const type = classifyOutput(staticOutput, intentionalError);

  if (!visible) {
    return (
      <div className="rounded-md border border-dashed border-hairline bg-surface-muted p-3.5">
        <p className="m-0 text-[12px] text-faint">
          정답 블록을 모두 배치하면 기대 출력이 공개됩니다.
        </p>
      </div>
    );
  }

  const isError = type === "error";

  return (
    <div
      className={`rounded-md border p-3.5 ${
        isError ? "border-err-border bg-err-surface" : "border-hairline bg-canvas"
      }`}
    >
      <p className="mb-2 text-[12px] text-faint">{TYPE_LABEL[type]}</p>
      <pre
        className={`ssb-scroll m-0 overflow-x-auto whitespace-pre-wrap font-mono text-[12.5px] leading-relaxed ${
          isError ? "text-err" : "text-secondary"
        }`}
      >
        {staticOutput}
      </pre>
    </div>
  );
}

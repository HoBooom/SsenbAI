"use client";

import { CellOutput } from "./CellOutput";

/**
 * static_output renderer (문제 풀기 모드). Visibility follows reveal_on_complete:
 *   false (easy)       -> always visible
 *   true (medium/hard) -> visible only once the placement is correct.
 * 실제 렌더는 공용 CellOutput — 팔레트·버튼이 코드와 출력 사이에 있어
 * 프레임으로 못 묶으므로 standalone(단독 잉크 프레임)으로 쓴다.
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
  // 출력 없는 셀은 "공개 대기" 안내도 띄우지 않는다 — 공개할 것이 없다.
  if (!staticOutput.trim()) return null;

  const visible = revealOnComplete === false || correct;

  if (!visible) {
    return (
      <div className="rounded-slot border border-dashed border-faint bg-surface-muted px-3.5 py-3">
        <p className="m-0 text-[12px] font-semibold text-muted">
          정답 블록을 모두 배치하면 기대 출력이 공개됩니다.
        </p>
      </div>
    );
  }

  return (
    <CellOutput
      output={staticOutput}
      intentionalError={intentionalError}
      variant="standalone"
    />
  );
}

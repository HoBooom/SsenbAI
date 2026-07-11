"use client";

import { useConceptEdit } from "./ConceptEditContext";

/**
 * 편집 모드에서 "원본(1차 잠금)" 필드(formula.katex·code.code·visual.viz)에 다는
 * 작은 표시. 비편집 모드에선 아무것도 렌더하지 않아 학습자 화면 무변경.
 */
export function LockBadge({ label = "원본" }: { label?: string }) {
  const { editing } = useConceptEdit();
  if (!editing) return null;
  return (
    <span className="pointer-events-none absolute right-2 top-2 z-[1] inline-flex items-center gap-1 rounded-pill border border-hairline bg-canvas px-2 py-0.5 text-[10px] font-semibold text-faint">
      <span aria-hidden>🔒</span>
      {label}
    </span>
  );
}

"use client";

import type { ReactNode } from "react";
import type { SlotResult } from "@/lib/types";
import type { DropPosition } from "@/lib/cell";
import { useConceptEdit } from "@/components/lesson/edit/ConceptEditContext";
import { LockBadge } from "@/components/lesson/edit/LockBadge";

type Mode = "inline" | "whole";

interface CodeSkeletonProps {
  fullSolution: string;
  positions: DropPosition[];
  placements: (string | null)[];
  slotResults: SlotResult[] | null;
  mode: Mode;
  onSlotClick: (index: number) => void;
}

/**
 * Read-only code skeleton with a custom slot interaction layer (NOT an editor).
 *  - inline mode (easy/medium): blanks interleaved within the code.
 *  - whole mode (hard): ordered block slots reconstruct the whole cell.
 */
export function CodeSkeleton({
  fullSolution,
  positions,
  placements,
  slotResults,
  mode,
  onSlotClick,
}: CodeSkeletonProps) {
  // 편집 모드에서는 배치 조작을 막는다(계약 §6.2) — 편집 중 슬롯을 건드리는 것은
  // 의미가 없고 오조작만 유발한다. 코드·빈칸은 잠금 필드이므로 배지도 여기 하나만
  // 붙인다(problem 모드에서 셀당 배지 1개 원칙, 계약 §1.3).
  const { editing } = useConceptEdit();
  const click = editing ? () => {} : onSlotClick;

  if (mode === "whole") {
    return (
      // 출력 프레임(CellOutput)과 같은 잉크 테두리 — 코드↔출력이 한 실행 단위로 읽힌다
      <div className="relative rounded-slot border border-muted bg-canvas p-3">
        <LockBadge label="코드 원본" />
        <p className="mb-2.5 text-[12px] text-faint">
          블록을 올바른 순서로 배치해 셀 전체를 재구성하세요.
        </p>
        <div className="flex flex-col gap-2">
          {positions.map((_, i) => (
            <SlotBox
              key={i}
              index={i}
              value={placements[i]}
              result={slotResults?.[i] ?? null}
              onClick={() => click(i)}
              locked={editing}
              block
              ordinal={i + 1}
            />
          ))}
        </div>
      </div>
    );
  }

  const segments = buildSegments(fullSolution, positions);

  return (
    <pre className="ssb-scroll relative m-0 min-w-0 overflow-x-auto rounded-slot border border-muted bg-canvas p-3.5 font-mono text-[12.5px] leading-[1.7] text-ink">
      <LockBadge label="코드 원본" />
      {segments.map((seg, i) =>
        seg.type === "text" ? (
          <span key={i}>{seg.text}</span>
        ) : (
          <SlotBox
            key={i}
            index={seg.index}
            value={placements[seg.index]}
            result={slotResults?.[seg.index] ?? null}
            onClick={() => click(seg.index)}
            locked={editing}
          />
        )
      )}
    </pre>
  );
}

type Segment = { type: "text"; text: string } | { type: "slot"; index: number };

function buildSegments(full: string, positions: DropPosition[]): Segment[] {
  const segs: Segment[] = [];
  let cursor = 0;
  positions.forEach((pos, idx) => {
    const at = full.indexOf(pos.expected, cursor);
    if (at === -1) {
      segs.push({ type: "slot", index: idx });
      return;
    }
    if (at > cursor) segs.push({ type: "text", text: full.slice(cursor, at) });
    segs.push({ type: "slot", index: idx });
    cursor = at + pos.expected.length;
  });
  if (cursor < full.length) segs.push({ type: "text", text: full.slice(cursor) });
  return segs;
}

function SlotBox({
  index,
  value,
  result,
  onClick,
  locked = false,
  block = false,
  ordinal,
}: {
  index: number;
  value: string | null;
  result: SlotResult | null;
  onClick: () => void;
  /** 편집 모드 — 클릭 비활성화 */
  locked?: boolean;
  block?: boolean;
  ordinal?: number;
}): ReactNode {
  const filled = value !== null;
  const judged = filled && result !== null;
  const correct = judged && result!.correct;
  const incorrect = judged && !result!.correct;

  let tone = "border-dashed border-primary text-primary"; // empty
  if (correct) tone = "border-primary bg-accent-surface text-ink";
  else if (incorrect) tone = "border-ink bg-surface-muted text-ink";
  else if (filled) tone = "border-primary bg-canvas text-ink";

  const common =
    "align-top rounded-slot border px-2 py-1 font-mono text-[12.5px] transition-transform duration-100 active:scale-95";

  if (block) {
    return (
      <button
        onClick={onClick}
        disabled={locked}
        className={`flex w-full items-start gap-2 text-left ${common} ${tone} ${locked ? "cursor-default active:scale-100" : ""}`}
      >
        <span className="shrink-0 text-[11px] text-faint">{ordinal}.</span>
        {filled ? (
          <span className="whitespace-pre-wrap">{value}</span>
        ) : (
          <span className="text-[12px]">여기에 블록을 배치</span>
        )}
        {incorrect && (
          <span className="ml-auto shrink-0 text-[11px]">오답 · 클릭해 제거</span>
        )}
      </button>
    );
  }

  return (
    <button
      onClick={onClick}
      disabled={locked}
      className={`mx-0.5 inline-flex ${common} ${tone} ${locked ? "cursor-default active:scale-100" : ""}`}
      aria-label={`빈칸 ${index + 1}`}
    >
      {filled ? value : <span className="text-[11.5px]">⬚ 빈칸</span>}
    </button>
  );
}

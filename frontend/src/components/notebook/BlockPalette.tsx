"use client";

import { useConceptEdit } from "@/components/lesson/edit/ConceptEditContext";
import { CodeTokens } from "./PyCode";

export interface PaletteItem {
  id: number;
  value: string;
}

/**
 * Bottom code-block palette. Clicking a block places it into the next empty
 * slot; placed blocks leave the palette. Distractors appear in medium only.
 */
export function BlockPalette({
  items,
  usedIds,
  hasDistractors,
  onPick,
}: {
  items: PaletteItem[];
  usedIds: Set<number>;
  hasDistractors: boolean;
  onPick: (id: number) => void;
}) {
  // 편집 모드에서는 블록 배치를 막는다(계약 §6.2). 배지는 붙이지 않는다 —
  // 셀당 배지 1개 원칙에 따라 problem 모드의 배지는 CodeSkeleton이 소유한다(§1.3).
  const { editing } = useConceptEdit();
  const available = items.filter((it) => !usedIds.has(it.id));

  return (
    <div className="rounded-slot border border-hairline bg-surface-muted p-3.5">
      <div className="mb-2.5 flex items-center justify-between gap-2">
        <p className="m-0 text-[12px] text-faint">코드 블록 팔레트</p>
        <p className="m-0 text-[12px] text-faint">
          {hasDistractors ? "오답 블록 포함 (medium)" : "정답 블록만"}
        </p>
      </div>
      {available.length === 0 ? (
        <p className="m-0 text-[12px] text-faint">
          모든 블록을 배치했습니다. 슬롯을 클릭하면 다시 꺼낼 수 있습니다.
        </p>
      ) : (
        <div className="flex flex-wrap gap-2">
          {available.map((it) => (
            <button
              key={it.id}
              onClick={() => onPick(it.id)}
              disabled={editing}
              className={`max-w-full rounded-sm border border-hairline bg-canvas px-[11px] py-2 text-left font-mono text-[12.5px] text-ink transition-transform duration-100 ${
                editing ? "cursor-default opacity-60" : "hover:border-primary active:scale-95"
              }`}
            >
              {/* 팔레트에 놓인 것도 코드다 — 본문·빈칸과 같은 구문 색을 입혀야
                  어느 조각이 어디에 들어갈지 눈으로 짝지을 수 있다(2026-08-06). */}
              <span className="whitespace-pre-wrap">
                <CodeTokens code={it.value} />
              </span>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}

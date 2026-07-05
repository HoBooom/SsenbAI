"use client";

import { useMemo, useState } from "react";
import type {
  BlockVerifyResponse,
  CodeCell,
  Difficulty,
  Framework,
} from "@/lib/types";
import {
  getPaletteBlocks,
  getPositions,
  hashString,
  isWholeCell,
  seededShuffle,
} from "@/lib/cell";
import { putProgress, verifyCell } from "@/lib/api";
import { CodeSkeleton } from "./CodeSkeleton";
import { BlockPalette, type PaletteItem } from "./BlockPalette";
import { OutputPanel } from "./OutputPanel";

type Placement = { value: string; paletteId: number } | null;

interface BlockCellProps {
  notebookId: string;
  cell: CodeCell;
  framework: Framework;
  difficulty: Difficulty;
  index: number;
  onSolved: (cellId: string) => void;
}

export function BlockCell({
  notebookId,
  cell,
  framework,
  difficulty,
  index,
  onSolved,
}: BlockCellProps) {
  const variant = cell.frameworks[framework].variants[difficulty];
  const positions = useMemo(() => getPositions(variant), [variant]);
  const whole = isWholeCell(variant);
  const hasDistractors = difficulty === "medium" && !!variant.distractors?.length;

  const palette: PaletteItem[] = useMemo(() => {
    const values = getPaletteBlocks(variant, difficulty);
    const seed = hashString(`${cell.id}:${framework}:${difficulty}`);
    return seededShuffle(values, seed).map((value, id) => ({ id, value }));
  }, [variant, difficulty, cell.id, framework]);

  const [placements, setPlacements] = useState<Placement[]>(
    Array(positions.length).fill(null)
  );
  const [result, setResult] = useState<BlockVerifyResponse | null>(null);
  const [verifying, setVerifying] = useState(false);

  const usedIds = useMemo(
    () =>
      new Set(
        placements
          .filter((p): p is NonNullable<Placement> => p !== null)
          .map((p) => p.paletteId)
      ),
    [placements]
  );

  const allFilled = placements.every((p) => p !== null);

  async function runVerify(next: Placement[]) {
    setVerifying(true);
    try {
      const res = await verifyCell({
        notebook_id: notebookId,
        cell_id: cell.id,
        framework,
        difficulty,
        placements: next.map((p) => p?.value ?? ""),
      });
      setResult(res);
      if (res.correct) {
        onSolved(cell.id);
        // api-mode progress sync (no-op in mock mode; failures are silent).
        void putProgress({
          lesson_id: notebookId,
          cell_id: cell.id,
          framework,
          difficulty,
          correct: true,
        });
      }
    } finally {
      setVerifying(false);
    }
  }

  function handlePick(id: number) {
    const firstEmpty = placements.findIndex((p) => p === null);
    if (firstEmpty === -1) return;
    const item = palette.find((it) => it.id === id);
    if (!item) return;
    const next = [...placements];
    next[firstEmpty] = { value: item.value, paletteId: id };
    setPlacements(next);
    setResult(null);
    if (next.every((p) => p !== null)) void runVerify(next);
  }

  function handleSlotClick(idx: number) {
    if (placements[idx] === null) return;
    const next = [...placements];
    next[idx] = null;
    setPlacements(next);
    setResult(null);
  }

  function reset() {
    setPlacements(Array(positions.length).fill(null));
    setResult(null);
  }

  const status = result?.correct
    ? { label: "정답", cls: "border-primary bg-primary text-on-dark" }
    : result
      ? { label: "오답 · 다시 시도", cls: "border-ink bg-canvas text-ink" }
      : allFilled
        ? { label: "확인 중", cls: "border-hairline bg-canvas text-faint" }
        : placements.some((p) => p !== null)
          ? { label: "배치 중", cls: "border-hairline bg-canvas text-faint" }
          : { label: "대기", cls: "border-hairline bg-canvas text-faint" };

  return (
    <div className="rounded-lg border border-hairline bg-canvas p-5">
      <div className="mb-3 flex items-center justify-between gap-2.5">
        <div className="flex flex-wrap items-center gap-2.5">
          <span className="text-[12px] text-faint">셀 {index + 1}</span>
          <code className="font-mono text-[12px] text-faint">{cell.id}</code>
          {cell.intentional_error && (
            <span className="rounded-pill border border-hairline px-2.5 py-0.5 text-[11px] text-faint">
              의도적 에러 셀
            </span>
          )}
        </div>
        <span
          className={`shrink-0 rounded-pill border px-[11px] py-[3px] text-[12px] ${status.cls}`}
        >
          {status.label}
        </span>
      </div>

      <p className="mb-3 text-[14px] leading-snug text-secondary">
        {cell.learning_objective}
      </p>

      <CodeSkeleton
        fullSolution={variant.full_solution}
        positions={positions}
        placements={placements.map((p) => p?.value ?? null)}
        slotResults={result?.slot_results ?? null}
        mode={whole ? "whole" : "inline"}
        onSlotClick={handleSlotClick}
      />

      {variant.hints && variant.hints.length > 0 && (
        <ul className="mt-3 flex list-none flex-col gap-1 p-0">
          {variant.hints.map((h, i) => (
            <li key={i} className="text-[12px] text-faint">
              힌트: {h}
            </li>
          ))}
        </ul>
      )}

      <div className="mt-3.5">
        <BlockPalette
          items={palette}
          usedIds={usedIds}
          hasDistractors={hasDistractors}
          onPick={handlePick}
        />
      </div>

      <div className="mt-3 flex flex-wrap items-center gap-3">
        <button
          onClick={reset}
          disabled={verifying}
          className="rounded-sm bg-ink px-[15px] py-2 text-[13px] text-on-dark transition-transform duration-100 active:scale-95 disabled:opacity-40"
        >
          다시 풀기
        </button>
        {result && !result.correct && (
          <span className="text-[12px] text-faint">
            틀린 블록을 클릭해 빼고 다시 배치하세요.
          </span>
        )}
        {result?.correct && (
          <span className="text-[12px] text-primary">
            결정론 검증 통과 · llm_cost ${result.meta.llm_cost_usd.toFixed(2)}
          </span>
        )}
      </div>

      <div className="mt-3.5">
        <OutputPanel
          staticOutput={variant.static_output}
          revealOnComplete={variant.reveal_on_complete}
          correct={!!result?.correct}
          intentionalError={cell.intentional_error}
        />
      </div>
    </div>
  );
}

"use client";

import { useMemo, useState } from "react";
import type {
  BlockVerifyResponse,
  CodeCell,
  Difficulty,
  Implementation,
} from "@/lib/types";
import {
  getPaletteBlocks,
  getPositions,
  hashString,
  isFallbackVariant,
  isWholeCell,
  resolveVariant,
  seededShuffle,
} from "@/lib/cell";
import { putProgress, verifyCell } from "@/lib/api";
import { resolveOutputs } from "@/lib/verify";
import { useConceptEdit } from "@/components/lesson/edit/ConceptEditContext";
import { EditableText } from "@/components/lesson/edit/EditableText";
import { EditableHints } from "@/components/lesson/edit/EditableHints";
import { hintsPathBase, objectivePath } from "@/components/lesson/edit/notebookPaths";
import { useNotebookEditOps } from "./NotebookEditContext";
import { CodeSkeleton } from "./CodeSkeleton";
import { BlockPalette, type PaletteItem } from "./BlockPalette";
import { OutputPanel } from "./OutputPanel";
import { ImplementationTabs } from "./ImplementationTabs";

type Placement = { value: string; paletteId: number } | null;

interface BlockCellProps {
  notebookId: string;
  cell: CodeCell;
  /** 현재 선택된 구현 — implementations[activeImplIndex] */
  implementation: Implementation;
  /** 이 셀의 렌더 대상 구현 전체(탭 목록). archived는 포함되지 않는다. */
  implementations: Implementation[];
  activeImplIndex: number;
  onPickImpl: (index: number) => void;
  difficulty: Difficulty;
  index: number;
  onSolved: (cellId: string) => void;
}

export function BlockCell({
  notebookId,
  cell,
  implementation,
  implementations,
  activeImplIndex,
  onPickImpl,
  difficulty,
  index,
  onSolved,
}: BlockCellProps) {
  const { editing } = useConceptEdit();
  const ops = useNotebookEditOps();
  const variant = resolveVariant(implementation, difficulty);
  const fallback = isFallbackVariant(implementation, difficulty);
  // 미저작 난이도는 폴백 변형을 서빙한다(resolveVariant — medium→easy 순). 편집 경로는
  // **실제로 렌더 중인 변형**을 가리켜야 한다 — difficulty를 그대로 쓰면 존재하지 않는
  // 변형을 가리켜 힌트 편집분이 조용히 사라진다.
  const editDifficulty: Difficulty = fallback
    ? (["medium", "easy", "hard"] as const).find((d) => implementation.variants[d]) ??
      "medium"
    : difficulty;
  const positions = useMemo(() => getPositions(variant), [variant]);
  // typed `outputs` ↔ 레거시 `static_output` 정규화는 resolveOutputs 한 곳에서만(계약 §3.3).
  const outputItems = useMemo(
    () => resolveOutputs(variant, cell.intentional_error),
    [variant, cell.intentional_error]
  );
  const whole = isWholeCell(variant);
  const hasDistractors = difficulty === "medium" && !!variant.distractors?.length;

  const palette: PaletteItem[] = useMemo(() => {
    const values = getPaletteBlocks(variant, difficulty);
    // 셔플 시드는 stack 기준 — 배열 인덱스는 저작 순서가 바뀌면 변하지만
    // 셔플 배치는 안정적이어야 한다(계약 §5.5).
    const seed = hashString(`${cell.id}:${implementation.stack}:${difficulty}`);
    return seededShuffle(values, seed).map((value, id) => ({ id, value }));
  }, [variant, difficulty, cell.id, implementation.stack]);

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
        stack: implementation.stack,
        // 서버는 존재하는 변형의 난이도로 검증한다 — 미저작 난이도(폴백 렌더)를
        // 그대로 보내면 hard 외에는 404다(단일 구성 셀의 medium 요청 등).
        difficulty: fallback && difficulty !== "hard" ? editDifficulty : difficulty,
        placements: next.map((p) => p?.value ?? ""),
      });
      setResult(res);
      if (res.correct) {
        onSolved(cell.id);
        // api-mode progress sync (no-op in mock mode; failures are silent).
        void putProgress({
          lesson_id: notebookId,
          cell_id: cell.id,
          stack: implementation.stack,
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
    <div className="rounded-slot border border-hairline bg-canvas p-5">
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
        <div className="flex shrink-0 items-center gap-2.5">
          <ImplementationTabs
            implementations={implementations}
            activeIndex={activeImplIndex}
            onChange={onPickImpl}
          />
          <span
            className={`shrink-0 rounded-pill border px-[11px] py-[3px] text-[12px] ${status.cls}`}
          >
            {status.label}
          </span>
        </div>
      </div>

      <p className="mb-3 text-[14px] leading-snug text-secondary">
        <EditableText
          path={objectivePath(cell.id)}
          value={cell.learning_objective}
          ariaLabel={`${cell.id} 학습 목표 편집`}
        />
      </p>

      {fallback && (
        <p className="mb-3 text-[12px] text-faint">
          이 구현은 원리 확인용이라 hard 대신 medium을 풉니다.
        </p>
      )}

      <CodeSkeleton
        fullSolution={variant.full_solution}
        positions={positions}
        placements={placements.map((p) => p?.value ?? null)}
        slotResults={result?.slot_results ?? null}
        mode={whole ? "whole" : "inline"}
        onSlotClick={handleSlotClick}
      />

      {/* 힌트는 표시 전용 목록이라 편집 가능(계약 §1.1) — verify.ts는 hints를 읽지 않는다.
          힌트 경로는 변형(구현 stack × 난이도) 단위다. */}
      <EditableHints
        hints={variant.hints}
        pathBase={hintsPathBase(cell.id, implementation.stack, editDifficulty)}
        onAdd={
          ops ? () => ops.addHint(cell.id, implementation.stack, editDifficulty) : undefined
        }
        onRemove={
          ops
            ? (i) => ops.removeHint(cell.id, implementation.stack, editDifficulty, i)
            : undefined
        }
      />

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
          disabled={verifying || editing}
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
          items={outputItems}
          lessonId={notebookId}
          revealOnComplete={variant.reveal_on_complete}
          correct={!!result?.correct}
        />
      </div>
    </div>
  );
}

"use client";

import { useMemo, useState } from "react";
import type { CodeCell, Difficulty, Framework, Notebook } from "@/lib/types";
import { GraduationBar } from "./GraduationBar";
import { BlockCell } from "./BlockCell";
import { MarkdownKatex } from "@/components/concept/MarkdownKatex";

const NEXT: Record<Difficulty, Difficulty | null> = {
  easy: "medium",
  medium: "hard",
  hard: null,
};

/**
 * PROBLEM mode body: system-driven graduation bar + block-placement cells.
 * Framework is owned by the parent PracticePane (shared with study mode).
 */
export function ProblemView({
  notebookId,
  notebook,
  framework,
  onGoStudy,
}: {
  notebookId: string;
  notebook: Notebook;
  framework: Framework;
  onGoStudy: () => void;
}) {
  const [active, setActive] = useState<Difficulty>("easy");
  const [unlocked, setUnlocked] = useState<Set<Difficulty>>(
    () => new Set<Difficulty>(["easy"])
  );
  const [solved, setSolved] = useState<Record<Difficulty, Set<string>>>(() => ({
    easy: new Set(),
    medium: new Set(),
    hard: new Set(),
  }));

  const codeCells = useMemo(
    () => notebook.cells.filter((c): c is CodeCell => c.type === "code"),
    [notebook]
  );
  const total = codeCells.length;
  const solvedCount = solved[active].size;

  function handleSolved(cellId: string) {
    setSolved((prev) => {
      const nextSet = new Set(prev[active]);
      nextSet.add(cellId);
      const next = { ...prev, [active]: nextSet };
      if (nextSet.size >= total) {
        const nd = NEXT[active];
        if (nd) setUnlocked((u) => new Set(u).add(nd));
      }
      return next;
    });
  }

  return (
    <div className="mt-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <button
          onClick={onGoStudy}
          className="rounded-md border border-hairline bg-canvas px-3.5 py-2 text-[13px] font-semibold text-ink transition-transform duration-100 active:scale-95"
        >
          ← 코드 학습으로
        </button>
        <span className="text-[13px] text-faint">
          {solvedCount}/{total} 해결
        </span>
      </div>

      <div className="mt-3.5 rounded-card border border-hairline bg-canvas px-4 py-3.5">
        <GraduationBar
          active={active}
          unlocked={unlocked}
          solvedCount={solvedCount}
          totalCount={total}
          onSelect={setActive}
        />
      </div>

      <div className="mt-[18px] flex min-w-0 flex-col gap-5">
        {notebook.cells.map((cell) => {
          if (cell.type === "markdown") {
            return (
              <div
                key={cell.id}
                className="rounded-lg border border-hairline bg-surface-muted px-6 py-[22px]"
              >
                <MarkdownKatex body={cell.source} />
              </div>
            );
          }
          const codeIndex = codeCells.findIndex((c) => c.id === cell.id);
          return (
            <BlockCell
              key={`${cell.id}:${framework}:${active}`}
              notebookId={notebookId}
              cell={cell}
              framework={framework}
              difficulty={active}
              index={codeIndex}
              onSolved={handleSolved}
            />
          );
        })}
      </div>
    </div>
  );
}

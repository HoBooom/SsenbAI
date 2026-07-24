"use client";

import { Fragment, useMemo, useState } from "react";
import type { CodeCell, Difficulty, Notebook } from "@/lib/types";
import { GraduationBar } from "./GraduationBar";
import { BlockCell } from "./BlockCell";
import { AddMarkdownRow, MarkdownCellBlock } from "./MarkdownCellBlock";

const NEXT: Record<Difficulty, Difficulty | null> = {
  easy: "medium",
  medium: "hard",
  hard: null,
};

/**
 * PROBLEM mode body: system-driven graduation bar + block-placement cells.
 * 구현 선택은 셀별이며 부모 PracticePane이 보관한다(study 모드와 공유).
 * 졸업 축(solved/unlocked/NEXT)은 구현과 무관 — 어느 구현으로 풀든 그 셀은
 * 해당 난이도에서 solved다(계약 §5.4).
 */
export function ProblemView({
  notebookId,
  notebook,
  implByCell,
  onPickImpl,
  onGoStudy,
}: {
  notebookId: string;
  notebook: Notebook;
  implByCell: Record<string, number>;
  onPickImpl: (cellId: string, index: number) => void;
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

  // 단일 구성 노트북(ML 트랙, 2026-07-24): 모든 셀이 변형 1개면 난이도 축이
  // 없다 — 졸업 바를 숨기고 한 회차로 완결한다(active는 easy 고정, 서빙은
  // resolveVariant 폴백이 보장).
  const hasGraduation = useMemo(
    () =>
      codeCells.some((c) =>
        c.implementations.some((i) => Object.keys(i.variants).length > 1)
      ),
    [codeCells]
  );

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
    <div>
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

      {hasGraduation && (
        <div className="mt-3.5 rounded-slot border border-hairline bg-canvas px-4 py-3.5">
          <GraduationBar
            active={active}
            unlocked={unlocked}
            solvedCount={solvedCount}
            totalCount={total}
            onSelect={setActive}
          />
        </div>
      )}

      <div className="mt-[18px] flex min-w-0 flex-col gap-5">
        <AddMarkdownRow afterCellId={null} className="px-1" />
        {notebook.cells.map((cell) => {
          if (cell.type === "markdown") {
            // 마크다운 셀 = 시트 위 산문(주피터 렌더 관례 — 코드 학습 모드와 동일 문법).
            // MarkdownCellBlock을 study 모드와 공유해 registry 경로를 일치시킨다(계약 §6.3).
            return (
              <Fragment key={cell.id}>
                <MarkdownCellBlock cell={cell} className="px-1" />
                <AddMarkdownRow afterCellId={cell.id} className="px-1" />
              </Fragment>
            );
          }
          const codeIndex = codeCells.findIndex((c) => c.id === cell.id);
          // archived_implementations는 렌더 대상이 아니다. 미지정·범위 밖은 0.
          const picked = implByCell[cell.id] ?? 0;
          const implIndex = cell.implementations[picked] ? picked : 0;
          return (
            // 구현/난이도 전환 시 배치 상태·검증 결과가 리셋되도록 key에 남긴다.
            <Fragment key={`${cell.id}:${implIndex}:${active}`}>
            <BlockCell
              notebookId={notebookId}
              cell={cell}
              implementation={cell.implementations[implIndex]}
              implementations={cell.implementations}
              activeImplIndex={implIndex}
              onPickImpl={(i) => onPickImpl(cell.id, i)}
              difficulty={active}
              index={codeIndex}
              onSolved={handleSolved}
            />
            <AddMarkdownRow afterCellId={cell.id} className="px-1" />
            </Fragment>
          );
        })}
      </div>
    </div>
  );
}

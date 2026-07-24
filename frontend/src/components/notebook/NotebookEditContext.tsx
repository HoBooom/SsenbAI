"use client";

import { createContext, useContext, type ReactNode } from "react";
import type { Difficulty, Stack } from "@/lib/types";

/**
 * 노트북 **구조** 편집 연산 (계약 notebook-inline-edit §1.1의 "편집 가능(조건부)" 범위).
 *
 * 값 편집(source·learning_objective·hints 텍스트)은 `ConceptEditContext`의 registry가
 * 담당하고, 여기서는 목록이 바뀌는 연산만 다룬다. 두 축을 나눈 이유: 구조가 바뀌면
 * 인덱스 기반 registry 경로가 어긋나므로, 상위(SectionView)가 registry를 초안에 flush한
 * 뒤 서브트리를 재마운트시켜야 안전하다 — 그 조율은 상위만 할 수 있다.
 *
 * **코드 셀의 집합·상대 순서는 잠금**이라 여기에 대응 연산이 없다(계약 §1.1).
 * markdown 셀의 이동은 코드 셀들끼리의 상대 순서를 바꾸지 않으므로 허용된다.
 */
export interface NotebookEditOps {
  /** markdown 셀 삽입. `afterCellId === null`이면 실습 pane 맨 앞. */
  addMarkdownAfter: (afterCellId: string | null) => void;
  deleteMarkdown: (cellId: string) => void;
  /** 보이는(=이 절에 바인딩된) 이웃 셀과 자리 교환. dir: -1 위 / +1 아래. */
  moveMarkdown: (cellId: string, dir: -1 | 1) => void;
  addHint: (cellId: string, stack: Stack, difficulty: Difficulty) => void;
  removeHint: (
    cellId: string,
    stack: Stack,
    difficulty: Difficulty,
    index: number
  ) => void;
}

const Ctx = createContext<NotebookEditOps | null>(null);

/** 편집 모드가 아니면 null — 모든 소비자가 구조 UI를 렌더하지 않는다. */
export function useNotebookEditOps(): NotebookEditOps | null {
  return useContext(Ctx);
}

export function NotebookEditOpsProvider({
  ops,
  children,
}: {
  ops: NotebookEditOps | null;
  children: ReactNode;
}) {
  return <Ctx.Provider value={ops}>{children}</Ctx.Provider>;
}

"use client";

import { useMemo, useState, type MutableRefObject } from "react";
import type { CodeCell, Notebook, NotebookCell } from "@/lib/types";
import type { NotebookEditOps } from "./NotebookEditContext";
import { PyCode } from "./PyCode";
import { PracticePane } from "./PracticePane";

/**
 * 절(섹션) 단위 실습 pane — B안 계약 §2.
 *
 * concept.json 섹션의 `binds_cells`에 나열된 셀만 담은 부분 노트북을 만들어
 * 기존 PracticePane(코드 학습 ↔ 문제 풀기)에 그대로 넘긴다. 노트북 셀 순서를
 * 정본으로 삼으므로 binds_cells의 나열 순서에 의존하지 않는다.
 *
 * 위쪽에는 "선행 셀 접힘 컨텍스트"(계약 §2.2)를 둔다 — 현재 절의 첫 바인딩 셀보다
 * 앞에 오는 코드 셀들을 기본 접힘 읽기 전용으로 제공한다. 흐름형 노트북은 앞 셀의
 * 상태를 이어받으므로 이 맥락이 없으면 변수의 출처를 알 수 없다. 챕터 유형별
 * 분기는 두지 않는다(유형은 데이터에 없다).
 */
export function SectionPractice({
  notebookId,
  notebook,
  bindsCells,
  editing = false,
  registryRef,
  editOps = null,
  showProblemEntry = true,
}: {
  notebookId: string;
  notebook: Notebook;
  bindsCells: string[];
  /** 인라인 편집 — 그대로 PracticePane에 전달(계약 §6.1의 두 번째 Provider 설치 지점) */
  editing?: boolean;
  registryRef?: MutableRefObject<Map<string, () => string>>;
  editOps?: NotebookEditOps | null;
  /** 절 하단 점검 문제가 같은 코드를 다루면 study→problem 진입을 감춘다. */
  showProblemEntry?: boolean;
}) {
  const { sub, preceding } = useMemo(
    () => splitByBinding(notebook, bindsCells),
    [notebook, bindsCells]
  );

  if (sub.cells.length === 0) return null;

  // 접힘 컨텍스트는 PracticePane의 prelude로 넘겨 노트북 시트 안에 함께 놓는다
  // (데스크+시트 조립은 PracticePane이 담당 — 2026-07-20 보완).
  return (
    <PracticePane
      notebookId={notebookId}
      notebook={sub}
      prelude={preceding.length > 0 ? <PrecedingContext cells={preceding} /> : undefined}
      editing={editing}
      registryRef={registryRef}
      editOps={editOps}
      showProblemEntry={showProblemEntry}
    />
  );
}

/** 노트북을 (바인딩된 셀 부분 노트북, 첫 바인딩 셀 앞의 코드 셀들)로 나눈다. */
export function splitByBinding(
  notebook: Notebook,
  bindsCells: string[]
): { sub: Notebook; preceding: CodeCell[] } {
  const bound = new Set(bindsCells);
  const cells: NotebookCell[] = notebook.cells.filter((c) => bound.has(c.id));
  const firstIdx = notebook.cells.findIndex((c) => bound.has(c.id));
  const preceding =
    firstIdx > 0
      ? (notebook.cells.slice(0, firstIdx).filter((c) => c.type === "code") as CodeCell[])
      : [];
  return { sub: { schema_version: notebook.schema_version, cells }, preceding };
}

/** 기본 접힘 읽기 전용 선행 코드 — 펼치면 각 셀의 완성 코드(easy full_solution). */
function PrecedingContext({ cells }: { cells: CodeCell[] }) {
  const [open, setOpen] = useState(false);

  return (
    <div className="mb-5 rounded-slot border border-hairline bg-surface-muted">
      <button
        type="button"
        onClick={() => setOpen((v) => !v)}
        aria-expanded={open}
        className="flex w-full items-center gap-2 px-4 py-2.5 text-left text-[13px] font-medium text-secondary transition-colors hover:text-ink"
      >
        <span className="font-mono text-[11px] text-faint">{open ? "▾" : "▸"}</span>
        이전 단계 보기
        <span className="text-[12px] font-normal text-faint">
          앞 절에서 실행한 코드 {cells.length}개
        </span>
      </button>

      {open && (
        <div className="flex flex-col gap-3 border-t border-hairline px-4 py-3.5">
          <p className="text-[12.5px] leading-snug text-muted">
            이 절의 실습은 아래 코드가 이미 실행된 상태에서 이어집니다(읽기 전용).
          </p>
          {cells.map((cell) => {
            const impl = cell.implementations[0];
            const code = impl?.variants.easy.full_solution ?? "";
            return (
              <div key={cell.id}>
                <p className="mb-1.5 text-[12.5px] leading-snug text-muted">
                  {cell.learning_objective}
                </p>
                <div className="rounded-slot border border-hairline bg-surface-code p-3">
                  <PyCode code={code} interactive={false} />
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}

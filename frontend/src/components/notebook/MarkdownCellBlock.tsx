"use client";

import type { MarkdownCell } from "@/lib/types";
import { MarkdownKatex } from "@/components/concept/MarkdownKatex";
import { useConceptEdit } from "@/components/lesson/edit/ConceptEditContext";
import { EditableMarkdown } from "@/components/lesson/edit/EditableMarkdown";
import { sourcePath } from "@/components/lesson/edit/notebookPaths";
import { useNotebookEditOps } from "./NotebookEditContext";

/**
 * 노트북 markdown 셀 — study/problem **양쪽에서 같은 컴포넌트**로 렌더한다.
 *
 * 이것이 중요한 이유(계약 §6.3): registry 경로를 모드와 무관한 데이터 주소
 * (`cells.{cell_key}.source`)로 고정해야 모드 전환 시 편집분이 유실되지 않는다.
 * 두 뷰가 각자 EditableMarkdown을 부르면 경로가 갈라지기 쉬우므로 한 곳으로 모은다.
 * 모드별 차이는 바깥 여백(className)뿐이다.
 */
export function MarkdownCellBlock({
  cell,
  className,
}: {
  cell: MarkdownCell;
  className: string;
}) {
  const { editing } = useConceptEdit();
  const ops = useNotebookEditOps();

  if (!editing) {
    // 비편집 = 기존 렌더와 완전히 동일(학습자 화면 회귀 0)
    return (
      <div className={className}>
        <MarkdownKatex body={cell.source} />
      </div>
    );
  }

  return (
    <div className={`${className} group relative`}>
      {ops && (
        <div className="absolute -top-2 right-0 z-[2] flex items-center gap-1 opacity-0 transition-opacity focus-within:opacity-100 group-hover:opacity-100">
          <StructureButton
            title="위로 이동"
            onClick={() => ops.moveMarkdown(cell.id, -1)}
          >
            ↑
          </StructureButton>
          <StructureButton
            title="아래로 이동"
            onClick={() => ops.moveMarkdown(cell.id, 1)}
          >
            ↓
          </StructureButton>
          <StructureButton
            title="이 설명 셀 삭제"
            onClick={() => ops.deleteMarkdown(cell.id)}
          >
            ✕ 삭제
          </StructureButton>
        </div>
      )}
      <EditableMarkdown path={sourcePath(cell.id)} body={cell.source} />
    </div>
  );
}

/** 편집 모드에서만 보이는 "여기에 설명 셀 추가" 행. */
export function AddMarkdownRow({
  afterCellId,
  className = "",
}: {
  afterCellId: string | null;
  className?: string;
}) {
  const ops = useNotebookEditOps();
  if (!ops) return null;
  return (
    <div className={`group flex items-center gap-2 py-0.5 ${className}`}>
      <button
        type="button"
        onClick={() => ops.addMarkdownAfter(afterCellId)}
        className="rounded-[3px] border border-dashed border-border-input px-2 py-1 text-[11.5px] leading-none text-secondary opacity-0 transition-opacity hover:border-app-accent hover:text-app-accent focus:opacity-100 group-hover:opacity-100"
      >
        + 설명 추가
      </button>
      <span className="h-px flex-1 bg-hairline opacity-0 transition-opacity group-hover:opacity-100" />
    </div>
  );
}

function StructureButton({
  title,
  onClick,
  children,
}: {
  title: string;
  onClick: () => void;
  children: React.ReactNode;
}) {
  return (
    <button
      type="button"
      title={title}
      onClick={onClick}
      className="rounded-[3px] border border-hairline bg-canvas px-1.5 py-1 text-[11px] leading-none text-secondary transition-colors hover:bg-surface-muted hover:text-ink"
    >
      {children}
    </button>
  );
}

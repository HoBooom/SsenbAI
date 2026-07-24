"use client";

import { useConceptEdit } from "./ConceptEditContext";
import { EditableText } from "./EditableText";

/**
 * `hints[]` 목록 편집 (계약 §6.2) — 항목 추가·삭제·수정. 각 항목은 `EditableText`이며
 * registry 경로는 항목별(`...hints.{index}`)이다.
 *
 * 비편집 모드에서는 기존 BlockCell의 힌트 렌더와 **완전히 동일한 DOM**을 낸다
 * (학습자 화면 회귀 0). 힌트가 없고 편집 모드도 아니면 아무것도 렌더하지 않는다.
 *
 * 구조 변경(추가·삭제)은 콜백으로 상위(SectionView 초안)에 위임한다 — 인덱스 기반
 * 경로라 목록이 바뀌면 registry가 어긋나므로, 상위가 registry를 초안에 flush하고
 * 서브트리를 재마운트시키는 방식으로만 안전하게 처리할 수 있다.
 */
export function EditableHints({
  hints,
  pathBase,
  onAdd,
  onRemove,
}: {
  hints: string[] | undefined;
  /** `cells.{cell}.impl.{stack}.{difficulty}.hints` */
  pathBase: string;
  onAdd?: () => void;
  onRemove?: (index: number) => void;
}) {
  const { editing } = useConceptEdit();
  const list = hints ?? [];

  if (!editing) {
    if (list.length === 0) return null;
    return (
      <ul className="mt-3 flex list-none flex-col gap-1 p-0">
        {list.map((h, i) => (
          <li key={i} className="text-[12px] text-faint">
            힌트: {h}
          </li>
        ))}
      </ul>
    );
  }

  return (
    <div className="mt-3">
      <ul className="flex list-none flex-col gap-1.5 p-0">
        {list.map((h, i) => (
          <li key={i} className="flex items-start gap-2 text-[12px] text-faint">
            <span className="shrink-0 pt-1.5">힌트:</span>
            <span className="min-w-0 flex-1">
              <EditableText
                path={`${pathBase}.${i}`}
                value={h}
                ariaLabel={`힌트 ${i + 1} 편집`}
              />
            </span>
            {onRemove && (
              <button
                type="button"
                onClick={() => onRemove(i)}
                title="이 힌트 삭제"
                className="shrink-0 rounded-[3px] border border-border-input px-1.5 py-1 text-[11px] leading-none text-secondary transition-colors hover:bg-surface-muted hover:text-ink"
              >
                ✕
              </button>
            )}
          </li>
        ))}
      </ul>
      {onAdd && (
        <button
          type="button"
          onClick={onAdd}
          className="mt-1.5 rounded-[3px] border border-dashed border-border-input px-2 py-1 text-[11.5px] leading-none text-secondary transition-colors hover:border-app-accent hover:text-app-accent"
        >
          + 힌트 추가
        </button>
      )}
    </div>
  );
}

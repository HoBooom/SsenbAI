"use client";

import { createContext, useContext, useMemo, type ReactNode, type MutableRefObject } from "react";

/**
 * 인라인 편집 컨텍스트 (F-CONTENT-001 슬라이스1).
 *
 * SectionView가 편집 모드일 때만 Provider를 설치한다. 렌더 트리 하위의
 * 편집 대상 필드(EditableMarkdown·FormulaDisplay note/plain 등)는 `useConceptEdit()`로
 * `editing` 여부를 읽고, WYSIWYG 에디터를 마운트하며 자신의 현재 값 getter를
 * `register(path, getValue)`로 등록한다. 저장 시 SectionView가 registry를 훑어
 * path별 최신 값을 concept 사본에 반영한다.
 *
 * Provider가 없으면 기본값(editing=false, no-op)이라 학습자/다른 페이지 렌더는
 * 완전히 무변경(폴백 = 기존 MarkdownKatex 경로).
 */

export interface ConceptEditCtx {
  editing: boolean;
  /** 편집 대상 필드가 자신의 값 getter를 등록(경로는 섹션 기준 dot-path). */
  register: (path: string, getValue: () => string) => void;
  /**
   * `getValue`는 **해제하는 인스턴스가 등록했던 바로 그 getter**다(선택 인자).
   * 같은 경로를 두 인스턴스가 번갈아 쓰는 경우(노트북의 study↔problem 전환)에
   * "누가 해제하는지"를 구분하기 위해 필요하다 — React는 모드 전환 커밋에서 새
   * 인스턴스의 마운트를 옛 인스턴스의 언마운트보다 **먼저** 처리할 수 있어, 경로만
   * 보고 지우면 갓 등록된 새 getter를 지워 버린다.
   */
  unregister: (path: string, getValue?: () => string) => void;
  /**
   * 편집 중 값이 바뀔 때마다(디바운스) 호출한다. 이를 지원하는 registry는 값을 초안
   * 문서에 즉시 반영한다.
   *
   * 왜 언마운트 시점 스냅샷만으로는 부족한가: study↔problem 전환은 한 커밋에서
   * 새 서브트리 마운트와 옛 서브트리 삭제가 함께 일어나고, 새 인스턴스의 props는
   * 그 커밋 이전 렌더에서 확정된다. 즉 새 인스턴스는 **항상 옛 값으로 마운트**된다.
   * 게다가 개발 모드(StrictMode)는 새 인스턴스를 즉시 언마운트/재마운트하므로,
   * 그 옛 값이 스냅샷을 덮어써 편집분이 사라진다. 값을 입력 시점에 초안으로 흘려
   * 두면 새 인스턴스가 처음부터 올바른 값으로 마운트돼 경합 자체가 사라진다.
   */
  notify: (path: string, value: string) => void;
}

/**
 * 떠나는 인스턴스의 마지막 값을 넘겨받는 registry의 선택 훅(덕 타이핑).
 * 노트북 registry(`NotebookEditRegistry`)만 구현하며, 개념 registry(순수 Map)는
 * 구현하지 않으므로 아무 일도 일어나지 않는다.
 */
interface DraftBackedRegistry {
  commitValue(path: string, value: string): void;
}

function asDraftBacked(map: unknown): DraftBackedRegistry | null {
  return typeof (map as DraftBackedRegistry)?.commitValue === "function"
    ? (map as DraftBackedRegistry)
    : null;
}

const NOOP: ConceptEditCtx = {
  editing: false,
  register: () => {},
  unregister: () => {},
  notify: () => {},
};

const Ctx = createContext<ConceptEditCtx>(NOOP);

export function useConceptEdit(): ConceptEditCtx {
  return useContext(Ctx);
}

export function ConceptEditProvider({
  editing,
  registryRef,
  children,
}: {
  editing: boolean;
  /** path → 현재 markdown 값 getter. SectionView 소유 ref. */
  registryRef: MutableRefObject<Map<string, () => string>>;
  children: ReactNode;
}) {
  const value = useMemo<ConceptEditCtx>(
    () => ({
      editing,
      register: (path, getValue) => {
        registryRef.current.set(path, getValue);
      },
      unregister: (path, getValue) => {
        const map = registryRef.current;
        if (getValue && map.get(path) !== getValue) {
          // 이미 다른 인스턴스가 같은 경로를 선점했다 → registry 항목은 건드리지 않는다.
          // 다만 떠나는 인스턴스의 마지막 값을 버리면 편집분이 사라지므로, 지원하는
          // registry에는 그 값을 넘겨 초안에 커밋하게 한다.
          try {
            asDraftBacked(map)?.commitValue(path, getValue());
          } catch {
            /* 언마운트 잔재 — 무시 */
          }
          return;
        }
        map.delete(path);
      },
      notify: (path, value) => {
        asDraftBacked(registryRef.current)?.commitValue(path, value);
      },
    }),
    [editing, registryRef]
  );
  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

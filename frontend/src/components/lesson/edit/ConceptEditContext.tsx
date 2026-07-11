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
  unregister: (path: string) => void;
}

const NOOP: ConceptEditCtx = {
  editing: false,
  register: () => {},
  unregister: () => {},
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
      unregister: (path) => {
        registryRef.current.delete(path);
      },
    }),
    [editing, registryRef]
  );
  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

"use client";

import { useCallback, useState, type MutableRefObject, type ReactNode } from "react";
import type { Notebook } from "@/lib/types";
import { ConceptEditProvider } from "@/components/lesson/edit/ConceptEditContext";
import { NotebookEditOpsProvider, type NotebookEditOps } from "./NotebookEditContext";
import { NotebookDesk } from "./NotebookDesk";
import { StudyView } from "./StudyView";
import { ProblemView } from "./ProblemView";

type Mode = "study" | "problem";

/**
 * Right pane (v3): Study ↔ Problem mode switch.
 * Study = read full_solution + static_output; Problem = block placement.
 *
 * 워크스페이스 구조(2026-07-20 재보완): 데스크+시트(NotebookDesk)를 이 컴포넌트가
 * 직접 감는다. 모드 헤더("코드로 이해하기" / "실습 · 문제 풀기")는 **시트 안
 * 첫 요소**(사용자 결정) — 노트북 문서의 제목처럼 시트에 속한다. sticky는 하지
 * 않는다: 시트 안 sticky 흰 바는 스크롤 시 회색 데스크 위에 뜬 "흰 띠"로 다시
 * 보이는 구조라(직전 피드백의 재발), 문서 제목처럼 함께 스크롤되는 쪽이 자연스럽다.
 * 데스크 상단 회색 채움은 NotebookDesk의 패딩이 유지한다.
 *
 * 인라인 편집(F-CONTENT-001 슬라이스4): `editing`이 켜지면 **두 번째**
 * ConceptEditProvider 인스턴스를 이 서브트리에 설치한다. 좌측 개념 pane의 Provider와는
 * 서로 다른 서브트리 + 서로 다른 registryRef라 경로가 섞이지 않는다(계약 §6.1).
 * 편집 중에도 study ↔ problem 전환은 유지한다 — hints는 problem에서만, markdown·
 * learning_objective는 양쪽에서 보이므로 전환을 막으면 편집할 수 없는 필드가 생긴다.
 *
 * 구현(implementation) 선택은 셀별(cell-scoped)이다 — 셀마다 구현 개수·스택이
 * 다르므로 전역 축이 성립하지 않는다(계약 D5). 선택 상태는 여기서 보관해
 * study ↔ problem 모드 전환 간에도 유지된다. 미지정 셀은 인덱스 0.
 */
export function PracticePane({
  notebookId,
  notebook,
  prelude,
  editing = false,
  registryRef,
  editOps = null,
  showProblemEntry = true,
}: {
  notebookId: string;
  notebook: Notebook;
  /** 시트 안, 셀들 위에 놓이는 컨텍스트(예: 절 페이지의 "이전 단계 보기" 접힘) */
  prelude?: ReactNode;
  /** 인라인 편집 모드 — 상위(SectionView)의 단일 편집 진입점이 소유 */
  editing?: boolean;
  /** 노트북 전용 registry(스냅샷 보존 규약, 계약 §6.3). 개념 registry와 분리. */
  registryRef?: MutableRefObject<Map<string, () => string>>;
  /** markdown 셀·hints 구조 편집 연산. 편집 모드가 아니면 null. */
  editOps?: NotebookEditOps | null;
  /** 절 하단 점검 문제가 이 코드를 이미 다루면 study→problem 진입을 감춘다. */
  showProblemEntry?: boolean;
}) {
  const [mode, setMode] = useState<Mode>("study");
  const [implByCell, setImplByCell] = useState<Record<string, number>>({});

  const pickImpl = useCallback((cellId: string, index: number) => {
    setImplByCell((m) => ({ ...m, [cellId]: index }));
  }, []);

  const body = (
    <NotebookDesk>
      {/* 모드 헤더 — 시트(흰 노트북 문서)의 첫 요소. 문서 제목이므로 sticky 아님. */}
      <h2 className="m-0 mb-4 border-b-2 border-ink pb-2.5 text-[18px] font-bold text-ink">
        {mode === "study" ? "코드로 이해하기" : "실습 · 문제 풀기"}
      </h2>
      {prelude}
      {mode === "study" ? (
        <StudyView
          lessonId={notebookId}
          notebook={notebook}
          implByCell={implByCell}
          onPickImpl={pickImpl}
          onGoProblem={() => setMode("problem")}
          showProblemEntry={showProblemEntry}
        />
      ) : (
        <ProblemView
          notebookId={notebookId}
          notebook={notebook}
          implByCell={implByCell}
          onPickImpl={pickImpl}
          onGoStudy={() => setMode("study")}
        />
      )}
    </NotebookDesk>
  );

  if (!editing || !registryRef) return body;
  return (
    <ConceptEditProvider editing={editing} registryRef={registryRef}>
      <NotebookEditOpsProvider ops={editOps}>{body}</NotebookEditOpsProvider>
    </ConceptEditProvider>
  );
}

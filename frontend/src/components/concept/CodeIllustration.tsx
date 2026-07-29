"use client";

import type { ConceptCodeIllustration } from "@/lib/types";
import { PyCode, DictHintBadge } from "@/components/notebook/PyCode";
import { CellOutput } from "@/components/notebook/CellOutput";
import { resolveOutputs } from "@/lib/verify";
import { MarkdownKatex } from "./MarkdownKatex";
import { EditableMarkdown } from "@/components/lesson/edit/EditableMarkdown";
import { LockBadge } from "@/components/lesson/edit/LockBadge";

/**
 * 개념 섹션의 읽기 전용 예시 코드 셀 — 코드↔공식 매핑을 보여준다.
 * 실행 엔진 없음(정적 표시만). static_output은 항상 표시(reveal 로직 없음).
 *
 * 소형 주피터 구조(2026-07-20 재보완): 개념 흰 종이 위에 "회색 데스크 + 흰 노트북
 * 시트"를 코드 블록 단위로만 띄운다 — 우측 실습 존(NotebookDesk)과 같은 시각 언어.
 *
 * - In/Out 거터(사용자 결정으로 복원): `In [ ]:` / `Out[ ]:` **번호 공란** 프롬프트.
 *   개념 예시는 세션 실행 순서가 없으므로 번호를 비워 "순서 없는 예시 셀"임을
 *   말하되, 색·폰트 문법(--color-jup-in/out, mono 11.5px/600 우정렬)은 우측
 *   노트북(StudyView)과 동일하게 맞춘다. 거터 폭은 60px→50px 소폭 축소 —
 *   공란 프롬프트는 7자 고정(mono 11.5px ≈ 48px)이라 50px에 정확히 들어가고,
 *   좁은 개념 페인의 가독폭 잠식을 최소화한다.
 * - explanation_md(해설, 사용자 결정으로 복원): 코드-해설은 한 묶음 — 시트 안
 *   코드+출력 아래 hairline 구분선 뒤에 둔다. 편집(EditableMarkdown·LockBadge)
 *   경로 보존.
 */
export function CodeIllustration({
  code,
  pathPrefix,
}: {
  code: ConceptCodeIllustration;
  /** 편집 경로 접두사(예: "code_illustration" · "body.flow.3"). explanation만 편집(code 잠금). */
  pathPrefix?: string;
}) {
  // 개념 code 블록은 문자열 static_output만 갖는다(개념 스키마는 건드리지 않는다) —
  // resolveOutputs의 레거시 분기를 그대로 탄다. 이미지가 없으므로 lessonId도 불필요.
  const outItems = resolveOutputs(code, false);

  return (
    <div className="mt-5">
      {/* 회색 데스크 — 코드 블록 단위로만(개념 페인 전체는 흰 종이 유지) */}
      <div className="rounded-slot bg-desk p-3 sm:p-4">
        {/* 흰 노트북 시트 — 코드·출력·해설이 한 묶음으로 담긴다 */}
        <div className="relative rounded-slot bg-canvas p-3 shadow-card sm:p-3.5">
          {pathPrefix && <LockBadge label="코드" />}
          {/* In[ ] 행 — 번호 공란 프롬프트 거터 + 코드 셀 박스(우측 노트북과 동일 문법) */}
          <div className="flex items-start gap-2">
            <span className="w-[50px] shrink-0 select-none pt-[15px] text-right font-mono text-[11.5px] font-semibold leading-none text-jup-in">
              In [ ]:
            </span>
            <div className="relative min-w-0 flex-1 rounded-slot border border-muted bg-surface-code">
              {/* 인라인 사전 발견성 — 사전 토큰이 있으면 우상단에 "클릭" 힌트 배지 */}
              <DictHintBadge code={code.code} className="absolute -top-2.5 right-3 z-[1]" />
              <div className="p-3.5">
                <PyCode code={code.code} />
              </div>
            </div>
          </div>
          {/* Out[ ] 행 — stream은 시트 위 맨 텍스트, 에러만 err 프레임(CellOutput jupyter) */}
          {outItems.length > 0 && (
            <div className="mt-2 flex items-start gap-2">
              <span className="w-[50px] shrink-0 select-none pt-[3px] text-right font-mono text-[11.5px] font-semibold leading-none text-jup-out">
                Out[ ]:
              </span>
              <div className="min-w-0 flex-1">
                <CellOutput items={outItems} variant="jupyter" />
              </div>
            </div>
          )}
          {/* 해설 — 같은 시트 안, 구분선 뒤(코드-해설 한 단위) */}
          {code.explanation_md && (
            <div className="mt-3 border-t border-hairline pt-3">
              {pathPrefix ? (
                <EditableMarkdown
                  path={`${pathPrefix}.explanation_md`}
                  body={code.explanation_md}
                />
              ) : (
                <MarkdownKatex body={code.explanation_md} />
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

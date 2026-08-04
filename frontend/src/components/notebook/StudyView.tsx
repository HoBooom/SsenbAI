"use client";

import { Fragment } from "react";
import type { Notebook } from "@/lib/types";
import { LockBadge } from "@/components/lesson/edit/LockBadge";
import { EditableText } from "@/components/lesson/edit/EditableText";
import { objectivePath } from "@/components/lesson/edit/notebookPaths";
import { AddMarkdownRow, MarkdownCellBlock } from "./MarkdownCellBlock";
import { PyCode, DictHintBadge } from "./PyCode";
import { CellOutput } from "./CellOutput";
import { resolveOutputs } from "@/lib/verify";
import { ImplementationTabs } from "./ImplementationTabs";

/**
 * STUDY mode (v2): read the completed solutions cell-by-cell (Jupyter In/Out),
 * before switching to block placement. Uses the easy variant's full_solution.
 */
export function StudyView({
  lessonId,
  notebook,
  implByCell,
  onPickImpl,
  onGoProblem,
  showProblemEntry = true,
}: {
  /** "{track}.{slug}" — 셀 출력 이미지 자산 base 파생용(계약 D10) */
  lessonId: string;
  notebook: Notebook;
  implByCell: Record<string, number>;
  onPickImpl: (cellId: string, index: number) => void;
  onGoProblem: () => void;
  /** 절 하단 점검 문제가 있는 화면에서는 감춘다 — 같은 코드를 두 버튼이 가리키게 되기 때문. */
  showProblemEntry?: boolean;
}) {
  let inCounter = 0;

  return (
    <div>
      <p className="mb-[18px] text-[14px] leading-relaxed text-muted">
        완성된 코드를 셀 단위로 읽으며 흐름을 익히세요. 다 이해했다면 아래{" "}
        <span className="font-bold text-primary">문제 풀기</span>로 넘어가 직접
        블록을 배치합니다.
      </p>

      <div className="flex flex-col gap-[22px]">
        <AddMarkdownRow afterCellId={null} className="pl-[68px]" />
        {notebook.cells.map((cell) => {
          if (cell.type === "markdown") {
            // 마크다운 셀 = 시트 위 산문(주피터 렌더 관례 — 박스 없음).
            // 프롬프트 거터 폭만큼 들여써 코드 셀 본문과 좌측 정렬을 맞춘다.
            return (
              <Fragment key={cell.id}>
                <MarkdownCellBlock cell={cell} className="pl-[68px]" />
                <AddMarkdownRow afterCellId={cell.id} className="pl-[68px]" />
              </Fragment>
            );
          }
          // archived_implementations는 읽지 않는다(보존·미렌더 — 계약 §5.3).
          const implIndex = implByCell[cell.id] ?? 0;
          const impl = cell.implementations[implIndex] ?? cell.implementations[0];
          const variant = impl.variants.easy;
          // typed outputs ↔ 레거시 static_output 정규화는 resolveOutputs 한 곳에서만.
          const outItems = resolveOutputs(variant, cell.intentional_error);
          inCounter += 1;
          return (
            <div key={cell.id}>
              {/* 구현 1개면 컴포넌트가 스스로 null을 반환한다 — 조건 분기 불필요.
                  래퍼는 empty:hidden으로 빈 여백까지 함께 사라진다. */}
              <div className="mb-2 pl-[68px] empty:hidden">
                <ImplementationTabs
                  implementations={cell.implementations}
                  activeIndex={implIndex}
                  onChange={(i) => onPickImpl(cell.id, i)}
                />
              </div>
              <p className="mb-2 pl-[68px] text-[13px] leading-snug text-muted">
                <EditableText
                  path={objectivePath(cell.id)}
                  value={cell.learning_objective}
                  ariaLabel={`${cell.id} 학습 목표 편집`}
                />
              </p>
              {/* In[n] 행 — 좌측 프롬프트 거터(주피터 네이비) + 코드 셀 박스 */}
              <div className="flex items-start gap-2">
                <span className="w-[60px] shrink-0 select-none pt-[15px] text-right font-mono text-[11.5px] font-semibold leading-none text-jup-in">
                  In [{inCounter}]:
                </span>
                <div className="relative min-w-0 flex-1 rounded-slot border border-muted bg-surface-code">
                  {/* 코드 원본은 1차 잠금 — 슬롯 앵커(full.indexOf)의 입력이라
                      한 글자만 바뀌어도 빈칸이 엉뚱한 위치에 붙는다(계약 §1.1). */}
                  <LockBadge label="코드 원본" />
                  <DictHintBadge code={variant.full_solution} className="absolute -top-2.5 right-3 z-[1]" />
                  <div className="p-3.5">
                    <PyCode code={variant.full_solution} />
                  </div>
                </div>
              </div>
              {/* Out[n] 행 — 대응 프롬프트(주피터 적갈) + 출력. stream은 시트 위
                  맨 텍스트, 에러만 상태 라벨을 유지한 프레임(CellOutput jupyter). */}
              {outItems.length > 0 && (
                <div className="mt-2 flex items-start gap-2">
                  <span className="w-[60px] shrink-0 select-none pt-[3px] text-right font-mono text-[11.5px] font-semibold leading-none text-jup-out">
                    Out[{inCounter}]:
                  </span>
                  <div className="min-w-0 flex-1">
                    <CellOutput
                      items={outItems}
                      lessonId={lessonId}
                      variant="jupyter"
                    />
                  </div>
                </div>
              )}
              <AddMarkdownRow afterCellId={cell.id} className="pl-[68px]" />
            </div>
          );
        })}
      </div>

      {showProblemEntry ? (
        <div className="mt-[26px] flex flex-wrap items-center justify-between gap-3.5 border-t border-hairline pt-5">
          <span className="text-[13px] text-faint">
            코드를 다 읽었다면 이제 직접 풀어볼 차례예요.
          </span>
          <button
            onClick={onGoProblem}
            className="rounded-md bg-primary px-[26px] py-3 text-[16px] font-bold text-on-dark transition-transform duration-100 active:scale-95"
          >
            문제 풀기 →
          </button>
        </div>
      ) : null}
    </div>
  );
}

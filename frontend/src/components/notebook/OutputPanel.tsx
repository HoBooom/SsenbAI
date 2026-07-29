"use client";

import type { CellOutputItem } from "@/lib/types";
import { CellOutput } from "./CellOutput";

/**
 * 셀 출력 렌더러(문제 풀기 모드). Visibility follows reveal_on_complete:
 *   false (easy)       -> always visible
 *   true (medium/hard) -> visible only once the placement is correct.
 *
 * 공개 전에는 `items`를 **자식에 넘기지 않는다** — `<img>`가 DOM에 나가면 정답 그림이
 * 미리 로드된다(계약 D7 렌더 게이트). 기밀 경계는 아니다(full_solution은 이미
 * 클라이언트에 있다) — 학습 흐름을 지키는 게이트다.
 *
 * 실제 렌더는 공용 CellOutput — 팔레트·버튼이 코드와 출력 사이에 있어
 * 프레임으로 못 묶으므로 standalone(단독 잉크 프레임)으로 쓴다.
 */
export function OutputPanel({
  items,
  lessonId,
  revealOnComplete,
  correct,
}: {
  /** `resolveOutputs(variant, cell.intentional_error)` 결과 — 하위호환 분기는 그 함수에만 */
  items: CellOutputItem[];
  /** 이미지 상대 경로 해석 base("{track}.{slug}") */
  lessonId?: string;
  revealOnComplete: boolean;
  correct: boolean;
}) {
  // 출력 없는 셀은 "공개 대기" 안내도 띄우지 않는다 — 공개할 것이 없다.
  if (items.length === 0) return null;

  const visible = revealOnComplete === false || correct;

  if (!visible) {
    return (
      <div className="rounded-slot border border-dashed border-faint bg-surface-muted px-3.5 py-3">
        <p className="m-0 text-[12px] font-semibold text-muted">
          정답 블록을 모두 배치하면 기대 출력이 공개됩니다.
        </p>
      </div>
    );
  }

  return <CellOutput items={items} lessonId={lessonId} variant="standalone" />;
}

import type { ReactNode } from "react";

/**
 * 실습 존 워크스페이스 래퍼 — "회색 데스크 위 흰 노트북 시트"(주피터의
 * 회색 바탕 + 흰 노트북 문서 감각, 2026-07-20).
 *
 * - 데스크: --color-desk(#EBECED, code-inline 계열 중립 회색). 크림(canvas-soft)은
 *   코드 표면과 겹쳐 분리감이 죽으므로 쓰지 않는다.
 * - 헤더(2026-07-20 재보완): 페인 헤더("코드로 이해하기" 등)는 **시트 안 첫
 *   요소**다(사용자 결정) — 노트북 문서의 제목처럼 시트 위에 얹지 않는다.
 *   따라서 이 래퍼의 header 슬롯은 제거됐고, 데스크 상단은 pt 패딩의 회색
 *   채움만 남는다(스크롤 시 흰 띠 없음).
 * - 시트: 흰 카드. 곡률은 rounded-slot(3px) — 실제 주피터처럼 각지게(8px는 과함,
 *   사용자 피드백 2026-07-20). shadow-card(1px 링 + 얕은 그림자)는 유지.
 * - 우측 페인 스크롤 컨테이너의 유일한 자식으로 쓰인다 — 데스크가 스크롤 콘텐츠
 *   전체 높이를 채우고, 시트가 짧아도 lg:min-h로 sticky 뷰포트 높이
 *   (100vh-32px = 페인 max-h와 동일)까지 데스크가 이어진다.
 */
export function NotebookDesk({ children }: { children: ReactNode }) {
  return (
    <div className="rounded-slot bg-desk px-3 py-4 sm:px-5 sm:py-5 lg:min-h-[calc(100vh-32px)]">
      <div className="mx-auto w-full max-w-[980px] rounded-slot bg-canvas px-4 py-5 shadow-card sm:px-6">
        {children}
      </div>
    </div>
  );
}

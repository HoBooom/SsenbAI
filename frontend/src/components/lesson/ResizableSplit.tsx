"use client";

import {
  useCallback,
  useEffect,
  useRef,
  useState,
  type CSSProperties,
  type ReactNode,
} from "react";

/** 좌측 페인 비율 한계 — 어느 쪽도 최소 가독 폭 아래로 접히지 않게 30~68%로 제한(레퍼런스 스펙) */
const MIN_RATIO = 0.3;
const MAX_RATIO = 0.68;
const DEFAULT_RATIO = 0.5;
/** 키보드(좌우 화살표) 1회 이동량 */
const KEY_STEP = 0.02;

const clamp = (r: number) => Math.min(MAX_RATIO, Math.max(MIN_RATIO, r));

/**
 * 개념(좌)+실습(우) 2단 학습 레이아웃의 리사이저블 스플리터 — LessonView·SectionView 공용.
 * - lg+ 에서만 가로 분할 + 가운데 9px 연회색 밴드 핸들(surface-muted + 좌우 1px
 *   border-input, 세로 줄 2개(∥) 그립이 sticky로 뷰포트 세로 중앙을 추종,
 *   드래그 중 accent-surface 블루 틴트). lg 미만은 세로 스택이며 핸들을 렌더하지 않는다.
 * - 비율은 flex-basis %(CSS 변수 --split)로 적용 — 각 페인의 sticky·독립 스크롤과 공존.
 * - 드래그 한계 30~68%, 더블클릭 50:50 리셋, localStorage로 재방문 시 비율 유지.
 * - 접근성: role="separator" + aria-valuenow, 좌우 화살표로 2%씩 조절.
 */
export function ResizableSplit({
  left,
  right,
  leftClassName = "",
  rightClassName = "",
  className = "",
  storageKey = "ssenbai:lesson-split",
  hide = null,
}: {
  left: ReactNode;
  right: ReactNode;
  leftClassName?: string;
  rightClassName?: string;
  className?: string;
  storageKey?: string;
  /**
   * 한쪽만 보기(2026-07-27) — 지정한 페인을 CSS로 숨기고 반대쪽이 전폭을 쓴다.
   * 언마운트가 아니라 숨김인 이유: 실습 페인의 블록 배치·검증 결과는 컴포넌트
   * 지역 상태라 언마운트하면 풀던 문제가 초기화된다. 보기 전환은 되돌릴 수 있어야 한다.
   */
  hide?: "left" | "right" | null;
}) {
  const [ratio, setRatio] = useState(DEFAULT_RATIO);
  const [dragging, setDragging] = useState(false);
  const containerRef = useRef<HTMLDivElement | null>(null);

  // SSR은 50:50으로 결정적 렌더 후 저장값 반영(hydration 안전)
  useEffect(() => {
    const stored = Number(localStorage.getItem(storageKey));
    if (Number.isFinite(stored) && stored >= MIN_RATIO && stored <= MAX_RATIO) {
      setRatio(stored);
    }
  }, [storageKey]);

  const persist = useCallback(
    (r: number) => {
      try {
        localStorage.setItem(storageKey, String(r));
      } catch {
        /* storage 불가 환경은 세션 내 상태만 유지 */
      }
    },
    [storageKey]
  );

  const onDragStart = useCallback(
    (e: React.PointerEvent) => {
      e.preventDefault();
      const rect = containerRef.current?.getBoundingClientRect();
      if (!rect || rect.width <= 0) return;
      setDragging(true);
      const prevUserSelect = document.body.style.userSelect;
      const prevCursor = document.body.style.cursor;
      document.body.style.userSelect = "none";
      document.body.style.cursor = "col-resize";
      let latest = 0;
      const onMove = (ev: PointerEvent) => {
        latest = clamp((ev.clientX - rect.left) / rect.width);
        setRatio(latest);
      };
      const onUp = () => {
        setDragging(false);
        document.body.style.userSelect = prevUserSelect;
        document.body.style.cursor = prevCursor;
        window.removeEventListener("pointermove", onMove);
        window.removeEventListener("pointerup", onUp);
        if (latest) persist(latest);
      };
      window.addEventListener("pointermove", onMove);
      window.addEventListener("pointerup", onUp);
    },
    [persist]
  );

  const onReset = useCallback(() => {
    setRatio(DEFAULT_RATIO);
    persist(DEFAULT_RATIO);
  }, [persist]);

  const onKeyDown = useCallback(
    (e: React.KeyboardEvent) => {
      if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
      e.preventDefault();
      setRatio((prev) => {
        const next = clamp(prev + (e.key === "ArrowLeft" ? -KEY_STEP : KEY_STEP));
        persist(next);
        return next;
      });
    },
    [persist]
  );

  return (
    <div
      ref={containerRef}
      style={{ "--split": `${(ratio * 100).toFixed(2)}%` } as CSSProperties}
      className={`flex flex-col items-start gap-9 lg:flex-row lg:gap-0 ${className}`}
    >
      {/* LEFT — lg+에서 flex-basis %(--split)로 폭 고정. 한쪽만 보기면 숨김/전폭 */}
      <div
        className={`w-full min-w-0 ${
          hide === "left"
            ? "hidden"
            : hide === "right"
              ? ""
              : "lg:w-auto lg:shrink-0 lg:grow-0 lg:basis-[var(--split)]"
        } ${leftClassName}`}
      >
        {left}
      </div>

      {/* 분할 핸들 — lg+ 전용, 레퍼런스 스펙(2026-07-20 재보완 v2):
          두 열 사이 9px 세로 스트립. 평시 스트립은 surface-muted(#F7F6F3) —
          좌측 흰 종이(#FFF)·우측 회색 데스크(#EBECED) 둘 다와 구분되는 밝은 중간 톤 —
          에 좌우 1px border-input(#D3D1CB) 테두리로 뚜렷한 세로 밴드를 만든다.
          (hairline #E9E9E7은 데스크 #EBECED와 거의 같아 우측 경계가 융합 → border-input 채택.)
          호버·포커스·드래그 중에는 --color-accent-surface(#DDEBF1) 블루 틴트.
          직전 스펙(투명 스트립 + 2열×4행 도트 그립)은 이 밴드+세로줄 그립으로 교체. */}
      <div
        role="separator"
        aria-orientation="vertical"
        aria-label="개념·실습 분할 비율 조절"
        aria-valuemin={Math.round(MIN_RATIO * 100)}
        aria-valuemax={Math.round(MAX_RATIO * 100)}
        aria-valuenow={Math.round(ratio * 100)}
        tabIndex={0}
        title="드래그로 비율 조절 · 더블클릭 시 50:50"
        onPointerDown={onDragStart}
        onDoubleClick={onReset}
        onKeyDown={onKeyDown}
        className={`group hidden w-[9px] shrink-0 cursor-col-resize touch-none select-none self-stretch border-x border-border-input outline-none transition-colors ${
          hide === null ? "lg:block" : ""
        } ${
          dragging
            ? "bg-accent-surface"
            : "bg-surface-muted hover:bg-accent-surface focus-visible:bg-accent-surface"
        }`}
      >
        {/* 그립(∥) — 세로 줄 2개, 각 2px×28px·간격 3px, 평시 muted(#9B9A97) 상시 가시.
            호버·드래그·포커스 시 secondary(#787774)로 짙어진다.
            sticky top ≈ 50vh — 페이지가 길어도 그립이 항상 뷰포트 세로 중앙을 따라온다
            (스트립 상·하단에서는 sticky 한계로 스트립 안에 머문다). 스트립 전체 높이는 유지. */}
        <div
          aria-hidden
          className="pointer-events-none sticky top-[calc(50vh-14px)] flex justify-center gap-[3px]"
        >
          {[0, 1].map((bar) => (
            <span
              key={bar}
              className={`h-7 w-[2px] rounded-full transition-colors ${
                dragging
                  ? "bg-secondary"
                  : "bg-muted group-hover:bg-secondary group-focus-visible:bg-secondary"
              }`}
            />
          ))}
        </div>
      </div>

      {/* RIGHT — 나머지 폭. 한쪽만 보기면 숨김/전폭 */}
      <div
        className={`w-full min-w-0 ${
          hide === "right" ? "hidden" : hide === "left" ? "" : "lg:flex-1"
        } ${rightClassName}`}
      >
        {right}
      </div>
    </div>
  );
}

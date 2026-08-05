"use client";

/**
 * 점검 문제 모달의 껍데기 — 오버레이·헤더·ESC·스크롤 잠금·포기 확인.
 *
 * 절 점검과 장 점검은 결과 화면만 다르고 바깥은 같다. 껍데기를 각자 갖게 두면
 * "닫기를 눌렀을 때 풀던 걸 잃는다"는 규칙이 한쪽에서만 지켜지는 상태가 생긴다.
 *
 * body로 포털한다(2026-08-06). 모달이 페이지 트리 안에 있으면 상단 내비(sticky
 * z-50)와 쌓임 순서를 다투게 되고, 실제로 커리큘럼에서 모달 윗부분이 내비에 가려
 * 제목이 잘렸다. 포털은 조상의 쌓임 맥락·overflow를 통째로 벗어나므로 이런 다툼이
 * 처음부터 생기지 않는다.
 */

import { useCallback, useEffect, useRef, useState, type ReactNode } from "react";
import { createPortal } from "react-dom";

export function QuizModalShell({
  eyebrow,
  title,
  /** 아직 풀지 않았거나 이미 끝나 잃을 게 없으면 확인 없이 닫는다. */
  dirty,
  answeredCount,
  confirmQuit,
  onRequestQuitConfirm,
  onCancelQuit,
  onClose,
  children,
}: {
  eyebrow: string;
  title: string;
  dirty: boolean;
  answeredCount: number;
  confirmQuit: boolean;
  onRequestQuitConfirm: () => void;
  onCancelQuit: () => void;
  onClose: () => void;
  children: ReactNode;
}) {
  const dialogRef = useRef<HTMLDivElement>(null);
  // 포털 대상은 브라우저에만 있다 — 서버 렌더에서는 아무것도 그리지 않는다.
  const [mounted, setMounted] = useState(false);
  useEffect(() => setMounted(true), []);

  const requestClose = useCallback(() => {
    if (!dirty) {
      onClose();
      return;
    }
    onRequestQuitConfirm();
  }, [dirty, onClose, onRequestQuitConfirm]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        e.stopPropagation();
        if (confirmQuit) onCancelQuit();
        else requestClose();
      }
    };
    document.addEventListener("keydown", onKey);
    const prevOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    return () => {
      document.removeEventListener("keydown", onKey);
      document.body.style.overflow = prevOverflow;
    };
  }, [confirmQuit, onCancelQuit, requestClose]);

  useEffect(() => {
    dialogRef.current?.focus();
  }, []);

  if (!mounted) return null;

  return createPortal(
    <div
      /* 배경은 회색만으로는 뒤 글자가 읽혀 시선이 샌다 — 흐리게 덮어 중앙만 남긴다.
         (사용자 확정 2026-08-06) */
      className="fixed inset-0 z-[200] overflow-y-auto bg-ink/50 backdrop-blur-[6px]"
      role="presentation"
    >
      {/* min-h-full + items-center — 짧은 모달은 정중앙에, 화면보다 긴 모달은
          위에서부터 스크롤된다. items-center만 쓰면 긴 모달의 머리가 잘린다. */}
      <div
        className="flex min-h-full items-center justify-center px-4 py-8"
        onMouseDown={(e) => {
          if (e.target === e.currentTarget) requestClose();
        }}
      >
        <div
          ref={dialogRef}
          role="dialog"
          aria-modal="true"
          aria-label={`${title} ${eyebrow}`}
          tabIndex={-1}
          className="w-full max-w-[720px] rounded-lg border border-hairline bg-canvas shadow-xl outline-none"
        >
          <div className="flex items-center gap-3 border-b border-hairline px-6 py-4">
            <div className="min-w-0">
              <p className="text-[11px] font-bold uppercase tracking-[0.08em] text-muted">
                {eyebrow}
              </p>
              <h2 className="truncate text-[16px] font-bold text-ink">{title}</h2>
            </div>
            <button
              type="button"
              onClick={requestClose}
              aria-label={`${eyebrow} 닫기`}
              className="ml-auto rounded-[4px] px-2 py-1 text-[18px] leading-none text-muted transition-colors hover:bg-surface-muted hover:text-ink"
            >
              ✕
            </button>
          </div>
          {children}
        </div>
      </div>

      {confirmQuit ? (
        <div
          className="fixed inset-0 z-10 flex items-center justify-center bg-ink/50 backdrop-blur-[6px] px-4"
          role="presentation"
          onMouseDown={(e) => {
            if (e.target === e.currentTarget) onCancelQuit();
          }}
        >
          <div
            role="alertdialog"
            aria-modal="true"
            aria-label="문제 풀기 포기 확인"
            className="w-full max-w-[380px] rounded-lg border border-hairline bg-canvas p-6 shadow-xl"
          >
            <p className="text-[15px] font-bold text-ink">문제 풀기를 포기하시겠습니까?</p>
            <p className="mt-2 text-[13px] leading-relaxed text-body-muted">
              지금까지 푼 {answeredCount}문항의 결과는 저장되지 않습니다.
            </p>
            <div className="mt-5 flex justify-end gap-2">
              <button
                type="button"
                onClick={onCancelQuit}
                className="rounded-[4px] border border-border-input bg-canvas px-4 py-2.5 text-[14px] font-medium leading-none text-ink transition-colors hover:bg-surface-muted"
              >
                계속 풀기
              </button>
              <button
                type="button"
                onClick={onClose}
                className="rounded-[3px] bg-primary px-4 py-2.5 text-[14px] font-medium leading-none text-on-dark transition-colors hover:bg-primary-active"
              >
                포기하기
              </button>
            </div>
          </div>
        </div>
      ) : null}
    </div>,
    document.body
  );
}

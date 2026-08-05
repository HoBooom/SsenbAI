"use client";

/**
 * 점검 문제 모달의 껍데기 — 오버레이·헤더·ESC·스크롤 잠금·포기 확인.
 *
 * 절 점검과 장 점검은 결과 화면만 다르고 바깥은 같다. 껍데기를 각자 갖게 두면
 * "닫기를 눌렀을 때 풀던 걸 잃는다"는 규칙이 한쪽에서만 지켜지는 상태가 생긴다.
 */

import { useCallback, useEffect, useRef, type ReactNode } from "react";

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

  return (
    <div
      className="fixed inset-0 z-50 flex items-start justify-center overflow-y-auto bg-ink/40 px-4 py-8"
      role="presentation"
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

      {confirmQuit ? (
        <div
          className="fixed inset-0 z-10 flex items-center justify-center bg-ink/40 px-4"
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
    </div>
  );
}

"use client";

import { useEffect, useId, useRef } from "react";
import { createPortal } from "react-dom";

export interface ConfirmDialogProps {
  open: boolean;
  title: string;
  message?: string;
  confirmLabel?: string;
  cancelLabel?: string;
  tone?: "default" | "danger";
  onConfirm: () => void;
  onCancel: () => void;
}

/**
 * 경량 확인 다이얼로그 — headless-UI 없이 자체 구현.
 * body 포털로 렌더해 나브 위(z-[100])에 스크림+중앙 카드를 띄운다.
 * Escape·스크림 클릭=취소, 열릴 때 확인 버튼 포커스.
 */
export function ConfirmDialog({
  open,
  title,
  message,
  confirmLabel = "확인",
  cancelLabel = "취소",
  tone = "default",
  onConfirm,
  onCancel,
}: ConfirmDialogProps) {
  const titleId = useId();
  const confirmRef = useRef<HTMLButtonElement>(null);

  // 열릴 때 확인 버튼 포커스 + Escape 핸들링
  useEffect(() => {
    if (!open) return;
    confirmRef.current?.focus();
    function onKey(e: KeyboardEvent) {
      if (e.key === "Escape") onCancel();
    }
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [open, onCancel]);

  // SSR 안전: 마운트(문서 존재)된 뒤에만 포털 렌더
  if (!open || typeof document === "undefined") return null;

  const confirmCls =
    tone === "danger"
      ? "rounded-btn border border-err-border bg-err-surface px-4 py-2 text-[13px] font-bold text-err transition-transform active:scale-95"
      : "rounded-btn bg-primary px-4 py-2 text-[13px] font-bold text-on-dark transition-transform active:scale-95";

  return createPortal(
    <div
      className="fixed inset-0 z-[100] flex items-center justify-center bg-black/40 px-4"
      onClick={onCancel}
    >
      <div
        role="dialog"
        aria-modal="true"
        aria-labelledby={titleId}
        onClick={(e) => e.stopPropagation()}
        className="w-[min(92vw,360px)] rounded-card border border-hairline bg-canvas p-5 shadow-float"
      >
        <h2 id={titleId} className="text-[16px] font-bold text-ink">
          {title}
        </h2>
        {message && <p className="mt-2 text-[13.5px] leading-relaxed text-faint">{message}</p>}
        <div className="mt-5 flex justify-end gap-2.5">
          <button
            type="button"
            onClick={onCancel}
            className="rounded-btn border border-border-input bg-canvas px-4 py-2 text-[13px] font-bold text-ink transition-transform active:scale-95"
          >
            {cancelLabel}
          </button>
          <button ref={confirmRef} type="button" onClick={onConfirm} className={confirmCls}>
            {confirmLabel}
          </button>
        </div>
      </div>
    </div>,
    document.body,
  );
}

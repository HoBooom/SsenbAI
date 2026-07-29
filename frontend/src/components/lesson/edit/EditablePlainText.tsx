"use client";

import { useEffect, useRef } from "react";
import { useConceptEdit } from "./ConceptEditContext";

/**
 * 평문(마크다운 아님) 편집 필드 — 접기 영역 제목처럼 **버튼 안에 들어가는 짧은 라벨**용.
 *
 * EditableMarkdown을 쓰지 않는 이유: 렌더 결과가 문단(flow content)이라 `<button>`
 * 안에 넣을 수 없고, 제목에 목록·수식 블록이 들어가면 접힌 줄의 의미가 흐려진다.
 * 편집 모드에서만 input을 마운트하고, 아니면 텍스트를 그대로 흘려보낸다(학습자 무변경).
 */
export function EditablePlainText({
  path,
  value,
  placeholder,
  className = "",
}: {
  path: string;
  value: string;
  placeholder?: string;
  className?: string;
}) {
  const { editing, register, unregister, notify } = useConceptEdit();
  const ref = useRef<HTMLInputElement | null>(null);

  useEffect(() => {
    if (!editing) return;
    // 미편집 필드는 원본 문자열을 그대로 반환(바이트 무손실) — InlineEditor와 같은 계약.
    const getValue = () => ref.current?.value ?? value;
    register(path, getValue);
    return () => unregister(path, getValue);
  }, [editing, path, value, register, unregister]);

  if (!editing) return <>{value}</>;
  return (
    <input
      ref={ref}
      type="text"
      defaultValue={value}
      placeholder={placeholder}
      onChange={(e) => notify(path, e.target.value)}
      className={`min-w-0 flex-1 rounded-[3px] border border-primary/40 bg-canvas px-2 py-1 text-[14px] font-semibold text-ink outline-none transition-colors focus:border-primary ${className}`}
    />
  );
}

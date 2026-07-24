"use client";

import { useEffect, useLayoutEffect, useRef } from "react";
import { useConceptEdit } from "./ConceptEditContext";

/**
 * 단일 행(짧은 산문) 편집기 — `learning_objective`·`hints[i]`용 (계약 §6.2).
 *
 * `EditableMarkdown`은 마크다운+KaTeX WYSIWYG 왕복이 필요한 본문 필드용이라 한 줄
 * 평문에는 과하다(툴바·뷰 토글·원자 토큰 동결이 모두 붙는다). 여기서는 비제어
 * textarea 하나로 충분하고, 비편집 시에는 **순수 텍스트로 폴백**해 학습자 DOM이
 * 완전히 무변경으로 유지된다.
 *
 * 등록/해제는 `InlineEditor`와 같은 이유로 layout 시점이다 — 언마운트 시 노트북
 * registry가 마지막 값을 스냅샷하려면 DOM이 아직 붙어 있어야 한다(계약 §6.3).
 */
export function EditableText({
  path,
  value,
  ariaLabel,
}: {
  path: string;
  value: string;
  ariaLabel?: string;
}) {
  const { editing, register, unregister, notify } = useConceptEdit();
  const ref = useRef<HTMLTextAreaElement | null>(null);
  const gvRef = useRef<() => string>(() => value);
  gvRef.current = () => ref.current?.value ?? value;

  // 입력값을 초안에 흘려보낸다(디바운스) — 모드 전환 시 새 인스턴스가 올바른 값으로
  // 마운트되게 하는 핵심 경로다(ConceptEditCtx.notify 주석 참조).
  const notifyTimer = useRef<ReturnType<typeof setTimeout> | null>(null);
  useEffect(
    () => () => {
      if (notifyTimer.current) clearTimeout(notifyTimer.current);
    },
    []
  );
  const scheduleNotify = () => {
    if (notifyTimer.current) clearTimeout(notifyTimer.current);
    notifyTimer.current = setTimeout(() => notify(path, gvRef.current()), 200);
  };

  useLayoutEffect(() => {
    if (!editing) return;
    const fn = () => gvRef.current();
    register(path, fn);
    return () => unregister(path, fn);
  }, [path, editing, register, unregister]);

  // 외부(초안 커밋)에서 값이 바뀐 경우의 동기화.
  //
  // 왜 필요한가: study↔problem 전환은 **한 번의 커밋**에서 옛 서브트리 삭제와 새
  // 서브트리 마운트가 함께 일어난다. 삭제 시점의 unregister가 편집값을 초안에
  // 커밋해도, 새 인스턴스의 props는 그 커밋 **이전**의 렌더에서 이미 확정돼 있어
  // stale한 값으로 마운트된다. 비제어 textarea라 이후 props 변경만으로는 DOM이
  // 갱신되지 않아 편집분이 사라진 것처럼 보인다. 그래서 값이 실제로 바뀐 다음
  // 렌더에서 DOM을 따라잡게 한다.
  //
  // 단, 이 인스턴스에서 사용자가 이미 다르게 고쳤다면 덮어쓰지 않는다(입력 유실 방지).
  const prevValueRef = useRef(value);
  useEffect(() => {
    if (prevValueRef.current === value) return;
    const el = ref.current;
    if (el && el.value === prevValueRef.current) el.value = value;
    prevValueRef.current = value;
  }, [value]);

  if (!editing) return <>{value}</>;

  const rows = Math.min(Math.max(value.split("\n").length, 1), 6);
  return (
    <textarea
      ref={ref}
      defaultValue={value}
      rows={rows}
      spellCheck={false}
      aria-label={ariaLabel ?? `${path} 편집`}
      onInput={(e) => {
        // 내용에 맞춰 높이 자동 조절 — 한 줄 필드가 스크롤바를 만들지 않도록.
        const el = e.currentTarget;
        el.style.height = "auto";
        el.style.height = `${el.scrollHeight}px`;
        scheduleNotify();
      }}
      className="block w-full resize-y rounded-[4px] border border-border-input bg-canvas px-2 py-1 font-[inherit] text-[inherit] leading-[inherit] text-ink outline-none focus:border-app-accent"
    />
  );
}

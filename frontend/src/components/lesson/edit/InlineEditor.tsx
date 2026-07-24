"use client";

import { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { parseField, docToHtml } from "@/lib/inline-md";
import { serializeDom } from "@/lib/inline-dom";
import {
  normalizeInlineDom,
  readActiveStyles,
  type ActiveStyles,
} from "@/lib/inline-edit-commands";
import { MarkdownKatex } from "@/components/concept/MarkdownKatex";
import { useConceptEdit } from "./ConceptEditContext";
import { InlineToolbar } from "./InlineToolbar";

const NO_ACTIVE: ActiveStyles = {
  bold: false,
  italic: false,
  color: null,
  size: null,
  align: "left",
};

type Surface = "wysiwyg" | "source" | "preview";

/**
 * 인라인 필드 에디터 (F-CONTENT-001 슬라이스1 + 뷰 토글).
 *
 * 필드 markdown을 분석해 기본 모드를 정한다:
 *  - WYSIWYG(안전 노드만): contentEditable. 볼드(Cmd/Ctrl+B), 문단(Enter=새 문단),
 *    강제 줄바꿈(Shift+Enter=<br>), 원자 토큰(수식·코드스팬·링크·이미지·HTML)은
 *    편집 불가 칩으로 동결. 붙여넣기는 평문만.
 *  - SOURCE(구조 포함/왕복 위배): 원시 markdown textarea(무손실).
 *
 * 편집자는 상단 [플랫폼 · 마크다운] 토글로 언제든 다른 뷰를 볼 수 있다 — 목록·표 등
 * 구조가 있어 WYSIWYG로 되돌릴 수 없는 경우, "플랫폼 보기"는 읽기 전용 렌더 미리보기로
 * 대체된다(원본 편집은 마크다운 뷰에서 계속). 값은 비제어 — 저장 시 SectionView가
 * registry로 현재 값을 수집한다. 미편집 필드는 원본 문자열을 그대로 반환(dirty 아님)해
 * 바이트 무손실을 보장한다.
 */
export function InlineEditor({
  path,
  value,
  dense = false,
}: {
  path: string;
  value: string;
  /** note/plain 등 보조 텍스트 — 폰트 상속(작게) */
  dense?: boolean;
}) {
  const { register, unregister, notify } = useConceptEdit();
  const analysis = useMemo(() => parseField(value), [value]);
  const ceRef = useRef<HTMLDivElement | null>(null);
  const taRef = useRef<HTMLTextAreaElement | null>(null);
  const dirtyRef = useRef(false);
  // 현재 뷰를 떠날 때마다 최신 markdown을 담아 두는 캐노니컬 값 — 뷰 전환 시 이 값을
  // 목표 뷰의 초기 콘텐츠로 사용한다.
  const mdRef = useRef(value);
  // 기본 뷰는 언제나 "플랫폼(렌더)" — WYSIWYG 불가 필드도 마크다운으로 자동 강등하지
  // 않고 렌더 미리보기로 연다. 마크다운은 사용자가 토글로 원할 때만(2026-07-08).
  const [surface, setSurface] = useState<Surface>(
    analysis.mode === "wysiwyg" ? "wysiwyg" : "preview"
  );
  const [focused, setFocused] = useState(false);
  const [active, setActive] = useState<ActiveStyles>(NO_ACTIVE);

  const refreshActive = () => {
    if (ceRef.current) setActive(readActiveStyles(ceRef.current));
  };

  // 현재 활성 뷰에서 실제 markdown을 읽는다(preview는 편집 불가라 mdRef 그대로).
  const readSurfaceMd = (): string => {
    if (surface === "wysiwyg") return ceRef.current ? serializeDom(ceRef.current) : mdRef.current;
    if (surface === "source") return taRef.current?.value ?? mdRef.current;
    return mdRef.current;
  };

  // 현재 값 getter — 미편집(dirty=false)이면 원본 그대로(무손실).
  const gvRef = useRef<() => string>(() => value);
  gvRef.current = () => (dirtyRef.current ? readSurfaceMd() : value);

  // 편집분을 초안에 흘려보낸다(디바운스) — 노트북 트리에서 모드 전환 시 새 인스턴스가
  // 올바른 값으로 마운트되게 한다. 개념 트리의 registry는 이 훅을 구현하지 않아 무동작.
  const notifyTimer = useRef<ReturnType<typeof setTimeout> | null>(null);
  useEffect(
    () => () => {
      if (notifyTimer.current) clearTimeout(notifyTimer.current);
    },
    []
  );
  const markDirty = () => {
    dirtyRef.current = true;
    if (notifyTimer.current) clearTimeout(notifyTimer.current);
    notifyTimer.current = setTimeout(() => notify(path, gvRef.current()), 250);
  };

  // 등록/해제는 **layout** 시점이어야 한다. 언마운트 시 React는 passive(useEffect)
  // 정리를 DOM 제거·ref 해제가 끝난 **뒤에** 실행하므로, 그때 unregister가 불리면
  // getter가 `ceRef.current === null`을 보고 stale한 mdRef로 폴백한다 — 노트북
  // registry의 "마지막 값 스냅샷"(계약 §6.3)이 편집분 대신 옛 값을 저장하게 된다.
  // layout 정리는 자식 host 노드의 ref 해제보다 먼저라 현재 DOM을 안전하게 읽는다.
  // (개념 트리는 필드가 언마운트되지 않아 동작 차이가 없다.)
  useLayoutEffect(() => {
    const fn = () => gvRef.current();
    register(path, fn);
    return () => unregister(path, fn);
  }, [path, register, unregister]);

  // 외부(노트북 초안 커밋)에서 value가 바뀐 경우의 동기화 — EditableText와 같은 이유다:
  // study↔problem 전환은 한 커밋에서 삭제+마운트가 함께 일어나 새 인스턴스가 stale한
  // props로 마운트된다. 값이 실제로 바뀐 다음 렌더에서 현재 surface의 DOM을 따라잡게
  // 한다. 이 인스턴스에서 사용자가 이미 고쳤으면(dirty) 덮어쓰지 않는다.
  // 개념 편집에서는 value가 세션 중 바뀌지 않아 이 효과가 발화하지 않는다.
  const prevValueRef = useRef(value);
  useEffect(() => {
    if (prevValueRef.current === value) return;
    prevValueRef.current = value;
    if (dirtyRef.current) return;
    mdRef.current = value;
    if (surface === "wysiwyg" && ceRef.current) {
      const doc = parseField(value).doc;
      if (doc) ceRef.current.innerHTML = docToHtml(doc);
    } else if (surface === "source" && taRef.current) {
      taRef.current.value = value;
    }
  }, [value, surface]);

  // WYSIWYG 콘텐츠 주입 — surface가 wysiwyg로 (재)전환될 때마다(마운트 포함) 1회.
  useEffect(() => {
    if (surface !== "wysiwyg" || !ceRef.current) return;
    // 일부 브라우저(Firefox 등)는 기본 단락 구분자가 <br>라 execCommand
    // insertParagraph가 새 <p>를 만들지 않을 수 있음 — 명시적으로 <p>로 고정.
    document.execCommand("defaultParagraphSeparator", false, "p");
    const doc = parseField(mdRef.current).doc;
    if (doc) ceRef.current.innerHTML = docToHtml(doc);
  }, [surface]);

  // 선택 영역이 이 편집기 안에 있을 때만 툴바 active 상태 갱신
  useEffect(() => {
    if (surface !== "wysiwyg") return;
    const onSel = () => {
      const sel = window.getSelection();
      const root = ceRef.current;
      if (!root || !sel || sel.rangeCount === 0) return;
      if (root.contains(sel.getRangeAt(0).commonAncestorContainer)) {
        setActive(readActiveStyles(root));
      }
    };
    document.addEventListener("selectionchange", onSel);
    return () => document.removeEventListener("selectionchange", onSel);
  }, [surface]);

  // 뷰 전환 — 떠나는 뷰의 값을 mdRef에 반영한 뒤 목표 뷰로 이동.
  const leaveCurrentSurface = () => {
    const md = readSurfaceMd();
    if (md !== mdRef.current) dirtyRef.current = true;
    mdRef.current = md;
  };
  const goPlatform = () => {
    leaveCurrentSurface();
    const a = parseField(mdRef.current);
    setSurface(a.mode === "wysiwyg" ? "wysiwyg" : "preview");
  };
  const goMarkdown = () => {
    leaveCurrentSurface();
    setSurface("source");
  };

  const onKeyDown = (e: React.KeyboardEvent<HTMLDivElement>) => {
    if ((e.metaKey || e.ctrlKey) && (e.key === "b" || e.key === "B")) {
      e.preventDefault();
      document.execCommand("bold");
      markDirty();
      return;
    }
    if ((e.metaKey || e.ctrlKey) && (e.key === "i" || e.key === "I")) {
      e.preventDefault();
      document.execCommand("italic");
      markDirty();
      return;
    }
    // Enter/Shift+Enter를 브라우저 기본에 맡기지 않고 명시 처리 — 브라우저별
    // 기본 동작 편차(div 삽입·무동작)를 없애고 항상 문단(<p> 분할)/하드브레이크(<br>)로.
    // 주의: insertLineBreak는 white-space:pre-wrap 컨텍스트에서 <br> 대신 raw '\n'
    // 문자를 삽입한다(Chrome) — 그 '\n'은 마크다운 소프트브레이크라 저장 후 렌더에서
    // 공백으로 사라진다. 반드시 실제 <br> 요소를 삽입한다(2026-07-08).
    if (e.key === "Enter") {
      e.preventDefault();
      if (e.shiftKey) document.execCommand("insertHTML", false, "<br>");
      else document.execCommand("insertParagraph");
      markDirty();
    }
  };
  const onPaste = (e: React.ClipboardEvent<HTMLDivElement>) => {
    e.preventDefault();
    const text = e.clipboardData.getData("text/plain");
    document.execCommand("insertText", false, text);
    markDirty();
  };

  const onCommand = () => {
    markDirty();
    ceRef.current?.focus();
    refreshActive();
  };

  const viewToggle = (
    <div className="cm-viewtoggle" role="group" aria-label="보기 방식">
      <button
        type="button"
        className={`cm-viewtoggle-btn ${surface !== "source" ? "cm-viewtoggle-btn--on" : ""}`}
        onClick={goPlatform}
        aria-pressed={surface !== "source"}
        title="렌더된 모습으로 보기(가능하면 계속 편집)"
      >
        플랫폼 보기
      </button>
      <button
        type="button"
        className={`cm-viewtoggle-btn ${surface === "source" ? "cm-viewtoggle-btn--on" : ""}`}
        onClick={goMarkdown}
        aria-pressed={surface === "source"}
        title="원본 마크다운으로 보기·편집"
      >
        마크다운 보기
      </button>
    </div>
  );

  if (surface === "preview") {
    return (
      <div className="my-1">
        <div className="mb-1 flex flex-wrap items-center gap-2">
          {viewToggle}
          <span className="text-[11px] text-faint">
            인용·표·코드블록 등 그 자리 편집이 지원되지 않는 구조가 있어 미리보기로
            표시합니다 — 편집은 마크다운 보기에서 계속하세요
          </span>
        </div>
        <MarkdownKatex body={mdRef.current} inheritSize={dense} />
      </div>
    );
  }

  if (surface === "source") {
    const currentSrc = taRef.current?.value ?? mdRef.current;
    const rows = Math.min(Math.max(currentSrc.split("\n").length, 2), 14);
    return (
      <div className="my-1">
        <div className="mb-1 flex flex-wrap items-center gap-2">
          {viewToggle}
          <span className="text-[11px] text-faint">
            새 문단 = 빈 줄, 강제 줄바꿈 = 줄 끝 공백 2개
          </span>
        </div>
        <textarea
          ref={taRef}
          defaultValue={mdRef.current}
          rows={rows}
          spellCheck={false}
          onInput={markDirty}
          className="cm-source"
          aria-label={`${path} 마크다운 소스 편집`}
        />
      </div>
    );
  }

  return (
    <div className="my-1">
      <div className="mb-1 flex flex-wrap items-center gap-2">{viewToggle}</div>
      {focused && (
        <InlineToolbar editorRef={ceRef} active={active} onCommand={onCommand} />
      )}
      <div
        ref={ceRef}
        contentEditable
        suppressContentEditableWarning
        role="textbox"
        aria-multiline
        aria-label={`${path} 편집`}
        spellCheck={false}
        onInput={() => {
          markDirty();
          refreshActive();
        }}
        onKeyDown={onKeyDown}
        onKeyUp={refreshActive}
        onMouseUp={refreshActive}
        onPaste={onPaste}
        onFocus={() => {
          setFocused(true);
          refreshActive();
        }}
        onBlur={(e) => {
          // 툴바 버튼으로의 포커스 이동은 유지(툴바가 사라지지 않게)
          const next = e.relatedTarget as Node | null;
          if (next && (e.currentTarget.parentElement?.contains(next) ?? false)) return;
          setFocused(false);
          // 편집 세션이 끝나는 시점에 서식 잔재(빈 볼드/스팬·인접 조각) 정리 —
          // 타이핑 의도(커서 위 빈 <strong>)와 충돌하지 않는 안전한 타이밍.
          if (ceRef.current) normalizeInlineDom(ceRef.current);
        }}
        className={`cm-editable ${
          dense ? "concept-prose concept-prose--inherit" : "concept-prose"
        }`}
      />
    </div>
  );
}

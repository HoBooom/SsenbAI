"use client";

import type { ActiveStyles } from "@/lib/inline-edit-commands";
import {
  clearStyleSpan,
  readActiveStyles,
  toggleAlign,
  toggleBold,
  toggleItalic,
  toggleStyleSpan,
  type AlignValue,
  type ColorValue,
  type SizeValue,
} from "@/lib/inline-edit-commands";

/**
 * WYSIWYG 필드 상단 고정 미니 툴바 (F-CONTENT-001 슬라이스2).
 * [B] · 색(기본·파랑·강조·회색) · 크기(기본·작게·크게) · 정렬(좌·중·우).
 * 버튼 mousedown에서 preventDefault → 편집 영역의 선택 영역을 잃지 않는다.
 * 각 명령은 editorRef의 contentEditable에 직접 DOM 조작(execCommand 스타일 금지).
 */

const COLORS: Array<{ value: ColorValue; label: string; swatch: string }> = [
  { value: "ink", label: "검정", swatch: "var(--color-ink)" },
  { value: "primary", label: "파랑", swatch: "var(--color-primary)" },
  { value: "emphasis", label: "강조", swatch: "var(--color-emphasis)" },
  { value: "muted", label: "회색", swatch: "var(--color-muted)" },
];
const SIZES: Array<{ value: SizeValue; label: string }> = [
  { value: "small", label: "작게" },
  { value: "large", label: "크게" },
];
const ALIGNS: Array<{ value: AlignValue; label: string; glyph: string }> = [
  { value: "left", label: "좌", glyph: "⇤" },
  { value: "center", label: "가운데", glyph: "≡" },
  { value: "right", label: "우", glyph: "⇥" },
];

export function InlineToolbar({
  editorRef,
  active,
  onCommand,
}: {
  editorRef: React.RefObject<HTMLDivElement | null>;
  active: ActiveStyles;
  /** 명령 실행 후 dirty 표시 + active 재계산 트리거 */
  onCommand: () => void;
}) {
  const run = (fn: (root: HTMLDivElement) => void) => {
    const root = editorRef.current;
    if (!root) return;
    fn(root);
    onCommand();
  };
  // mousedown 기본 동작 차단으로 포커스/선택 유지
  const hold = (e: React.MouseEvent) => e.preventDefault();

  return (
    <div className="cm-toolbar" role="toolbar" aria-label="서식">
      <div className="cm-tool-group">
        <button
          type="button"
          className={`cm-tool ${active.bold ? "cm-tool--on" : ""}`}
          onMouseDown={hold}
          onClick={() => run((root) => toggleBold(root))}
          title="볼드 (Cmd/Ctrl+B)"
          aria-pressed={active.bold}
        >
          <b>B</b>
        </button>
        <button
          type="button"
          className={`cm-tool ${active.italic ? "cm-tool--on" : ""}`}
          onMouseDown={hold}
          onClick={() => run((root) => toggleItalic(root))}
          title="기울임 (Cmd/Ctrl+I)"
          aria-pressed={active.italic}
        >
          <i>I</i>
        </button>
      </div>

      <span className="cm-tool-sep" />
      <div className="cm-tool-group">
        <span className="cm-tool-label">색</span>
        <button
          type="button"
          className={`cm-tool ${active.color === null ? "cm-tool--on" : ""}`}
          onMouseDown={hold}
          onClick={() => run((root) => clearStyleSpan(root, "data-color"))}
          title="기본 색"
        >
          기본
        </button>
        {COLORS.map((c) => (
          <button
            key={c.value}
            type="button"
            className={`cm-tool ${active.color === c.value ? "cm-tool--on" : ""}`}
            onMouseDown={hold}
            onClick={() => run((root) => toggleStyleSpan(root, "data-color", c.value))}
            title={`색: ${c.label}`}
            aria-pressed={active.color === c.value}
          >
            <span
              aria-hidden
              style={{
                width: 10,
                height: 10,
                borderRadius: 9999,
                background: c.swatch,
                display: "inline-block",
              }}
            />
          </button>
        ))}
      </div>

      <span className="cm-tool-sep" />
      <div className="cm-tool-group">
        <span className="cm-tool-label">크기</span>
        <button
          type="button"
          className={`cm-tool ${active.size === null ? "cm-tool--on" : ""}`}
          onMouseDown={hold}
          onClick={() => run((root) => clearStyleSpan(root, "data-size"))}
          title="기본 크기"
        >
          기본
        </button>
        {SIZES.map((s) => (
          <button
            key={s.value}
            type="button"
            className={`cm-tool ${active.size === s.value ? "cm-tool--on" : ""}`}
            onMouseDown={hold}
            onClick={() => run((root) => toggleStyleSpan(root, "data-size", s.value))}
            title={`크기: ${s.label}`}
            aria-pressed={active.size === s.value}
          >
            {s.value === "small" ? "A⁻" : "A⁺"}
          </button>
        ))}
      </div>

      <span className="cm-tool-sep" />
      <div className="cm-tool-group">
        <span className="cm-tool-label">정렬</span>
        {ALIGNS.map((a) => (
          <button
            key={a.value}
            type="button"
            className={`cm-tool ${active.align === a.value ? "cm-tool--on" : ""}`}
            onMouseDown={hold}
            onClick={() => run((root) => toggleAlign(root, a.value))}
            title={`정렬: ${a.label}`}
            aria-pressed={active.align === a.value}
          >
            {a.glyph}
          </button>
        ))}
      </div>
    </div>
  );
}

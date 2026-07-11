/**
 * contentEditable DOM → markdown serializer for the inline concept editor.
 * Browser-only (separated from inline-md.ts so that module stays DOM-free and
 * headlessly compilable for the round-trip test).
 *
 * Inverse of inline-md.docToHtml under normal editing. Recognizes exactly the
 * WYSIWYG node set: paragraphs (<p>/<div>, optional data-align), bold
 * (<strong>/<b>), hard break (<br> → `  \n`), protected atoms
 * (<span class="cm-atom" data-raw>), and [슬라이스2] style spans
 * (<span data-color|data-size> → canonical `<span data-…>…</span>`). Unknown
 * elements are unwrapped (defensive against browser/paste artifacts).
 */

const COLORS = new Set(["primary", "emphasis", "muted", "ink"]);
const SIZES = new Set(["small", "large"]);
const ALIGNS = new Set(["center", "right"]); // left = default, never serialized

/** Canonical style-span markdown for a <span data-color|data-size> element, or null. */
function styleSpanMarkdown(el: HTMLElement): string | null {
  const color = el.getAttribute("data-color");
  const size = el.getAttribute("data-size");
  const validColor = color && COLORS.has(color) ? color : null;
  const validSize = size && SIZES.has(size) ? size : null;
  if (!validColor && !validSize) return null;
  const inner = inlineFromChildren(el);
  // 내용 없는 인라인 스팬(편집 잔재)은 마크다운에 남기지 않는다(2026-07-08)
  if (!inner.trim()) return inner;
  let attrs = "";
  if (validColor) attrs += ` data-color="${validColor}"`;
  if (validSize) attrs += ` data-size="${validSize}"`;
  return `<span${attrs}>${inner}</span>`;
}

function nodeInline(node: Node): string {
  if (node.nodeType === Node.TEXT_NODE) {
    // NBSP that browsers inject for spacing → normal space.
    // 텍스트 노드 안의 raw '\n'(pre-wrap 컨텍스트에서 붙여넣기·일부 브라우저의
    // insertLineBreak가 삽입)은 에디터에서 줄바꿈으로 **보이므로**, 렌더에서도
    // 살아남게 직렬화한다(2026-07-08): 단일 '\n' = 하드브레이크 `  \n`,
    // 연속 '\n' 런(붙여넣은 빈 줄) = 문단 구분 `\n\n`. 소프트브레이크로 두면
    // CommonMark가 공백으로 접어 "줄바꿈이 사라지는" 불일치가 생긴다.
    return (node.textContent ?? "")
      .replace(new RegExp("\\u00A0", "g"), " ")
      .replace(/(?:[ \t]*\n)+/g, (run) =>
        run.split("\n").length - 1 >= 2 ? "\n\n" : "  \n"
      );
  }
  if (node.nodeType !== Node.ELEMENT_NODE) return "";
  const el = node as HTMLElement;
  const tag = el.tagName;

  if (tag === "BR") return "  \n";
  // protected atom (frozen inline) — must precede generic span handling
  if (el.classList.contains("cm-atom")) return el.getAttribute("data-raw") ?? "";
  // [슬라이스2] style span → canonical markdown (drops invalid/absent style attrs → unwrap)
  if (tag === "SPAN") {
    const md = styleSpanMarkdown(el);
    if (md !== null) return md;
    // span without valid style attrs → unwrap (browser/paste wrapper)
    return inlineFromChildren(el);
  }
  // 빈/공백뿐인 볼드·이탤릭(커서만 두고 토글한 잔재)은 마커 없이 내용만 —
  // `<strong></strong>`이 `****`로 직렬화돼 마크다운에 쌓이는 버그 방지(2026-07-08).
  if (tag === "STRONG" || tag === "B") {
    const inner = inlineFromChildren(el);
    return inner.trim() ? "**" + inner + "**" : inner;
  }
  if (tag === "EM" || tag === "I") {
    const inner = inlineFromChildren(el);
    return inner.trim() ? "*" + inner + "*" : inner;
  }
  // nested block inside inline context → treat as paragraph break
  if (tag === "P" || tag === "DIV") return "\n\n" + inlineFromChildren(el);
  // unknown wrapper (font, u, …) → unwrap
  return inlineFromChildren(el);
}

function inlineFromChildren(el: HTMLElement): string {
  let out = "";
  el.childNodes.forEach((c) => {
    out += nodeInline(c);
  });
  return out;
}

function isBlock(node: Node): boolean {
  if (node.nodeType !== Node.ELEMENT_NODE) return false;
  const tag = (node as HTMLElement).tagName;
  return tag === "P" || tag === "DIV" || tag === "UL" || tag === "OL" || tag === "HR";
}

/**
 * <ul>/<ol> → flat markdown list (2026-07-08). 항목별 위생(꼬리 공백 제거) 적용,
 * ordered는 start부터 재번호(항목 추가/삭제 후 자연 번호 유지, 구분자 '.'/')'
 * 는 data-delim으로 보존). 빈 항목은 드롭.
 */
function listMarkdown(el: HTMLElement): string {
  const ordered = el.tagName === "OL";
  const start = ordered ? Number(el.getAttribute("start") ?? "1") || 1 : 1;
  const delim = ordered && el.getAttribute("data-delim") === ")" ? ")" : ".";
  const lines: string[] = [];
  el.childNodes.forEach((li) => {
    if (li.nodeType !== Node.ELEMENT_NODE || (li as HTMLElement).tagName !== "LI") return;
    const inner = inlineFromChildren(li as HTMLElement)
      .replace(/\*\*\*\*/g, "")
      .replace(/^(?:  \n)+/, "")
      .replace(/[ \t]+$/, "")
      .replace(/(  \n)+$/, "");
    if (inner.trim() === "") return;
    lines.push(`${ordered ? `${start + lines.length}${delim} ` : "- "}${inner}`);
  });
  return lines.join("\n");
}

/** Wraps a block's inner markdown in the align span if the block carries data-align. */
function wrapAlign(inner: string, node: Node): string {
  if (node.nodeType !== Node.ELEMENT_NODE) return inner;
  const align = (node as HTMLElement).getAttribute("data-align");
  if (align && ALIGNS.has(align)) return `<span data-align="${align}">${inner}</span>`;
  return inner;
}

/**
 * Serializes the editor root back to markdown. Top-level block elements become
 * `\n\n`-separated paragraphs (with optional `<span data-align>` wrapper); stray
 * inline nodes at the root are gathered into an implicit paragraph.
 *
 * 정준 위생(재편집 가능성 보장): 문단 끝 trailing space/tab 제거(내부 `  \n`
 * 하드브레이크는 보존), 공백뿐인 문단(연속 Enter·선두/말미 빈 문단) 드롭. 위생은
 * 정렬 래핑 **전에** 내용에 적용해 trailing space가 `</span>` 안쪽에 갇히지 않게 한다.
 */
export function serializeDom(root: HTMLElement): string {
  // 문단 선두의 하드브레이크(  \n)는 브라우저가 원자 토큰 앞에서 <p>를 분할할 때
  // 끼워 넣는 <br> 아티팩트 — 시각 잔재이므로 함께 정리한다(2026-07-08).
  // `****`는 인접한 볼드 조각(<strong>a</strong><strong>b</strong> → **a****b**)의
  // 이음매 — 하나의 볼드로 접합한다(빈 볼드 잔재 `****`도 함께 소거).
  const hygiene = (s: string) =>
    s
      .replace(/\*\*\*\*/g, "")
      .replace(/^(?:  \n)+/, "")
      .replace(/[ \t]+$/, "")
      .replace(/(  \n)+$/, "");
  const blocks: string[] = [];
  let pending: string | null = null;
  const flush = () => {
    if (pending !== null) {
      blocks.push(hygiene(pending));
      pending = null;
    }
  };
  root.childNodes.forEach((node) => {
    if (isBlock(node)) {
      flush();
      const el = node as HTMLElement;
      if (el.tagName === "UL" || el.tagName === "OL") {
        blocks.push(listMarkdown(el));
        return;
      }
      if (el.tagName === "HR") {
        blocks.push(el.getAttribute("data-raw") ?? "---");
        return;
      }
      const inner = hygiene(inlineFromChildren(el));
      blocks.push(wrapAlign(inner, node));
    } else {
      pending = (pending ?? "") + nodeInline(node);
    }
  });
  flush();
  return blocks.filter((b) => b.trim() !== "").join("\n\n");
}

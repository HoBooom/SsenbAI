/**
 * Lossless WYSIWYG ↔ markdown+KaTeX round-trip model for the inline concept
 * editor (F-CONTENT-001 slice1 + slice2). Pure, dependency-free by design so it
 * can be unit-round-tripped headlessly (scripts/roundtrip-check.mjs) AND shared
 * by the browser editor.
 *
 * Contract (decision-inline-editor.md §3, content-schema §3.2, api-spec §7.3):
 *  - 볼드 `**..**`, 문단 `\n\n`, 강제 줄바꿈(하드브레이크) `  \n`.
 *  - 수식 `$..$`/`$$..$$`, 코드스팬 `` `..` ``, 링크 `[..](..)`, 이미지 `![..](..)`,
 *    그 외 원시 HTML 태그 `<..>` = **원자 보호 토큰**(문자 편집 불가, 원본 문자열 그대로 복원).
 *  - **[슬라이스2] 제한 스타일 스팬** = 1급 편집 노드(원자가 아님):
 *      · 색  `<span data-color="primary|emphasis|muted|ink">…</span>`
 *      · 크기 `<span data-size="small|large">…</span>` (한 span에 color·size 복수 허용)
 *      · 정렬 `<span data-align="left|center|right">…</span>` = **문단 전체 단일 래퍼**(블록 속성)
 *    값은 디자인 토큰 enum만. 닫힘 없는 스팬·enum 밖 값·비허용 속성(style=/class=)은 소스 폴백.
 *    직렬화 정준형: span 속성 순서 `data-color`→`data-size` 고정, 정렬 `left`는 기본값이라 미직렬화.
 *  - 안전 노드(문단·볼드·하드브레이크·텍스트·원자·스타일 스팬·블록 정렬)만이면 WYSIWYG,
 *    그 외 마크다운 구조(헤딩·목록·인용·표·코드펜스·소프트 줄바꿈 등) 포함 시 SOURCE 모드.
 *  - 불변식: `serialize(parse(x)) === x`. 위배 시 자동 SOURCE 폴백(조용한 재작성 금지).
 *
 * WYSIWYG 판정은 이중으로 보장한다: (1) 토크나이저가 안전 노드만 인식,
 * (2) 재직렬화가 원문과 바이트 동일할 때만 wysiwyg 확정 — 아니면 source.
 */

/* ------------------------------------------------------------------ model */

export type SpanColor = "primary" | "emphasis" | "muted" | "ink";
export type SpanSize = "small" | "large";
export type Align = "left" | "center" | "right";

export interface AtomNode {
  t: "atom";
  raw: string;
}
export type Inline =
  | { t: "text"; v: string }
  | { t: "bold"; c: Inline[] }
  | { t: "em"; c: Inline[] }
  | { t: "br" }
  | { t: "span"; color?: SpanColor; size?: SpanSize; c: Inline[] }
  | AtomNode;

/** 목록 항목 — marker는 원문 그대로("- ", "3. ") 보존해 바이트 왕복을 보장한다. */
export interface ListItem {
  marker: string;
  nodes: Inline[];
}

/**
 * A block: paragraph (inline nodes + optional alignment), a flat list
 * (2026-07-08 — bullet `- `/ordered `N. `·`N) ` 단일 수준, 항목=한 줄), or a
 * thematic break. Doc = list of blocks. `align === "left"` (default) is never
 * serialized.
 */
export interface Block {
  align?: Align;
  nodes: Inline[];
  /** present → 이 블록은 목록(문단 아님). nodes는 비어 있다. */
  list?: ListItem[];
  /** present → 수평선(thematic break). 원문 마커("---" 등) 그대로 보존. */
  hr?: string;
}
export type Doc = Block[];

export type FieldMode = "wysiwyg" | "source";

export interface FieldAnalysis {
  mode: FieldMode;
  /** present only when mode==="wysiwyg" */
  doc?: Doc;
  /**
   * true = 원문에 비의미 공백 아티팩트(선두/말미 빈 문단·문단 끝 trailing space —
   * 과거 편집 저장물)가 있어 정준형으로 수용됨. 저장 시 정준형으로 직렬화된다
   * (의미 무손실 공백 정규화 — 조용한 *내용* 재작성 아님).
   */
  normalized?: boolean;
}

/* ----------------------------------------------------- style-span enums */

const COLORS = new Set<string>(["primary", "emphasis", "muted", "ink"]);
const SIZES = new Set<string>(["small", "large"]);
const ALIGNS = new Set<string>(["left", "center", "right"]);

interface StyleAttrs {
  color?: SpanColor;
  size?: SpanSize;
  align?: Align;
}

/**
 * Parses a `<span ...>` opening tag's attributes.
 *  - null      : not a clean `<span …>` open tag shape (caller falls back to atom).
 *  - "plain"   : a span with NO data-color/size/align attr → treat as opaque atom
 *                (literal — preserves slice1 behavior for arbitrary spans).
 *  - "invalid" : style-shaped (has ≥1 data-color/size/align) but violates the
 *                allow-list (bad enum value / extra attr / malformed) → SOURCE.
 *  - StyleAttrs: valid style span.
 */
function parseSpanAttrs(openTag: string): "plain" | "invalid" | StyleAttrs | null {
  const shape = /^<span((?:\s+[^\s=<>]+(?:="[^"<>]*")?)*)\s*>$/.exec(openTag);
  if (!shape) return null;
  const attrStr = shape[1];
  const attrRe = /\s+([^\s=<>]+)="([^"<>]*)"/g;
  const attrs: Array<[string, string]> = [];
  let styleShaped = false;
  let m: RegExpExecArray | null;
  while ((m = attrRe.exec(attrStr))) {
    const key = m[1];
    if (key === "data-color" || key === "data-size" || key === "data-align") {
      styleShaped = true;
    }
    attrs.push([key, m[2]]);
  }
  // Leftover (valueless/malformed attr, e.g. `disabled`, `data-color=x` unquoted):
  // strip all well-formed `k="v"` attrs, anything non-ws remaining = malformed.
  const remainder = attrStr.replace(attrRe, "").trim();
  if (remainder.length > 0) {
    return /data-(color|size|align)/.test(attrStr) ? "invalid" : "plain";
  }
  if (!styleShaped) return "plain";

  const res: StyleAttrs = {};
  const seen = new Set<string>();
  for (const [k, v] of attrs) {
    if (seen.has(k)) return "invalid";
    seen.add(k);
    if (k === "data-color") {
      if (!COLORS.has(v)) return "invalid";
      res.color = v as SpanColor;
    } else if (k === "data-size") {
      if (!SIZES.has(v)) return "invalid";
      res.size = v as SpanSize;
    } else if (k === "data-align") {
      if (!ALIGNS.has(v)) return "invalid";
      res.align = v as Align;
    } else {
      // style-shaped span carrying any other attribute (class/style/data-foo)
      return "invalid";
    }
  }
  return res;
}

const isSpanOpenTag = (tag: string) => /^<span(\s[^<>]*)?>$/.test(tag);
const isSpanCloseTag = (tag: string) => /^<\/span\s*>$/.test(tag);

/**
 * Finds the `<` index of the `</span>` matching the span whose content starts
 * at `from`. Depth-counts nested `<span…>`; skips protected atoms (math/code/
 * links) so a `<` or `</span>` inside `$…$` never mis-closes. -1 = no match /
 * unclosed / unsafe atom encountered.
 */
function findSpanClose(s: string, from: number): number {
  let depth = 1;
  let j = from;
  while (j < s.length) {
    if (s[j] === "<") {
      const gt = s.indexOf(">", j);
      if (gt < 0) return -1;
      const tag = s.slice(j, gt + 1);
      if (isSpanOpenTag(tag)) {
        depth++;
        j = gt + 1;
        continue;
      }
      if (isSpanCloseTag(tag)) {
        depth--;
        if (depth === 0) return j;
        j = gt + 1;
        continue;
      }
      // other tag → opaque, skip
      j = gt + 1;
      continue;
    }
    const atom = matchAtom(s, j);
    if (atom === "unsafe") return -1;
    if (atom) {
      j = atom.end;
      continue;
    }
    j++;
  }
  return -1;
}

type SpanMatch =
  | { node: { t: "span"; color?: SpanColor; size?: SpanSize; c: Inline[] }; end: number }
  | "unsafe"
  | null;

/**
 * Matches an inline style span (`data-color`/`data-size`, NOT `data-align` —
 * align is a block-level wrapper) starting at `i`. Called BEFORE matchAtom so
 * valid style spans become editable nodes rather than opaque atoms.
 */
function matchStyleSpanInline(s: string, i: number): SpanMatch {
  if (!s.startsWith("<span", i)) return null;
  const gt = s.indexOf(">", i);
  if (gt < 0) return null; // matchAtom will report unsafe
  const openTag = s.slice(i, gt + 1);
  if (openTag.includes("\n")) return null;
  const attrs = parseSpanAttrs(openTag);
  if (attrs === null || attrs === "plain") return null; // → atom fallback (literal)
  if (attrs === "invalid") return "unsafe"; // style-shaped but bad → SOURCE
  if (attrs.align) return "unsafe"; // align is block-only; inline data-align → SOURCE
  if (!attrs.color && !attrs.size) return "unsafe";
  const closeIdx = findSpanClose(s, gt + 1);
  // 블록 안에 닫힘이 없는 열린 스타일 스팬(여러 문단을 감싸는 래퍼의 여는/닫는
  // 태그가 각각 독립 문단인 저작 패턴) → SOURCE 강등 대신 원자 칩으로 동결
  // (2026-07-08). 닫는 태그 `</span>`는 matchAtom의 태그 원자로 자연 처리된다.
  if (closeIdx < 0) return null;
  const closeGt = s.indexOf(">", closeIdx);
  const inner = s.slice(gt + 1, closeIdx);
  const children = tokenizeSpanInner(inner);
  if (children === null) return "unsafe";
  return {
    node: { t: "span", color: attrs.color, size: attrs.size, c: children },
    end: closeGt + 1,
  };
}

/** Full-block `<span data-align="…">…</span>` wrapper (align-only). */
function matchFullAlignWrapper(b: string): { align: Align; inner: string } | null {
  if (!b.startsWith("<span")) return null;
  const gt = b.indexOf(">");
  if (gt < 0) return null;
  const openTag = b.slice(0, gt + 1);
  const attrs = parseSpanAttrs(openTag);
  if (attrs === null || attrs === "plain" || attrs === "invalid") return null;
  if (!attrs.align || attrs.color || attrs.size) return null; // align-only
  const closeIdx = findSpanClose(b, gt + 1);
  if (closeIdx < 0) return null;
  const closeGt = b.indexOf(">", closeIdx);
  if (closeGt + 1 !== b.length) return null; // wrapper must span the whole block
  return { align: attrs.align, inner: b.slice(gt + 1, closeIdx) };
}

/* ------------------------------------------------------------- atom match */

type AtomMatch = { raw: string; end: number } | "unsafe" | null;

/** Matches a protected inline atom starting at `i`. */
function matchAtom(s: string, i: number): AtomMatch {
  const c = s[i];

  // math — $$..$$ or $..$
  if (c === "$") {
    if (s[i + 1] === "$") {
      const k = s.indexOf("$$", i + 2);
      if (k < 0) return "unsafe";
      return { raw: s.slice(i, k + 2), end: k + 2 };
    }
    const k = s.indexOf("$", i + 1);
    if (k < 0) return "unsafe";
    return { raw: s.slice(i, k + 1), end: k + 1 };
  }

  // code span — run of N backticks closed by the same run
  if (c === "`") {
    let run = 1;
    while (s[i + run] === "`") run++;
    const close = "`".repeat(run);
    const k = s.indexOf(close, i + run);
    if (k < 0) return "unsafe";
    return { raw: s.slice(i, k + run), end: k + run };
  }

  // image ![..](..)
  if (c === "!" && s[i + 1] === "[") return matchLink(s, i, true);
  // link [..](..)
  if (c === "[") return matchLink(s, i, false);

  // raw HTML tag <..> (single line, tag-shaped) — non-style spans land here
  if (c === "<") {
    const k = s.indexOf(">", i + 1);
    if (k < 0) return "unsafe";
    const seg = s.slice(i, k + 1);
    if (seg.includes("\n")) return "unsafe";
    if (!/^<\/?[a-zA-Z!][^<>]*>$/.test(seg)) return "unsafe";
    return { raw: seg, end: k + 1 };
  }

  return null;
}

function matchLink(s: string, i: number, isImage: boolean): AtomMatch {
  const b = isImage ? i + 1 : i;
  if (s[b] !== "[") return null;
  const close1 = s.indexOf("]", b + 1);
  // `[...]` with no closing `]`, or not followed by `(...)`, is NOT a link/image —
  // treat the `[`/`!` as a literal char (matches how the renderer shows bare brackets),
  // so bracket-in-prose(예: `**[전체 데이터셋 D]**`) stays WYSIWYG.
  if (close1 < 0) return null;
  if (s[close1 + 1] !== "(") return null;
  const close2 = s.indexOf(")", close1 + 2);
  if (close2 < 0) return null;
  const raw = s.slice(i, close2 + 1);
  if (raw.includes("\n")) return "unsafe";
  return { raw, end: close2 + 1 };
}

/* --------------------------------------------------------- block markers */

/** True if the line starting at `i` begins with an unsafe block construct. */
function unsafeLineStart(s: string, i: number): boolean {
  const rest = s.slice(i);
  return (
    /^#{1,6}\s/.test(rest) || // heading
    /^>/.test(rest) || // blockquote
    /^[-*+]\s/.test(rest) || // bullet list
    /^\d+[.)]\s/.test(rest) || // ordered list
    /^(-{3,}|\*{3,}|_{3,})\s*$/.test(rest.split("\n")[0]) || // thematic break
    /^(```|~~~)/.test(rest) || // fenced code
    /^( {4}|\t)/.test(rest) // indented code
  );
}

/* --------------------------------------------------------------- tokenize */

/** Tokenizes one paragraph block. Returns null on any unsafe construct. */
function tokenizeBlock(s: string): Inline[] | null {
  const nodes: Inline[] = [];
  let buf = "";
  let i = 0;
  let atLineStart = true;
  const flush = () => {
    if (buf) {
      nodes.push({ t: "text", v: buf });
      buf = "";
    }
  };

  while (i < s.length) {
    if (atLineStart) {
      if (unsafeLineStart(s, i)) return null;
      atLineStart = false;
    }
    const ch = s[i];

    // hard break "  \n"
    if (ch === " " && s[i + 1] === " " && s[i + 2] === "\n") {
      flush();
      nodes.push({ t: "br" });
      i += 3;
      atLineStart = true;
      continue;
    }
    // lone soft break / stray newline → not WYSIWYG-safe
    if (ch === "\n") return null;
    // table pipe → not safe
    if (ch === "|") return null;

    // style span (must precede atom so valid style spans become editable nodes)
    const sp = matchStyleSpanInline(s, i);
    if (sp === "unsafe") return null;
    if (sp) {
      flush();
      nodes.push(sp.node);
      i = sp.end;
      continue;
    }

    // protected atom
    const atom = matchAtom(s, i);
    if (atom === "unsafe") return null;
    if (atom) {
      flush();
      nodes.push({ t: "atom", raw: atom.raw });
      i = atom.end;
      continue;
    }

    // bold **..**
    if (ch === "*" && s[i + 1] === "*") {
      const bold = matchBold(s, i);
      if (bold) {
        flush();
        nodes.push({ t: "bold", c: bold.children });
        i = bold.end;
        continue;
      }
      // unmatched ** — treat literally
      buf += "**";
      i += 2;
      continue;
    }
    // italic *..* — 1급 편집 노드(2026-07-08). 매칭 실패 시 리터럴 '*'
    // (CommonMark도 unmatched '*'를 리터럴로 렌더 — 왕복 바이트 동일성 게이트가 안전망).
    if (ch === "*") {
      const em = matchEm(s, i);
      if (em) {
        flush();
        nodes.push({ t: "em", c: em.children });
        i = em.end;
        continue;
      }
      buf += "*";
      i += 1;
      continue;
    }

    buf += ch;
    i += 1;
  }
  flush();
  return nodes;
}

/**
 * Matches `*..*` (italic) at `i`, skipping atoms/style-spans/bold while scanning
 * for the close. Conservative CommonMark subset: opener must be followed by a
 * non-space, closer must be preceded by a non-space. Fail → caller emits a
 * literal '*' (never forces SOURCE) — the round-trip identity gate guarantees
 * bytes are preserved either way.
 */
function matchEm(
  s: string,
  i: number
): { children: Inline[]; end: number } | null {
  const nxt = s[i + 1];
  if (nxt === undefined || nxt === " " || nxt === "\n" || nxt === "*") return null;
  let j = i + 1;
  while (j < s.length) {
    if (s[j] === "\n") return null;
    const sp = matchStyleSpanInline(s, j);
    if (sp === "unsafe") return null;
    if (sp) {
      j = sp.end;
      continue;
    }
    const atom = matchAtom(s, j);
    if (atom === "unsafe") return null;
    if (atom) {
      j = atom.end;
      continue;
    }
    if (s[j] === "*" && s[j + 1] === "*") {
      const bold = matchBold(s, j);
      if (bold) {
        j = bold.end;
        continue;
      }
      j += 2; // 리터럴 '**'
      continue;
    }
    if (s[j] === "*") {
      if (s[j - 1] === " ") {
        // 닫힘 조건(직전 비공백) 미충족 — 후보 아님, 계속 스캔
        j += 1;
        continue;
      }
      const inner = s.slice(i + 1, j);
      const children = tokenizeSpanInner(inner);
      if (children === null) return null;
      return { children, end: j + 1 };
    }
    j += 1;
  }
  return null;
}

/** Matches `**..**` at `i`, skipping atoms/style-spans while searching the close. */
function matchBold(
  s: string,
  i: number
): { children: Inline[]; end: number } | null {
  let j = i + 2;
  while (j < s.length) {
    if (s[j] === "\n") return null; // no line breaks inside bold (slice1)
    const sp = matchStyleSpanInline(s, j);
    if (sp === "unsafe") return null;
    if (sp) {
      j = sp.end;
      continue;
    }
    const atom = matchAtom(s, j);
    if (atom === "unsafe") return null;
    if (atom) {
      j = atom.end;
      continue;
    }
    if (s[j] === "*" && s[j + 1] === "*") {
      const inner = s.slice(i + 2, j);
      const children = tokenizeInnerBold(inner);
      if (children === null) return null;
      return { children, end: j + 2 };
    }
    j += 1;
  }
  return null;
}

/** Inner tokenizer for bold content: text + atoms + style spans + em (no nested bold). */
function tokenizeInnerBold(s: string): Inline[] | null {
  const nodes: Inline[] = [];
  let buf = "";
  let i = 0;
  const flush = () => {
    if (buf) {
      nodes.push({ t: "text", v: buf });
      buf = "";
    }
  };
  while (i < s.length) {
    const ch = s[i];
    if (ch === "\n" || ch === "|") return null;
    const sp = matchStyleSpanInline(s, i);
    if (sp === "unsafe") return null;
    if (sp) {
      flush();
      nodes.push(sp.node);
      i = sp.end;
      continue;
    }
    const atom = matchAtom(s, i);
    if (atom === "unsafe") return null;
    if (atom) {
      flush();
      nodes.push({ t: "atom", raw: atom.raw });
      i = atom.end;
      continue;
    }
    if (ch === "*") {
      const em = matchEm(s, i);
      if (em) {
        flush();
        nodes.push({ t: "em", c: em.children });
        i = em.end;
        continue;
      }
      buf += "*";
      i += 1;
      continue;
    }
    buf += ch;
    i += 1;
  }
  flush();
  return nodes;
}

/** Inner tokenizer for style-span content: text + atoms + bold + nested spans. */
function tokenizeSpanInner(s: string): Inline[] | null {
  const nodes: Inline[] = [];
  let buf = "";
  let i = 0;
  const flush = () => {
    if (buf) {
      nodes.push({ t: "text", v: buf });
      buf = "";
    }
  };
  while (i < s.length) {
    const ch = s[i];
    if (ch === "\n" || ch === "|") return null; // spans are single-line
    const sp = matchStyleSpanInline(s, i);
    if (sp === "unsafe") return null;
    if (sp) {
      flush();
      nodes.push(sp.node);
      i = sp.end;
      continue;
    }
    const atom = matchAtom(s, i);
    if (atom === "unsafe") return null;
    if (atom) {
      flush();
      nodes.push({ t: "atom", raw: atom.raw });
      i = atom.end;
      continue;
    }
    if (ch === "*" && s[i + 1] === "*") {
      const bold = matchBold(s, i);
      if (bold) {
        flush();
        nodes.push({ t: "bold", c: bold.children });
        i = bold.end;
        continue;
      }
      buf += "**";
      i += 2;
      continue;
    }
    if (ch === "*") {
      const em = matchEm(s, i);
      if (em) {
        flush();
        nodes.push({ t: "em", c: em.children });
        i = em.end;
        continue;
      }
      buf += "*";
      i += 1;
      continue;
    }
    buf += ch;
    i += 1;
  }
  flush();
  return nodes;
}

/**
 * Parses a flat list block: every line `- item` (bullet) or `N. item` (ordered,
 * 마커 원문 보존). 혼합·중첩·다른 마커(`*`/`+`/`N)`)·빈 항목은 지원하지 않음 → null.
 */
function parseListBlock(b: string): Block | null {
  const lines = b.split("\n");
  const bullet = /^- (.+)$/;
  const ordered = /^(\d+)([.)]) (.+)$/;
  const isBullet = bullet.test(lines[0]);
  const isOrdered = !isBullet && ordered.test(lines[0]);
  if (!isBullet && !isOrdered) return null;
  const items: ListItem[] = [];
  let delim: string | null = null;
  for (const line of lines) {
    if (isBullet) {
      const m = bullet.exec(line);
      if (!m) return null; // 혼합 마커/연속 줄(다중 행 항목) → 미지원
      const nodes = tokenizeBlock(m[1]);
      if (nodes === null) return null;
      items.push({ marker: "- ", nodes });
    } else {
      const m = ordered.exec(line);
      if (!m) return null;
      if (delim === null) delim = m[2];
      else if (delim !== m[2]) return null; // '.'과 ')' 혼용 → 미지원
      const nodes = tokenizeBlock(m[3]);
      if (nodes === null) return null;
      items.push({ marker: `${m[1]}${m[2]} `, nodes });
    }
  }
  return { nodes: [], list: items };
}

/** Parses one block string into a Block (hr, list, align wrapper, or paragraph). */
function parseBlock(b: string): Block | null {
  if (/^(-{3,}|\*{3,}|_{3,})$/.test(b)) return { nodes: [], hr: b };
  if (/^(- |\d+[.)] )/.test(b)) return parseListBlock(b);
  const aw = matchFullAlignWrapper(b);
  if (aw) {
    const nodes = tokenizeBlock(aw.inner);
    if (nodes === null) return null;
    return { align: aw.align, nodes };
  }
  const nodes = tokenizeBlock(b);
  if (nodes === null) return null;
  return { nodes };
}

/* -------------------------------------------------------------- serialize */

export function serializeInline(n: Inline): string {
  switch (n.t) {
    case "text":
      return n.v;
    case "br":
      return "  \n";
    case "bold":
      return "**" + n.c.map(serializeInline).join("") + "**";
    case "em":
      return "*" + n.c.map(serializeInline).join("") + "*";
    case "atom":
      return n.raw;
    case "span": {
      let attrs = "";
      if (n.color) attrs += ` data-color="${n.color}"`;
      if (n.size) attrs += ` data-size="${n.size}"`;
      return `<span${attrs}>` + n.c.map(serializeInline).join("") + "</span>";
    }
  }
}

export function serialize(doc: Doc): string {
  return doc
    .map((block) => {
      if (block.hr) return block.hr;
      if (block.list) {
        return block.list
          .map((it) => it.marker + it.nodes.map(serializeInline).join(""))
          .join("\n");
      }
      const inner = block.nodes.map(serializeInline).join("");
      if (block.align && block.align !== "left") {
        return `<span data-align="${block.align}">${inner}</span>`;
      }
      return inner;
    })
    .join("\n\n");
}

/* ------------------------------------------------------------------ parse */

/**
 * 비의미 공백 아티팩트만 제거하는 정준화 — 의미(단어·문장·하드브레이크·원자)는 불변.
 *  - 선두의 빈 줄들(빈 첫 문단), 말미의 모든 공백(빈 마지막 문단·`\n  \n` 잔여 포함)
 *  - 3개 이상 연속 개행(빈 중간 문단) → `\n\n`
 *  - 각 문단 끝의 trailing space/tab (문단 내부 `  \n` 하드브레이크는 보존)
 */
export function canonicalizeWs(md: string): string {
  const trimmed = md.replace(/^[ \t]*(?:\n[ \t]*)+/, "").replace(/[\s]+$/, "");
  return trimmed
    .split(/\n[ \t]*(?:\n[ \t]*)+/) // 문단 경계(사이 공백 줄 포함)
    .map((b) => b.replace(/[ \t]+$/, ""))
    .filter((b) => b.trim() !== "")
    .join("\n\n");
}

/**
 * Parses a markdown field into a WYSIWYG doc, or falls back to SOURCE mode.
 * WYSIWYG는 (1) 바이트 동일 왕복, 또는 (2) **공백 아티팩트만 다른** 경우
 * (canonicalizeWs 후 바이트 동일 — normalized 표시)에만 반환한다(안전망).
 * 그 외 구조/의미 차이는 전부 SOURCE(조용한 재작성 금지).
 */
export function parseField(md: string): FieldAnalysis {
  const tryParse = (input: string): Doc | null => {
    const doc: Doc = [];
    for (const b of input.split("\n\n")) {
      const block = parseBlock(b);
      if (block === null) return null;
      doc.push(block);
    }
    return serialize(doc) === input ? doc : null;
  };

  const exact = tryParse(md);
  if (exact) return { mode: "wysiwyg", doc: exact };

  // 공백 아티팩트 자가 치유: 정준화 후 무손실이면 WYSIWYG 수용(저장 시 정준형)
  const canon = canonicalizeWs(md);
  if (canon !== md) {
    const healed = tryParse(canon);
    if (healed) return { mode: "wysiwyg", doc: healed, normalized: true };
  }
  return { mode: "source" };
}

/** Convenience: WYSIWYG-safe? */
export function isWysiwygSafe(md: string): boolean {
  return parseField(md).mode === "wysiwyg";
}

/* --------------------------------------------------------------- doc→html */

function escHtml(t: string): string {
  return t.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}
function escAttr(t: string): string {
  return escHtml(t).replace(/"/g, "&quot;");
}

function inlineToHtml(n: Inline): string {
  switch (n.t) {
    case "text":
      return escHtml(n.v);
    case "br":
      return "<br>";
    case "bold":
      return "<strong>" + n.c.map(inlineToHtml).join("") + "</strong>";
    case "em":
      return "<em>" + n.c.map(inlineToHtml).join("") + "</em>";
    case "atom":
      return (
        `<span class="cm-atom" contenteditable="false" data-raw="${escAttr(n.raw)}">` +
        escHtml(n.raw) +
        `</span>`
      );
    case "span": {
      let attrs = "";
      if (n.color) attrs += ` data-color="${escAttr(n.color)}"`;
      if (n.size) attrs += ` data-size="${escAttr(n.size)}"`;
      // editable (no contenteditable=false) — style spans are 1급 편집 노드
      return `<span class="cm-span"${attrs}>` + n.c.map(inlineToHtml).join("") + "</span>";
    }
  }
}

/** doc → contentEditable innerHTML. Empty paragraphs get a <br> so they render. */
export function docToHtml(doc: Doc): string {
  return doc
    .map((block) => {
      if (block.hr) {
        const raw = block.hr === "---" ? "" : ` data-raw="${escAttr(block.hr)}"`;
        return `<hr${raw}>`;
      }
      if (block.list) {
        const first = block.list[0]?.marker ?? "- ";
        const lis = block.list
          .map((it) => `<li>${it.nodes.map(inlineToHtml).join("") || "<br>"}</li>`)
          .join("");
        if (first === "- ") return `<ul>${lis}</ul>`;
        const om = /^(\d+)([.)]) $/.exec(first);
        const start = om ? Number(om[1]) : 1;
        const delim = om?.[2] ?? ".";
        const startAttr = start !== 1 ? ` start="${start}"` : "";
        const delimAttr = delim !== "." ? ` data-delim=")"` : "";
        return `<ol${startAttr}${delimAttr}>${lis}</ol>`;
      }
      const inner = block.nodes.map(inlineToHtml).join("");
      const alignAttr =
        block.align && block.align !== "left"
          ? ` data-align="${escAttr(block.align)}"`
          : "";
      return `<p${alignAttr}>${inner || "<br>"}</p>`;
    })
    .join("");
}

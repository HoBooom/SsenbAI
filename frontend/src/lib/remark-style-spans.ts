/**
 * remark (mdast) plugin — targeted conversion of the F-CONTENT-001 슬라이스2
 * "제한 스타일 스팬"(content-schema §3.2) into real elements, WITHOUT enabling
 * global raw-HTML (no rehype-raw). Only these exact patterns + enum values are
 * converted; every other raw HTML node is left untouched, so it renders exactly
 * as before (literal escaped text) — existing content 회귀 0.
 *
 * Recognized (inline `html` node pairs within one parent's children):
 *   <span data-color="primary|emphasis|muted|ink">…</span>
 *   <span data-size="small|large">…</span>            (color·size 복수 허용)
 *   <span data-align="left|center|right">…</span>     (문단 전체 래퍼; block처럼 렌더)
 *
 * Matched pairs → a node carrying `data.hName="span"` + `data.hProperties`
 * (the documented mdast→hast bridge; same mechanism remark-math uses). Children
 * between the tags are transformed recursively so nested spans / bold / KaTeX
 * math keep rendering. Values are validated enums → controlled `span` output,
 * so there is no XSS/raw-style surface (no `style=`, no arbitrary tags).
 */

const COLORS = new Set(["primary", "emphasis", "muted", "ink"]);
const SIZES = new Set(["small", "large"]);
const ALIGNS = new Set(["left", "center", "right"]);

interface MdNode {
  type: string;
  value?: string;
  children?: MdNode[];
  data?: { hName?: string; hProperties?: Record<string, string> };
}

/**
 * If `value` is a valid style-span OPEN tag, returns its hProperties (data-*),
 * else null. Only data-color/data-size/data-align (enum-valid) are allowed; any
 * other attribute, bad enum value, or malformed tag → null (left literal).
 */
function parseStyleOpen(value: string): Record<string, string> | null {
  const shape = /^<span((?:\s+[^\s=<>]+="[^"<>]*")+)\s*>$/.exec(value);
  if (!shape) return null;
  const attrStr = shape[1];
  // reject any leftover (malformed/unquoted attr)
  const attrRe = /\s+([^\s=<>]+)="([^"<>]*)"/g;
  if (attrStr.replace(attrRe, "").trim().length > 0) return null;
  attrRe.lastIndex = 0;
  const props: Record<string, string> = {};
  const seen = new Set<string>();
  let m: RegExpExecArray | null;
  while ((m = attrRe.exec(attrStr))) {
    const [, key, val] = m;
    if (seen.has(key)) return null;
    seen.add(key);
    if (key === "data-color") {
      if (!COLORS.has(val)) return null;
    } else if (key === "data-size") {
      if (!SIZES.has(val)) return null;
    } else if (key === "data-align") {
      if (!ALIGNS.has(val)) return null;
    } else {
      return null; // class/style/data-foo → not our pattern
    }
    props[key] = val;
  }
  return Object.keys(props).length ? props : null;
}

const isAnySpanOpen = (v: string) => /^<span(\s[^<>]*)?>$/.test(v);
const isSpanClose = (v: string) => /^<\/span\s*>$/.test(v);

function isHtml(n: MdNode): boolean {
  return n.type === "html" && typeof n.value === "string";
}

/** Rebuilds a children list: matched style-span pairs → styledSpan nodes (recursive). */
function transform(nodes: MdNode[]): MdNode[] {
  const out: MdNode[] = [];
  for (let i = 0; i < nodes.length; i++) {
    const n = nodes[i];
    if (isHtml(n)) {
      // 편집자가 직접 입력한 <br>/<br/>는 실제 줄바꿈으로(2026-07-08). 속성 없는
      // br만 — 다른 태그·속성 있는 raw HTML은 종전대로 리터럴 유지.
      if (/^<br\s*\/?>$/i.test(n.value as string)) {
        out.push({ type: "break" });
        continue;
      }
      const props = parseStyleOpen(n.value as string);
      if (props) {
        // find the matching close, depth-counting any nested spans
        let depth = 1;
        let j = i + 1;
        for (; j < nodes.length; j++) {
          const v = nodes[j];
          if (!isHtml(v)) continue;
          const val = v.value as string;
          if (isAnySpanOpen(val)) depth++;
          else if (isSpanClose(val)) {
            depth--;
            if (depth === 0) break;
          }
        }
        if (j < nodes.length) {
          const inner = transform(nodes.slice(i + 1, j));
          out.push({
            type: "styledSpan",
            data: { hName: "span", hProperties: props },
            children: inner,
          });
          i = j;
          continue;
        }
        // unmatched open → leave literal (fall through)
      }
    }
    if (Array.isArray(n.children)) n.children = transform(n.children);
    out.push(n);
  }
  return out;
}

/** unified plugin factory. Pass the factory itself: `remarkPlugins={[remarkStyleSpans]}`. */
export function remarkStyleSpans() {
  return (tree: MdNode) => {
    if (Array.isArray(tree.children)) tree.children = transform(tree.children);
  };
}

/**
 * Browser-only DOM surgery for the inline editor toolbar (F-CONTENT-001 슬라이스2).
 *
 * 계약: execCommand 스타일 명령(foreColor/fontSize 등) 금지 — 그것들은 `style=`
 * 속성을 만들어 "원시 hex/style 금지" 계약을 위반한다. 대신 직접 DOM 조작으로
 * `<span data-color|data-size>`(색·크기)·`<p data-align>`(문단 정렬)만 생성/해제한다.
 * 볼드는 슬라이스1 그대로 execCommand('bold')(스타일 속성이 아니라 <strong>).
 */

export type ColorValue = "primary" | "emphasis" | "muted" | "ink";
export type SizeValue = "small" | "large";
export type AlignValue = "left" | "center" | "right";

export interface ActiveStyles {
  bold: boolean;
  italic: boolean;
  color: ColorValue | null;
  size: SizeValue | null;
  align: AlignValue;
}

/** Current selection Range if it lives inside `root`, else null. */
function selRange(root: HTMLElement): Range | null {
  const sel = window.getSelection();
  if (!sel || sel.rangeCount === 0) return null;
  const r = sel.getRangeAt(0);
  if (!root.contains(r.commonAncestorContainer)) return null;
  return r;
}

/** Nearest ancestor <span> (within root) carrying `attr` (=== value if given). */
function enclosingStyleSpan(
  root: HTMLElement,
  node: Node | null,
  attr: string,
  value?: string
): HTMLElement | null {
  let el: Node | null = node && node.nodeType === Node.ELEMENT_NODE ? node : node?.parentNode ?? null;
  while (el && el !== root) {
    if (el.nodeType === Node.ELEMENT_NODE) {
      const e = el as HTMLElement;
      if (e.tagName === "SPAN" && !e.classList.contains("cm-atom")) {
        const v = e.getAttribute(attr);
        if (v != null && (value === undefined || v === value)) return e;
      }
    }
    el = el.parentNode;
  }
  return null;
}

/** Nearest ancestor matching one of `tags` (uppercase) within root. */
function enclosingTag(root: HTMLElement, node: Node | null, tags: string[]): HTMLElement | null {
  let el: Node | null = node && node.nodeType === Node.ELEMENT_NODE ? node : node?.parentNode ?? null;
  while (el && el !== root) {
    if (el.nodeType === Node.ELEMENT_NODE && tags.includes((el as HTMLElement).tagName)) {
      return el as HTMLElement;
    }
    el = el.parentNode;
  }
  return null;
}

function unwrap(el: HTMLElement): void {
  const parent = el.parentNode;
  if (!parent) return;
  while (el.firstChild) parent.insertBefore(el.firstChild, el);
  parent.removeChild(el);
}

/** Remove one style attr; if the span carries no data-color/size left → unwrap it. */
function removeSpanAttr(el: HTMLElement, attr: string): void {
  el.removeAttribute(attr);
  if (!el.getAttribute("data-color") && !el.getAttribute("data-size")) {
    unwrap(el);
  }
}

function reselect(node: Node): void {
  const sel = window.getSelection();
  if (!sel) return;
  const r = document.createRange();
  r.selectNodeContents(node);
  sel.removeAllRanges();
  sel.addRange(r);
}

/**
 * 인라인 서식 정규화 — 편집 잔재가 마크다운에 쌓이지 않게 한다(2026-07-08).
 *  1) 빈 husk 제거: 내용 없는 스타일 스팬·볼드·이탤릭(커서만 두고 토글한 잔재,
 *     분할/추출 부산물) — `<strong></strong>`이 `****`로 쌓이는 버그의 근원.
 *  2) 인접 병합: 속성이 완전히 같은 이웃 스팬, 이웃 볼드(<strong><strong>),
 *     이웃 이탤릭을 하나로 접합(재적용/분할 후 조각 잔재 정리).
 */
export function normalizeInlineDom(root: HTMLElement): void {
  // 1) 빈 요소 제거 (안쪽부터 — 중첩 빈 껍데기 연쇄 제거)
  const empties = () =>
    [...root.querySelectorAll("span[data-color], span[data-size], strong, b, em, i")].filter(
      (el) => !el.classList.contains("cm-atom") && !(el.textContent ?? "").trim()
    );
  for (let guard = 0; guard < 5; guard++) {
    const found = empties();
    if (found.length === 0) break;
    found.forEach((el) => el.remove());
  }
  // 2) 인접 동일 서식 병합
  const sameFormat = (a: HTMLElement, b: HTMLElement): boolean => {
    if (a.tagName !== b.tagName && !(/^(STRONG|B)$/.test(a.tagName) && /^(STRONG|B)$/.test(b.tagName)) && !(/^(EM|I)$/.test(a.tagName) && /^(EM|I)$/.test(b.tagName))) {
      return false;
    }
    if (a.tagName === "SPAN") {
      return (
        !b.classList.contains("cm-atom") &&
        a.getAttribute("data-color") === b.getAttribute("data-color") &&
        a.getAttribute("data-size") === b.getAttribute("data-size")
      );
    }
    return true;
  };
  root
    .querySelectorAll("span[data-color], span[data-size], strong, b, em, i")
    .forEach((elNode) => {
      const el = elNode as HTMLElement;
      if (!el.isConnected || el.classList.contains("cm-atom")) return;
      let next = el.nextSibling;
      while (
        next &&
        next.nodeType === Node.ELEMENT_NODE &&
        sameFormat(el, next as HTMLElement)
      ) {
        const n = next as HTMLElement;
        while (n.firstChild) el.appendChild(n.firstChild);
        next = n.nextSibling;
        n.remove();
      }
    });
}

/** @deprecated 내부 후방 호환 별칭 — normalizeInlineDom 사용 */
function cleanupHusks(root: HTMLElement): void {
  normalizeInlineDom(root);
}

/**
 * 선택 영역이 `attr`를 가진 스팬 E **안쪽 일부**일 때, E를 선택 경계에서 3조각
 * (앞/선택/뒤)으로 분할하고 "선택 부분만 담은" 가운데 스팬(E 재사용)을 반환한다.
 * 앞/뒤 조각은 E의 원래 속성(색·크기 모두)을 그대로 유지한 클론으로 감싼다.
 * 선택이 E 전체를 덮으면 분할 없이 E를 그대로 반환. E가 없으면 null.
 *
 * 이 분할이 없으면 부분 선택에 색을 덧입힐 때마다 스팬이 중첩으로 쌓인다
 * (2026-07-08 사용자 보고 버그).
 */
function isolateSelectionWithin(
  root: HTMLElement,
  r: Range,
  attr: string
): HTMLElement | null {
  const E = enclosingStyleSpan(root, r.commonAncestorContainer, attr);
  if (!E) return null;
  if (r.toString() === (E.textContent ?? "")) return E;
  const sc = r.startContainer;
  const so = r.startOffset;
  const ec = r.endContainer;
  const eo = r.endOffset;
  try {
    // 뒤쪽 조각 먼저(앞 경계를 흔들지 않도록), 그다음 앞쪽 조각을 추출.
    const after = document.createRange();
    after.setStart(ec, eo);
    after.setEnd(E, E.childNodes.length);
    const fragA = after.extractContents();
    const before = document.createRange();
    before.setStart(E, 0);
    before.setEnd(sc, so);
    const fragB = before.extractContents();
    const parent = E.parentNode;
    if (parent && fragB.textContent) {
      const cb = E.cloneNode(false) as HTMLElement;
      cb.appendChild(fragB);
      parent.insertBefore(cb, E);
    }
    if (parent && fragA.textContent) {
      const ca = E.cloneNode(false) as HTMLElement;
      ca.appendChild(fragA);
      parent.insertBefore(ca, E.nextSibling);
    }
    return E;
  } catch {
    return null;
  }
}

/**
 * 색/크기 적용 — **항상 SET**(토글 아님, 2026-07-08 변경). 해제는 "기본" 버튼
 * (clearStyleSpan)이 전담한다. 이전의 "같은 값이면 스팬 전체 제거" 토글은
 * 큰 스팬 안에서 재적용이 불가능해지는 버그("빨강 재설정이 안 됨")의 원인이었다.
 * 선택이 기존 스팬 일부면 그 스팬을 분할해 선택 부분만 새 값으로 — 중첩 없음.
 */
export function toggleStyleSpan(
  root: HTMLElement,
  attr: "data-color" | "data-size",
  value: string
): boolean {
  const r = selRange(root);
  if (!r || r.collapsed) return false;
  const iso = isolateSelectionWithin(root, r, attr);
  if (iso) {
    iso.setAttribute(attr, value);
    iso.querySelectorAll(`span[${attr}]`).forEach((el) =>
      removeSpanAttr(el as HTMLElement, attr)
    );
    cleanupHusks(root);
    reselect(iso);
    return true;
  }
  const span = document.createElement("span");
  span.setAttribute(attr, value);
  try {
    const frag = r.extractContents();
    frag.querySelectorAll?.(`span[${attr}]`).forEach((el) =>
      removeSpanAttr(el as HTMLElement, attr)
    );
    span.appendChild(frag);
    r.insertNode(span);
  } catch {
    return false;
  }
  cleanupHusks(root);
  reselect(span);
  return true;
}

/**
 * 색/크기 해제(기본으로). 선택이 스팬 일부면 분할해 **선택 부분만** 해제하고,
 * 커서만 있으면(선택 없음) 감싸는 스팬 전체를 해제한다.
 */
export function clearStyleSpan(root: HTMLElement, attr: "data-color" | "data-size"): boolean {
  const r = selRange(root);
  if (!r) return false;
  if (r.collapsed) {
    const enc = enclosingStyleSpan(root, r.commonAncestorContainer, attr);
    if (!enc) return false;
    removeSpanAttr(enc, attr);
    cleanupHusks(root);
    return true;
  }
  const iso = isolateSelectionWithin(root, r, attr);
  if (iso) {
    iso.querySelectorAll(`span[${attr}]`).forEach((el) =>
      removeSpanAttr(el as HTMLElement, attr)
    );
    removeSpanAttr(iso, attr);
    cleanupHusks(root);
    return true;
  }
  let changed = false;
  root.querySelectorAll(`span[${attr}]`).forEach((el) => {
    if (r.intersectsNode(el)) {
      removeSpanAttr(el as HTMLElement, attr);
      changed = true;
    }
  });
  cleanupHusks(root);
  return changed;
}

/** Toggle paragraph alignment on the block containing the caret. left = default (attr 제거). */
export function toggleAlign(root: HTMLElement, value: AlignValue): boolean {
  const r = selRange(root);
  if (!r) return false;
  const block = enclosingTag(root, r.startContainer, ["P", "DIV"]);
  if (!block) return false;
  const current = block.getAttribute("data-align");
  if (value === "left" || current === value) {
    block.removeAttribute("data-align");
  } else {
    block.setAttribute("data-align", value);
  }
  return true;
}

/** Toggle bold — execCommand('bold') produces <strong>, not a style attr (slice1 규약). */
export function toggleBold(root?: HTMLElement): void {
  document.execCommand("bold");
  // 선택이 있을 때만 정규화 — 커서만 두고 토글해 "이어서 볼드로 타이핑"하려는
  // 의도(브라우저가 만든 빈 <strong> 삽입점)를 지우지 않기 위함.
  const sel = window.getSelection();
  if (root && sel && !sel.isCollapsed) normalizeInlineDom(root);
}

/** Toggle italic — execCommand('italic') produces <em>/<i> (serializeDom이 `*..*`로 직렬화). */
export function toggleItalic(root?: HTMLElement): void {
  document.execCommand("italic");
  const sel = window.getSelection();
  if (root && sel && !sel.isCollapsed) normalizeInlineDom(root);
}

/** Reads current selection styles to drive toolbar active states. */
export function readActiveStyles(root: HTMLElement): ActiveStyles {
  const r = selRange(root);
  if (!r) return { bold: false, italic: false, color: null, size: null, align: "left" };
  const colorEl = enclosingStyleSpan(root, r.commonAncestorContainer, "data-color");
  const sizeEl = enclosingStyleSpan(root, r.commonAncestorContainer, "data-size");
  const block = enclosingTag(root, r.startContainer, ["P", "DIV"]);
  let bold = false;
  try {
    bold = document.queryCommandState("bold");
  } catch {
    bold = !!enclosingTag(root, r.commonAncestorContainer, ["STRONG", "B"]);
  }
  let italic = false;
  try {
    italic = document.queryCommandState("italic");
  } catch {
    italic = !!enclosingTag(root, r.commonAncestorContainer, ["EM", "I"]);
  }
  const align = (block?.getAttribute("data-align") as AlignValue | null) ?? "left";
  return {
    bold,
    italic,
    color: (colorEl?.getAttribute("data-color") as ColorValue | null) ?? null,
    size: (sizeEl?.getAttribute("data-size") as SizeValue | null) ?? null,
    align,
  };
}

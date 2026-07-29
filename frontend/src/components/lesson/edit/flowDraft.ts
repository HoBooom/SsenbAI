import type { ConceptFlowBlock, ConceptFlowLeafBlock } from "@/lib/types";
import type { FlowDraftEntry } from "@/components/concept/ConceptFlow";
import { setByPath } from "./paths";

/**
 * flow 구조 편집 초안(주피터식 블록 편집)의 순수 트리 연산.
 *
 * SectionView에서 분리한 이유: 접기 영역(2026-07-28)이 들어오며 초안이 1단 중첩
 * 트리가 됐고, 삽입·이동·중첩 안팎 이동·저장 조립이 React 상태와 얽히면 검증할
 * 방법이 없다. 여기 함수들은 모두 **입력을 변형하지 않고 새 트리를 반환**한다.
 *
 * 안정 키(k) 규약: 모든 블록은 중첩 여부와 무관하게 자기 키를 갖고, 편집 필드의
 * registry 경로는 언제나 `flow.{k}.{field}`다. 그래서 블록을 접기 안팎으로 옮겨도
 * 편집 중이던 값이 그대로 따라간다.
 */

/** 초안 트리를 평탄화(자기 자신 + 자식). 배치된 viz 집계 등 전체 순회용. */
export function flattenDraft(entries: FlowDraftEntry[]): FlowDraftEntry[] {
  return entries.flatMap((e) => [e, ...(e.children ?? [])]);
}

/** flow 블록 배열 → 초안 트리(안정 키 부여). nextKey는 키 발급기. */
export function toDraftEntries(
  flow: ConceptFlowBlock[],
  nextKey: () => string
): FlowDraftEntry[] {
  return flow.map((block) => {
    const entry: FlowDraftEntry = { k: nextKey(), block };
    if (block.type === "collapse") {
      entry.children = block.blocks.map((child) => ({ k: nextKey(), block: child }));
    }
    return entry;
  });
}

/** parentK가 가리키는 목록(없으면 최상위)만 fn으로 갈아끼운 새 트리. */
export function editList(
  entries: FlowDraftEntry[],
  parentK: string | null | undefined,
  fn: (list: FlowDraftEntry[]) => FlowDraftEntry[]
): FlowDraftEntry[] {
  if (!parentK) return fn(entries);
  return entries.map((e) =>
    e.k === parentK ? { ...e, children: fn(e.children ?? []) } : e
  );
}

export function insertEntry(
  entries: FlowDraftEntry[],
  index: number,
  parentK: string | null | undefined,
  entry: FlowDraftEntry
): FlowDraftEntry[] {
  return editList(entries, parentK, (list) => {
    const next = [...list];
    next.splice(index, 0, entry);
    return next;
  });
}

/** 삭제 — 지워진 항목을 함께 돌려준다(호출자가 보관 풀로 옮길 수 있게). */
export function removeEntry(
  entries: FlowDraftEntry[],
  index: number,
  parentK: string | null | undefined
): { entries: FlowDraftEntry[]; removed: FlowDraftEntry | null } {
  let removed: FlowDraftEntry | null = null;
  const next = editList(entries, parentK, (list) => {
    removed = list[index] ?? null;
    return list.filter((_, i) => i !== index);
  });
  return { entries: next, removed };
}

/** 같은 목록 안에서 위(-1)/아래(+1) 이동. 경계를 넘으면 그대로. */
export function moveEntry(
  entries: FlowDraftEntry[],
  index: number,
  dir: -1 | 1,
  parentK: string | null | undefined
): FlowDraftEntry[] {
  return editList(entries, parentK, (list) => {
    const j = index + dir;
    if (j < 0 || j >= list.length) return list;
    const next = [...list];
    [next[index], next[j]] = [next[j], next[index]];
    return next;
  });
}

/** 접기 영역의 기본 상태(학습자가 처음 볼 때 접힘/펼침) 토글. */
export function toggleDefaultOpen(
  entries: FlowDraftEntry[],
  k: string
): FlowDraftEntry[] {
  return entries.map((e) =>
    e.k === k && e.block.type === "collapse"
      ? { ...e, block: { ...e.block, default_open: !(e.block.default_open ?? false) } }
      : e
  );
}

/** 인접 접기 영역이 있는지 — 위 우선, 없으면 아래(UI의 ⤵ 노출 조건과 같은 규칙). */
export function adjacentCollapseIndex(
  entries: FlowDraftEntry[],
  index: number
): number {
  if (entries[index]?.block.type === "collapse") return -1;
  if (entries[index - 1]?.block.type === "collapse") return index - 1;
  if (entries[index + 1]?.block.type === "collapse") return index + 1;
  return -1;
}

/**
 * 최상위 블록을 인접 접기 영역 안으로 이동. 위 접기면 자식 맨 뒤, 아래 접기면 맨 앞에
 * 붙여 화면에서 이웃하던 순서를 지킨다. `transform`은 이동 직전 편집값 반영용.
 */
export function moveIntoCollapse(
  entries: FlowDraftEntry[],
  index: number,
  transform: (entry: FlowDraftEntry) => FlowDraftEntry = (e) => e
): FlowDraftEntry[] {
  const target = adjacentCollapseIndex(entries, index);
  if (target < 0) return entries;
  const entry = entries[index];
  const moved = transform(entry);
  const fromAbove = target < index;
  return entries
    .map((e, i) =>
      i !== target
        ? e
        : {
            ...e,
            children: fromAbove
              ? [...(e.children ?? []), moved]
              : [moved, ...(e.children ?? [])],
          }
    )
    .filter((_, i) => i !== index);
}

/** 접기 영역 안의 블록을 바깥(그 접기 바로 뒤)으로 빼낸다. */
export function moveOutOfCollapse(
  entries: FlowDraftEntry[],
  parentK: string,
  index: number,
  transform: (entry: FlowDraftEntry) => FlowDraftEntry = (e) => e
): FlowDraftEntry[] {
  const at = entries.findIndex((e) => e.k === parentK);
  if (at < 0) return entries;
  const child = entries[at].children?.[index];
  if (!child) return entries;
  const next = entries.map((e, i) =>
    i === at ? { ...e, children: (e.children ?? []).filter((_, j) => j !== index) } : e
  );
  next.splice(at + 1, 0, transform(child));
  return next;
}

/**
 * 초안 트리 + registry(경로별 최신 값) → 저장할 flow 배열.
 *
 * - 블록 순서·추가·삭제는 초안을 따르고, 산문 필드는 `flow.{k}.{field}`에서 수집한다.
 * - 내용 없는 텍스트 박스와 **비어 있는 접기 영역**은 저장하지 않는다(게이트 반려 대상).
 * - `default_open`이 false면 키를 생략한다(스키마 기본값 — 왕복 diff 최소화).
 */
export function buildFlowFromDraft(
  entries: FlowDraftEntry[],
  registry: Map<string, () => string>
): ConceptFlowBlock[] {
  const out: ConceptFlowBlock[] = [];
  for (const { k, block, children } of entries) {
    const b = structuredClone(block);
    const prefix = `flow.${k}.`;
    for (const [path, getValue] of registry) {
      if (path.startsWith(prefix)) {
        setByPath(b as unknown as Record<string, unknown>, path.slice(prefix.length), getValue());
      }
    }
    if (b.type === "text" && !b.body_md.trim()) continue;
    if (b.type === "collapse") {
      const inner = buildFlowFromDraft(children ?? [], registry) as ConceptFlowLeafBlock[];
      if (inner.length === 0) continue;
      b.blocks = inner;
      b.title = b.title.trim();
      if (!b.default_open) delete b.default_open;
    }
    out.push(b);
  }
  return out;
}

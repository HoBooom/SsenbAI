import type { ConceptSection } from "@/lib/types";

/**
 * dot-path로 편집 값을 반영한다. 숫자 세그먼트 = 배열 인덱스.
 * 예: "body.flow.2.body_md", "summary.narrative.what_md",
 *     "summary.formulas.0.note", "code_illustration.explanation_md".
 * 경로가 실재하지 않으면(부모 노드 부재) 조용히 무시(방어적).
 * root는 섹션 또는 flow 블록(구조 편집 초안) 등 편집 대상 객체.
 */
export function setByPath(
  root: ConceptSection | Record<string, unknown>,
  path: string,
  value: string
): void {
  const keys = path.split(".");
  let node: unknown = root;
  for (let i = 0; i < keys.length - 1; i++) {
    if (node == null || typeof node !== "object") return;
    node = (node as Record<string, unknown>)[keys[i]];
  }
  if (node == null || typeof node !== "object") return;
  (node as Record<string, unknown>)[keys[keys.length - 1]] = value;
}

"use client";

import { MarkdownKatex } from "@/components/concept/MarkdownKatex";
import { useConceptEdit } from "./ConceptEditContext";
import { InlineEditor } from "./InlineEditor";

/**
 * 편집 대상 markdown 필드 렌더러. 편집 모드가 아니거나 Provider가 없으면 기존
 * MarkdownKatex와 완전히 동일하게 렌더한다(학습자/타 페이지 무변경). 편집 모드에서는
 * InlineEditor(WYSIWYG 또는 소스 폴백)로 그 자리 편집.
 */
export function EditableMarkdown({
  path,
  body,
  dense = false,
}: {
  path: string;
  body: string;
  /** InlineEditor.dense와 동일 — 보조 텍스트(폰트 상속) */
  dense?: boolean;
}) {
  const { editing } = useConceptEdit();
  if (!editing) return <MarkdownKatex body={body} inheritSize={dense} />;
  return <InlineEditor path={path} value={body} dense={dense} />;
}

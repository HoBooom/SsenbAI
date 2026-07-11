"use client";

import ReactMarkdown from "react-markdown";
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";
import { remarkStyleSpans } from "@/lib/remark-style-spans";

/**
 * CommonMark 한국어 엣지케이스 보정: "**집합(set)**은"처럼 닫는 **(또는 이탤릭의
 * 단일 *)가 구두점(괄호·따옴표 등) 뒤 + 한글(조사) 앞에 오면 right-flanking
 * 규칙에 걸려 강조로 파싱되지 않고 리터럴 별표로 노출된다. 해당 별표 런 앞에
 * 폭 없는 문자(U+200B)를 삽입하면 "구두점 뒤" 조건이 풀려 정상 파싱된다.
 */
const KO_BOLD_EDGE = /([^\w\s*가-힣])(\*{1,2})(?=[가-힣])/g;

function fixKoreanEmphasis(body: string): string {
  return body.replace(KO_BOLD_EDGE, "$1​$2");
}

/** Renders concept body_md with KaTeX math ($...$ and $$...$$). */
export function MarkdownKatex({
  body,
  inheritSize = false,
}: {
  body: string;
  /** true면 본문 고정 크기(17px) 대신 부모 폰트 크기를 상속 — 정리 카드 기호표·노트 등 보조 텍스트용 */
  inheritSize?: boolean;
}) {
  return (
    <div className={inheritSize ? "concept-prose concept-prose--inherit" : "concept-prose"}>
      <ReactMarkdown
        remarkPlugins={[remarkMath, remarkStyleSpans]}
        rehypePlugins={[rehypeKatex]}
      >
        {fixKoreanEmphasis(body)}
      </ReactMarkdown>
    </div>
  );
}

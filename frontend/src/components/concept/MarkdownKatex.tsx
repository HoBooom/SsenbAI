"use client";

import { Children, isValidElement, type ReactNode } from "react";
import ReactMarkdown from "react-markdown";
import remarkMath from "remark-math";
import remarkGfm from "remark-gfm";
import rehypeKatex from "rehype-katex";
import { remarkStyleSpans } from "@/lib/remark-style-spans";
import { FencedPre, PromptCliCard } from "./FencedCode";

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

function textContent(node: ReactNode): string {
  if (typeof node === "string" || typeof node === "number") return String(node);
  if (!isValidElement(node)) return "";
  const props = node.props as { children?: ReactNode };
  return Children.toArray(props.children).map(textContent).join("");
}

/** 제한 스타일 스팬으로 만든 정확한 `<primary>prompt ></primary>` 표식만 CLI로 승격한다. */
function isPromptParagraph(children: ReactNode): boolean {
  const [first] = Children.toArray(children);
  if (!isValidElement(first)) return false;
  const props = first.props as { children?: ReactNode; "data-color"?: string };
  return props["data-color"] === "primary" && textContent(first).trim() === "prompt >";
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
      {/* remarkGfm: 표(table)·취소선·자동링크. 학습자료가 비교 표를 핵심
          설명 장치로 쓰므로 필수다(2026-07-20). remarkMath보다 뒤에 두어
          수식 파싱을 먼저 끝낸다. */}
      <ReactMarkdown
        remarkPlugins={[remarkMath, remarkGfm, remarkStyleSpans]}
        rehypePlugins={[rehypeKatex]}
        components={{
          // 표는 스스로 가로 스크롤한다 — 열이 많아도 본문(페인)이 옆으로
          // 밀리지 않도록 래퍼를 씌운다.
          table: ({ node: _node, ...props }) => (
            <div className="ssb-table-wrap ssb-scroll">
              <table {...props} />
            </div>
          ),
          // fenced 코드 블록 → 언어별 IDE/터미널/diff 카드(FencedCode, 2026-07-23).
          // 인라인 code 칩(.concept-prose code)은 그대로 유지된다.
          pre: ({ node: _node, children }) => <FencedPre>{children}</FencedPre>,
          // ML 코드 이해 섹션의 `prompt >` 문단은 실제 CLI 입력 카드로 보인다.
          // 정확한 표식만 감지하므로 일반 primary 색상 문단은 기존 렌더를 유지한다.
          p: ({ node: _node, children, ...props }) =>
            isPromptParagraph(children) ? (
              <PromptCliCard>{children}</PromptCliCard>
            ) : (
              <p {...props}>{children}</p>
            ),
        }}
      >
        {fixKoreanEmphasis(body)}
      </ReactMarkdown>
    </div>
  );
}

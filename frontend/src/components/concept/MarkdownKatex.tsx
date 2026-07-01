"use client";

import ReactMarkdown from "react-markdown";
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";

/** Renders concept body_md with KaTeX math ($...$ and $$...$$). */
export function MarkdownKatex({ body }: { body: string }) {
  return (
    <div className="concept-prose">
      <ReactMarkdown remarkPlugins={[remarkMath]} rehypePlugins={[rehypeKatex]}>
        {body}
      </ReactMarkdown>
    </div>
  );
}

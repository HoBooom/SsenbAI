"use client";

import type { ConceptCodeIllustration } from "@/lib/types";
import { classifyOutput } from "@/lib/verify";
import { PyCode, DictHintBadge } from "@/components/notebook/PyCode";
import { MarkdownKatex } from "./MarkdownKatex";
import { EditableMarkdown } from "@/components/lesson/edit/EditableMarkdown";
import { LockBadge } from "@/components/lesson/edit/LockBadge";

const OUT_LABEL: Record<string, string> = {
  stream: "출력 (stdout)",
  table: "출력 (표)",
  chart: "출력 (차트)",
  error: "출력 (에러 트레이스백)",
};

/**
 * 개념 섹션의 읽기 전용 예시 코드 셀 — 코드↔공식 매핑을 보여준다.
 * 실행 엔진 없음(정적 표시만). static_output은 항상 표시(reveal 로직 없음).
 * PyCode / MarkdownKatex만 재사용한다.
 */
export function CodeIllustration({
  code,
  pathPrefix,
}: {
  code: ConceptCodeIllustration;
  /** 편집 경로 접두사(예: "code_illustration" · "body.flow.3"). explanation만 편집(code 잠금). */
  pathPrefix?: string;
}) {
  const out = code.static_output;
  const type = out ? classifyOutput(out, false) : "stream";
  const isError = type === "error";

  return (
    <div className="mt-5 rounded-card border border-hairline bg-canvas p-5">
      {/* "코드로 보기 · NumPy" 헤더 라벨 제거(2026-07-09 사용자 요청) */}
      <div className="relative rounded-md border border-hairline bg-surface-code p-3.5">
        {pathPrefix && <LockBadge label="코드" />}
        {/* 인라인 사전 발견성 — 사전 토큰이 있으면 우상단에 "클릭" 힌트 배지 */}
        <DictHintBadge code={code.code} className="absolute -top-2.5 right-3 z-[1]" />
        <PyCode code={code.code} />
      </div>

      {out && (
        <div
          className={`mt-2 rounded-md border p-3 ${
            isError ? "border-err-border bg-err-surface" : "border-hairline bg-canvas"
          }`}
        >
          <p className="mb-1.5 text-[11px] text-faint">{OUT_LABEL[type]}</p>
          <pre
            className={`ssb-scroll m-0 overflow-x-auto whitespace-pre-wrap font-mono text-[12px] leading-relaxed ${
              isError ? "text-err" : "text-secondary"
            }`}
          >
            {out}
          </pre>
        </div>
      )}

      {code.explanation_md && (
        <div className="mt-3.5 border-t border-hairline pt-3.5">
          {pathPrefix ? (
            <EditableMarkdown
              path={`${pathPrefix}.explanation_md`}
              body={code.explanation_md}
            />
          ) : (
            <MarkdownKatex body={code.explanation_md} />
          )}
        </div>
      )}
    </div>
  );
}

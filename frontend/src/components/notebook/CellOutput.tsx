"use client";

import type { OutputType } from "@/lib/types";
import { classifyOutput } from "@/lib/verify";

const OUT_LABEL: Record<OutputType, string> = {
  stream: "출력 (stdout)",
  table: "출력 (표)",
  chart: "출력 (차트)",
  error: "출력 (에러 트레이스백)",
};

type OutputVariant = "attached" | "standalone" | "jupyter";

/**
 * static_output 공용 렌더러 — 개념 code 블록·코드 학습 모드·문제 풀기 모드가
 * 전부 이 컴포넌트를 쓴다(2026-07-20, 출력 가시성 개선).
 *
 * 시각 언어(Paper & Ink):
 *  - attached(기본): 코드 셀 프레임(rounded-md border-muted)의 하단 섹션으로 붙는다 —
 *    주피터처럼 "이 코드의 실행 결과"가 한 실행 단위로 읽히도록 border-t 구분선만 긋는다.
 *  - standalone: 문제 풀기 모드처럼 팔레트·버튼이 코드와 출력 사이에 있어 프레임으로
 *    묶을 수 없을 때 — 같은 잉크 테두리·표면·라벨을 단독 프레임으로 쓴다.
 *  - jupyter(2026-07-20, 코드 학습 모드): 좌측에 Out[n] 프롬프트 거터가 이미 출력임을
 *    말하므로 텍스트 라벨은 중복 — stream/table/chart는 시트 위 맨 <pre>(주피터의
 *    흰 문서 위 평문 출력 관례), error만 상태 점+라벨을 유지한 err 프레임(주피터도
 *    트레이스백만 착색 배경).
 *  - 표면(attached/standalone): code-inline(#EBECED) — 흰 본문·크림 코드와 구분되는
 *    터미널 밴드. 에러는 err-surface/err-border 유지(같은 원칙으로 라벨·점만 강화).
 *  - 라벨: 12px/600 + 상태 점(성공=success·에러=danger — 상태 점만 원형 허용).
 */
export function CellOutput({
  output,
  intentionalError = false,
  variant = "attached",
}: {
  output: string;
  intentionalError?: boolean;
  variant?: OutputVariant;
}) {
  // 출력이 없는 셀(데이터 생성 등 — static_output: "")은 아무것도 그리지 않는다.
  // 빈 프레임에 라벨만 남으면 "출력이 있었는데 비었다"로 오해된다(2026-07-20).
  if (!output.trim()) return null;

  const type = classifyOutput(output, intentionalError);
  const isError = type === "error";

  const pre = (
    <pre
      className={`ssb-scroll m-0 overflow-x-auto whitespace-pre-wrap font-mono text-[12.5px] leading-relaxed ${
        isError ? "text-err" : "text-ink"
      }`}
    >
      {output}
    </pre>
  );

  // jupyter + 비에러: Out[n] 거터 옆의 맨 출력 텍스트 — 프레임·라벨 없음.
  if (variant === "jupyter" && !isError) {
    return <div className="py-0.5">{pre}</div>;
  }

  // 곡률은 셀 프레임과 동일한 rounded-slot(3px) 수준 — attached는 프레임(3px)
  // 안쪽에 붙으므로 border 1px를 뺀 2px(2026-07-20 곡률 축소).
  const shell =
    variant === "attached"
      ? `rounded-b-[2px] border-t ${isError ? "border-err-border bg-err-surface" : "border-muted bg-code-inline"}`
      : `rounded-slot border ${isError ? "border-err-border bg-err-surface" : "border-muted bg-code-inline"}`;

  return (
    <div className={`${shell} px-3.5 py-3`}>
      <p
        className={`m-0 mb-2 flex items-center gap-1.5 text-[12px] font-semibold leading-none ${
          isError ? "text-err" : "text-secondary"
        }`}
      >
        <span
          aria-hidden
          className={`inline-block h-[7px] w-[7px] shrink-0 rounded-full ${
            isError ? "bg-err" : "bg-success"
          }`}
        />
        {OUT_LABEL[type]}
      </p>
      {pre}
    </div>
  );
}

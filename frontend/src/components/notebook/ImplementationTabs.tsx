"use client";

import type { Implementation, Stack } from "@/lib/types";

/**
 * 표시명 매핑 — i18n성 문자열이지 동작 분기가 아니다(계약 §5.1).
 * 여기에 없는 스택도 `stack` 원문으로 정상 렌더된다.
 */
const STACK_LABEL: Partial<Record<Stack, string>> = {
  python: "Python",
  numpy: "NumPy",
  pandas: "pandas",
  sql: "SQL",
  matplotlib: "Matplotlib",
  sklearn: "scikit-learn",
  xgboost: "XGBoost",
  pytorch: "PyTorch",
  torchvision: "torchvision",
  transformers: "Transformers",
  openai_compat_api: "OpenAI 호환 API",
  diffusers: "Diffusers",
  gymnasium: "Gymnasium",
  dockerfile: "Dockerfile",
  yaml: "YAML",
  cli: "CLI",
  onnx: "ONNX",
  cpp: "C++",
};

/**
 * 셀별 구현 탭. 구현이 2개 미만이면 아무것도 렌더하지 않는다(§4.0 자동 분기 —
 * 모드 플래그 없음). 탭 목록은 props의 `implementations` 순서를 그대로 따른다.
 */
export function ImplementationTabs({
  implementations,
  activeIndex,
  onChange,
}: {
  implementations: Implementation[];
  activeIndex: number;
  onChange: (index: number) => void;
}) {
  if (implementations.length < 2) return null;

  return (
    <div className="inline-flex rounded-pill border border-hairline p-[3px]">
      {implementations.map((impl, i) => {
        const active = i === activeIndex;
        const label = STACK_LABEL[impl.stack] ?? impl.stack;
        return (
          <button
            key={`${impl.stack}:${i}`}
            onClick={() => onChange(i)}
            aria-pressed={active}
            className={`rounded-pill px-3 py-1.5 text-[12px] transition-transform duration-100 active:scale-95 ${
              active ? "bg-primary text-on-dark" : "text-faint"
            }`}
          >
            {label}
            {impl.role === "scratch" && (
              <span className="ml-1 text-[11px] opacity-70">원리</span>
            )}
          </button>
        );
      })}
    </div>
  );
}

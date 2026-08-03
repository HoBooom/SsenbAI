/**
 * 진단 공용 프레젠테이션 조각 — 유형 칩 색 페어(Diagnosis.dc.html TYPES) + 칩 컴포넌트.
 * 유형 라벨: 결과 페이지는 서버 제공 areas[].label을 쓰고(계약 — 하드코딩 금지),
 * 세션 문항(리댁션)에는 라벨이 없으므로 퀴즈 화면만 이 표시용 폴백 라벨을 쓴다.
 */
import type { DiagnosticItemType } from "@/lib/types";

export const TYPE_STYLE: Record<DiagnosticItemType, { bg: string; fg: string; label: string }> = {
  math_model_link: { bg: "#EAE4F2", fg: "#6940A5", label: "수학-모델 연결" },
  code_reading: { bg: "#DDEBF1", fg: "#0B6E99", label: "코드 읽기" },
  ai_code_verification: { bg: "#FBE4E4", fg: "#E03E3E", label: "AI 코드 검증" },
  next_prompt_choice: { bg: "#FAEBDD", fg: "#D9730D", label: "다음 프롬프트 선택" },
  data_eval_judgment: { bg: "#FBF3DB", fg: "#DFAB01", label: "데이터·평가 판단" },
  pipeline_judgment: { bg: "#DDEDEA", fg: "#0F7B6C", label: "실무 파이프라인 판단" },
  // 레슨 퀴즈 전용(F-QUIZ-001) — 진단 6영역에는 들어가지 않지만 검수 콘솔이 같은
  // 큐에서 렌더하므로 칩이 필요하다.
  concept_check: { bg: "#EBECED", fg: "#64645F", label: "개념 이해 확인" },
};

export function TypeChip({
  itemType,
  label,
  small = false,
}: {
  itemType: DiagnosticItemType;
  /** 서버 제공 라벨(결과 areas[].label) — 미지정 시 표시용 폴백 */
  label?: string;
  small?: boolean;
}) {
  const t = TYPE_STYLE[itemType];
  return (
    <span
      className={`inline-block shrink-0 rounded-[3px] font-medium leading-[1.2] ${
        small ? "px-1.5 py-0.5 text-[11px]" : "px-2 py-0.5 text-[12px]"
      }`}
      style={{ background: t.bg, color: t.fg }}
    >
      {label ?? t.label}
    </span>
  );
}

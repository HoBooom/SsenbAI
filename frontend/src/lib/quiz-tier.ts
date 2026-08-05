/**
 * 절 점검 성적 → 등급 (2026-08-06).
 *
 * 커리큘럼 도트는 3색이지만 **결과를 읽는 화면**에서는 "여기부터"를 따로 세운다 —
 * 절반도 못 맞힌 절과 한 문항 놓친 절을 같은 색으로 두면 어디부터 손대야 하는지가
 * 다시 흐려진다. 장 진단 결과와 계정의 진단 기록이 같은 기준을 써야 하므로 여기 둔다.
 */

export type QuizTier = "solid" | "shaky" | "gap";

export function tierOf(correct: number, total: number): QuizTier {
  if (correct >= total) return "solid";
  return correct * 2 >= total ? "shaky" : "gap";
}

export const TIER_STYLE: Readonly<
  Record<QuizTier, { label: string; bg: string; fg: string }>
> = {
  solid: { label: "탄탄합니다", bg: "#DDEDEA", fg: "#0F7B6C" },
  shaky: { label: "복습 권장", bg: "#FBF3DB", fg: "#B08800" },
  gap: { label: "여기부터", bg: "#FBE4E4", fg: "#E03E3E" },
};

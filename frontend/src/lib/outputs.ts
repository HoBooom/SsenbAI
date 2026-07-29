/**
 * 셀 출력 이미지 자산 경로 해석 — contracts/notebook-cell-outputs.md §4 (D4·D10).
 *
 * `ImageOutput.src`는 레슨 `outputs/` 기준 **상대 경로**이고 base URL은 문서에 싣지
 * 않는다(`Notebook`에 필드를 더하면 시드 왕복 deep-diff가 깨진다) — `lessonId`에서
 * 파생한다. `vizAssetBaseUrl`(frames 자산)과 같은 규약·같은 public/ 소재다.
 */

/** "ml.problem-design" → "/content/ml/problem-design/outputs" */
export function outputsBase(lessonId: string): string {
  const [track, slug] = lessonId.split(".");
  // [향후] 편집기 이미지 업로드가 생기면 api 모드만 GET /lessons/{key}/outputs/{path}로
  // 전환한다(계약 §4 — P-Gate 유예). 그때도 이 함수 하나만 고치면 된다.
  return `/content/${track}/${slug}/outputs`;
}

/** 계약 §4 "경로 안전" — 절대경로·상위참조·프로토콜 금지. */
const SAFE_REL = /^[A-Za-z0-9][A-Za-z0-9._/-]*$/;

/**
 * 이미지 URL 조립. lessonId가 없거나 경로가 안전 규칙을 위반하면 `null`
 * (렌더러는 alt 텍스트로 폴백한다 — 깨진 `<img>`를 학습자에게 내보내지 않는다).
 */
export function outputAssetUrl(
  lessonId: string | undefined,
  src: string
): string | null {
  if (!lessonId) return null;
  if (!SAFE_REL.test(src) || src.includes("..")) return null;
  return `${outputsBase(lessonId)}/${src}`;
}

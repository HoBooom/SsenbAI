/**
 * MVP 공개 범위 — 단일 진실원천 (사용자 확정 2026-08-05).
 *
 * MVP에서는 수학·머신러닝 두 과목만 연다. 프로그래밍·데이터는 레슨 10개가 이미
 * 저작돼 있지만 MVP 범위 밖이라 함께 잠근다 — **저작 여부가 아니라 이 목록이
 * 노출을 결정한다.** 콘텐츠가 있다는 이유로 개별 화면에서 조건을 되살리면
 * 과목마다 판단이 갈려 다시 어긋나므로, 잠금 판정은 반드시 여기를 거친다.
 *
 * 정식 출시에서 과목을 열 때는 이 배열에 id를 더하기만 하면 커리큘럼 흐름 맵·
 * 상세·홈 로드맵이 함께 따라온다.
 */

/** curriculum-data.ts의 `CSubject.id` 기준. */
export const MVP_SUBJECT_IDS = ["math", "machine-learning"] as const;

const SUBJECT_SET: ReadonlySet<string> = new Set(MVP_SUBJECT_IDS);

/** MVP에서 열려 있는 과목인가. */
export function isMvpSubject(subjectId: string): boolean {
  return SUBJECT_SET.has(subjectId);
}

/** 잠긴 과목 칩 문구 — "준비 중"(콘텐츠 미저작)과 구분한다. */
export const MVP_LOCK_BADGE = "MVP 미제공";

/** 잠긴 과목 상세의 설명 문구. */
export const MVP_LOCK_NOTE =
  "MVP에서는 제공되지 않는 과목입니다. 정식 출시에서 순차적으로 열립니다.";

/**
 * 가격 페이지 공개 여부 (사용자 확정 2026-08-05 — MVP에서는 생략).
 *
 * 결제·구독(F-BILL-001)이 없는 동안에는 플랜을 보여 줘도 살 수가 없다. 내비·푸터
 * 링크를 지우는 것만으로는 URL 직접 입력이 남으므로 `/pricing` 라우트 자체를
 * 홈으로 돌려보낸다. 페이지 코드(PricingV2)는 지우지 않고 남겨 둔다 —
 * 결제가 붙으면 이 플래그만 true로 되돌리면 된다.
 */
export const MVP_PRICING_ENABLED = false;

/**
 * 커리큘럼 과목 id → 진단 과목 키.
 *
 * 두 곳이 서로 다른 이름을 쓴다(커리큘럼 "machine-learning" ↔ 진단 "ml").
 * 커리큘럼에서 "이 과목 진단"으로 넘어갈 때 이 표를 거친다.
 */
export const DIAGNOSIS_SUBJECT_KEY: Readonly<Record<string, string>> = {
  math: "math",
  "machine-learning": "ml",
};

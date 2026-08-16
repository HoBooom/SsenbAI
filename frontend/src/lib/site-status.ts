/**
 * MVP 운영 종료 스위치.
 *
 *   NEXT_PUBLIC_SITE_CLOSED = "1"  → 모든 경로가 /closed 안내 화면으로 대체된다
 *
 * 켜지면 프론트는 Core API·엔진·DB를 한 번도 호출하지 않는다(미들웨어가 라우팅
 * 이전에 가로채므로 데이터 페치가 있는 페이지 자체가 렌더되지 않는다). Render·
 * Supabase를 내려도 사이트가 깨지지 않는 근거가 이것이다.
 *
 * NEXT_PUBLIC_* 는 빌드 시 인라인되는 상수라 서버·클라이언트·미들웨어에서 같은
 * 값을 본다. 되돌릴 때는 Vercel 환경변수에서 지우고 재배포하면 끝이다.
 */
export const SITE_CLOSED: boolean = process.env.NEXT_PUBLIC_SITE_CLOSED === "1";

import { NextResponse, type NextRequest } from "next/server";
import { SITE_CLOSED } from "@/lib/site-status";

/**
 * 운영 종료 모드 — 모든 문서 요청을 /closed 안내 화면으로 rewrite한다.
 *
 * redirect가 아니라 rewrite인 이유: 주소를 그대로 두어 기존 링크(북마크·검색결과·
 * 공유된 레슨 URL)로 들어와도 같은 안내를 보게 하고, 나중에 스위치를 끄면 그 링크가
 * 원래 페이지로 되살아나게 하기 위해서다.
 */
export function middleware(request: NextRequest) {
  if (!SITE_CLOSED) return NextResponse.next();
  if (request.nextUrl.pathname === "/closed") return NextResponse.next();

  return NextResponse.rewrite(new URL("/closed", request.url));
}

export const config = {
  // 정적 자산(빌드 청크·이미지·폰트·favicon)은 통과시킨다 — 안내 화면 자신이
  // 이것들을 필요로 한다.
  matcher: [
    "/((?!_next/static|_next/image|favicon.ico|fonts/|.*\\.(?:png|jpg|jpeg|gif|svg|webp|ico|woff2?|txt|xml)$).*)",
  ],
};

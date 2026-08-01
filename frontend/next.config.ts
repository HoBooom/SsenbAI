import type { NextConfig } from "next";
import { PHASE_DEVELOPMENT_SERVER } from "next/constants";

export default function nextConfig(phase: string): NextConfig {
  return {
    // A running dev server and `next build` otherwise overwrite the same
    // manifests, leaving client navigation with missing server chunks.
    // NEXT_DIST_DIR lets a second dev server (e.g. mock-mode QA on another
    // port) run from the same checkout without clobbering this one's cache.
    distDir:
      process.env.NEXT_DIST_DIR ??
      (phase === PHASE_DEVELOPMENT_SERVER ? ".next-dev" : ".next"),

    async headers() {
      return [
        {
          // 시각자료 iframe은 sandbox="allow-scripts"(no allow-same-origin) + srcDoc이라
          // 문서 오리진이 opaque(null)다. 폰트는 항상 CORS 모드로 페치되므로 CORS 응답
          // 헤더가 없으면 @font-face가 조용히 실패하고 열람자 OS 로컬 폰트로 떨어진다
          // (contracts/viz-sandbox-csp.md §4.2-3).
          //
          // 범위는 **폰트 경로로만** 한정한다 — 앱 전역 와일드카드가 아니다.
          // 대상은 정적 폰트 바이너리뿐이라 노출되는 정보가 없다.
          source: "/fonts/:path*",
          headers: [
            // opaque origin은 `Origin: null`로 요청한다 — `*`만 이를 매칭한다.
            { key: "Access-Control-Allow-Origin", value: "*" },
            // 장래에 부모 문서가 COEP를 켜도 폰트 로드가 깨지지 않게 한다.
            { key: "Cross-Origin-Resource-Policy", value: "cross-origin" },
          ],
        },
      ];
    },
  };
}

"use client";

/**
 * OAuth 콜백 착지 페이지 (F-AUTH-002, api-spec.md §1).
 *
 * Core API가 302로 되돌리며 URL fragment에 토큰을 싣는다:
 *   성공: /oauth/callback#access_token=..&refresh_token=..&expires_in=..
 *   실패: /oauth/callback#error={code}
 *
 * fragment는 서버로 전송되지 않고, 파싱 직후 history.replaceState로 즉시
 * 제거해 주소창/히스토리에 토큰이 남지 않게 한다.
 */

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { hydrateUser, storeTokens } from "@/lib/auth";

export default function OAuthCallbackPage() {
  const router = useRouter();
  const [message, setMessage] = useState("로그인 처리 중…");

  useEffect(() => {
    const rawHash = window.location.hash;
    const hash = rawHash.startsWith("#") ? rawHash.slice(1) : rawHash;

    // 토큰 노출 방지 — 파싱 전에 주소창에서 fragment부터 제거.
    window.history.replaceState(null, "", window.location.pathname + window.location.search);

    const params = new URLSearchParams(hash);

    const errorCode = params.get("error");
    if (errorCode) {
      router.replace(`/login?error=${encodeURIComponent(errorCode)}`);
      return;
    }

    const accessToken = params.get("access_token");
    const refreshToken = params.get("refresh_token");
    if (!accessToken || !refreshToken) {
      router.replace("/login?error=OAUTH_CALLBACK_INVALID");
      return;
    }

    const expiresRaw = params.get("expires_in");
    const expiresIn = expiresRaw !== null ? Number(expiresRaw) : NaN;
    storeTokens({
      access_token: accessToken,
      refresh_token: refreshToken,
      ...(Number.isFinite(expiresIn) ? { expires_in: expiresIn } : {}),
    });

    setMessage("사용자 정보를 불러오는 중…");
    // OAuth fragment에는 user가 없다 → GET /me로 채운 뒤 홈으로.
    void hydrateUser().finally(() => router.replace("/"));
  }, [router]);

  return (
    <div className="bg-hero flex min-h-[calc(100vh-72px)] items-center justify-center px-6">
      <div
        className="flex flex-col items-center gap-4 rounded-card border border-hairline bg-canvas px-10 py-9 shadow-card-idle"
        role="status"
        aria-live="polite"
      >
        <span className="h-8 w-8 animate-spin rounded-pill border-[3px] border-hairline border-t-primary" />
        <p className="m-0 text-[14px] text-muted">{message}</p>
      </div>
    </div>
  );
}

"use client";

/**
 * 소셜 로그인 버튼 행 (Claude Design 시안 — "또는" 구분선 + G/GH/N/K 4종).
 * 로그인·회원가입 카드가 공유. OAuth 로직(F-AUTH-002, api-spec.md §1)은
 * 기존 login 페이지 구현을 그대로 유지 — providers 조회 + authorize 리다이렉트.
 * Paper & Ink 규범(인라인 hex는 시안 색 그대로).
 */
import { useEffect, useState } from "react";
import { API_BASE_URL, DATA_SOURCE } from "@/lib/config";

type ProviderId = "google" | "github" | "kakao" | "naver";

/* 시안 색: Google #4285F4 / GitHub #191919 / Naver #03C75A / Kakao #FEE500 */
const SOCIAL_PROVIDERS: {
  id: ProviderId;
  label: string;
  glyph: string;
  glyphSize: number;
  style: { background: string; color: string; border?: string };
}[] = [
  {
    id: "google",
    label: "Google로 계속하기",
    glyph: "G",
    glyphSize: 15,
    style: { background: "#FFFFFF", color: "#4285F4", border: "1px solid #D3D1CB" },
  },
  {
    id: "github",
    label: "GitHub로 계속하기",
    glyph: "GH",
    glyphSize: 13,
    style: { background: "#191919", color: "#FFFFFF" },
  },
  {
    id: "naver",
    label: "네이버로 계속하기",
    glyph: "N",
    glyphSize: 15,
    style: { background: "#03C75A", color: "#FFFFFF" },
  },
  {
    id: "kakao",
    label: "카카오로 계속하기",
    glyph: "K",
    glyphSize: 15,
    style: { background: "#FEE500", color: "#191919" },
  },
];

type SocialState =
  | { status: "loading" }
  | { status: "ready"; enabled: Record<string, boolean> }
  | { status: "unavailable"; reason: string };

export function SocialButtons() {
  const [social, setSocial] = useState<SocialState>(
    DATA_SOURCE === "api"
      ? { status: "loading" }
      : {
          status: "unavailable",
          reason: "mock 모드에서는 소셜 로그인을 사용할 수 없습니다. (api 모드에서 사용 가능)",
        }
  );
  const [notice, setNotice] = useState<string | null>(null);

  /* GET /auth/oauth/providers → {items:[{provider, enabled}]} (4종 고정). */
  useEffect(() => {
    if (DATA_SOURCE !== "api") return;
    let cancelled = false;
    (async () => {
      try {
        const res = await fetch(`${API_BASE_URL}/auth/oauth/providers`);
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data = (await res.json()) as {
          items?: { provider?: unknown; enabled?: unknown }[];
        };
        if (!Array.isArray(data.items)) throw new Error("providers 응답 shape 불일치");
        const enabled: Record<string, boolean> = {};
        for (const it of data.items) {
          if (typeof it?.provider === "string") enabled[it.provider] = it.enabled === true;
        }
        if (!cancelled) setSocial({ status: "ready", enabled });
      } catch {
        if (!cancelled) {
          setSocial({
            status: "unavailable",
            reason: "소셜 로그인 상태를 확인할 수 없습니다. (백엔드 연결 실패)",
          });
        }
      }
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  function handleSocialClick(provider: ProviderId) {
    if (social.status !== "ready") return;
    if (!social.enabled[provider]) {
      setNotice("관리자 설정(SSENBAI_OAUTH_*)이 필요합니다");
      return;
    }
    const redirectUri = `${window.location.origin}/oauth/callback`;
    window.location.href = `${API_BASE_URL}/auth/oauth/${provider}/authorize?redirect_uri=${encodeURIComponent(
      redirectUri
    )}`;
  }

  const enabledMap = social.status === "ready" ? social.enabled : null;

  return (
    <>
      {/* 구분선: 좌우 헤어라인 + 가운데 "또는" */}
      <div
        className="mb-[18px] mt-6 flex items-center gap-3"
        role="separator"
        aria-orientation="horizontal"
      >
        <span className="h-px flex-1 bg-[#E9E9E7]" />
        <span className="text-[13px] text-[#C4C3C0]">또는</span>
        <span className="h-px flex-1 bg-[#E9E9E7]" />
      </div>

      {/* 소셜 4종 (아이콘 글자형 가로 배치) */}
      <div className="flex gap-2.5">
        {SOCIAL_PROVIDERS.map((p) => {
          const providerEnabled = enabledMap?.[p.id] === true;
          const dimmed = !providerEnabled;
          return (
            <button
              key={p.id}
              type="button"
              onClick={() => handleSocialClick(p.id)}
              disabled={social.status !== "ready"}
              aria-disabled={dimmed}
              aria-label={p.label}
              title={p.label}
              className={`flex h-[42px] flex-1 items-center justify-center rounded-[4px] font-bold transition-[transform,opacity] active:scale-[0.97] ${
                dimmed ? "opacity-45" : ""
              } ${social.status !== "ready" ? "cursor-not-allowed" : "cursor-pointer"}`}
              style={{ ...p.style, fontSize: p.glyphSize }}
            >
              {p.glyph}
            </button>
          );
        })}
      </div>

      {notice && (
        <p className="mt-3 rounded-[4px] border border-[#F0D9D9] bg-[#FCF3F3] px-3 py-2 text-[12px] text-[#D64545]">
          {notice}
        </p>
      )}
      {social.status === "unavailable" && (
        <p className="mt-3 rounded-[4px] border border-[#E9E9E7] bg-[#F7F6F3] px-3 py-2 text-[12px] text-[#9B9A97]">
          {social.reason}
        </p>
      )}
    </>
  );
}

"use client";

/**
 * 소셜 로그인 버튼 (브랜드 아이콘 + 이름, 2×2 그리드 — 2026-07-16 개선:
 * 구 G/GH/N/K 글자 버튼은 어떤 서비스인지 불명확하다는 사용자 지적).
 * 로그인·회원가입 카드가 공유. OAuth 로직(F-AUTH-002, api-spec.md §1)은
 * 기존 login 페이지 구현을 그대로 유지 — providers 조회 + authorize 리다이렉트.
 * Paper & Ink 규범(인라인 hex는 각 서비스 공식 브랜드 색 그대로).
 */
import { useEffect, useState, type ReactNode } from "react";
import { API_BASE_URL, DATA_SOURCE } from "@/lib/config";

type ProviderId = "google" | "github" | "kakao" | "naver";

/* ---- 브랜드 로고 (공식 마크 인라인 SVG) ---- */

function GoogleIcon() {
  return (
    <svg width="17" height="17" viewBox="0 0 24 24" aria-hidden>
      <path
        fill="#4285F4"
        d="M23.52 12.27c0-.85-.08-1.67-.22-2.45H12v4.63h6.46a5.52 5.52 0 0 1-2.4 3.62v3.01h3.88c2.27-2.09 3.58-5.17 3.58-8.81Z"
      />
      <path
        fill="#34A853"
        d="M12 24c3.24 0 5.96-1.07 7.94-2.91l-3.88-3.01c-1.07.72-2.45 1.15-4.06 1.15-3.13 0-5.78-2.11-6.72-4.95H1.27v3.11A12 12 0 0 0 12 24Z"
      />
      <path
        fill="#FBBC05"
        d="M5.28 14.28A7.2 7.2 0 0 1 4.9 12c0-.79.14-1.56.38-2.28V6.61H1.27a12 12 0 0 0 0 10.78l4.01-3.11Z"
      />
      <path
        fill="#EA4335"
        d="M12 4.77c1.76 0 3.34.61 4.59 1.8l3.44-3.44A11.98 11.98 0 0 0 12 0 12 12 0 0 0 1.27 6.61l4.01 3.11C6.22 6.88 8.87 4.77 12 4.77Z"
      />
    </svg>
  );
}

function GitHubIcon() {
  return (
    <svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor" aria-hidden>
      <path d="M12 .3a12 12 0 0 0-3.79 23.39c.6.11.82-.26.82-.58v-2.03c-3.34.73-4.04-1.61-4.04-1.61-.55-1.39-1.34-1.76-1.34-1.76-1.09-.75.08-.73.08-.73 1.2.08 1.84 1.24 1.84 1.24 1.07 1.83 2.81 1.3 3.5 1 .1-.78.42-1.31.76-1.61-2.66-.3-5.47-1.34-5.47-5.93 0-1.31.47-2.38 1.24-3.22-.13-.3-.54-1.52.12-3.18 0 0 1.01-.32 3.3 1.23a11.5 11.5 0 0 1 6.01 0c2.29-1.55 3.3-1.23 3.3-1.23.66 1.66.25 2.88.12 3.18.77.84 1.24 1.91 1.24 3.22 0 4.61-2.81 5.63-5.49 5.92.43.37.81 1.1.81 2.22v3.29c0 .32.22.7.83.58A12 12 0 0 0 12 .3Z" />
    </svg>
  );
}

function NaverIcon() {
  return (
    <svg width="13" height="13" viewBox="0 0 24 24" fill="currentColor" aria-hidden>
      <path d="M16.273 12.845 7.376 0H0v24h7.726V11.156L16.624 24H24V0h-7.727v12.845Z" />
    </svg>
  );
}

function KakaoIcon() {
  return (
    <svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor" aria-hidden>
      <path d="M12 3c5.799 0 10.5 3.664 10.5 8.185 0 4.52-4.701 8.184-10.5 8.184a13.5 13.5 0 0 1-1.727-.11l-4.408 2.883c-.501.265-.678.236-.472-.413l.892-3.678c-2.88-1.46-4.785-3.99-4.785-6.866C1.5 6.665 6.201 3 12 3Z" />
    </svg>
  );
}

/* 브랜드 색: Google 백+테두리 / GitHub #191919 / Naver #03C75A / Kakao #FEE500 */
const SOCIAL_PROVIDERS: {
  id: ProviderId;
  name: string;
  label: string;
  icon: ReactNode;
  style: { background: string; color: string; border?: string };
}[] = [
  {
    id: "google",
    name: "Google",
    label: "Google로 계속하기",
    icon: <GoogleIcon />,
    style: { background: "#FFFFFF", color: "#37352F", border: "1px solid #D3D1CB" },
  },
  {
    id: "github",
    name: "GitHub",
    label: "GitHub로 계속하기",
    icon: <GitHubIcon />,
    style: { background: "#191919", color: "#FFFFFF" },
  },
  {
    id: "naver",
    name: "네이버",
    label: "네이버로 계속하기",
    icon: <NaverIcon />,
    style: { background: "#03C75A", color: "#FFFFFF" },
  },
  {
    id: "kakao",
    name: "카카오",
    label: "카카오로 계속하기",
    icon: <KakaoIcon />,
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
    // 목록에 없는 provider는 애초에 렌더되지 않지만, 응답이 늦게 바뀐 경우를 대비한다.
    if (!social.enabled[provider]) {
      setNotice("지금은 이 방법으로 로그인할 수 없습니다.");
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

      {/* 소셜 4종 (브랜드 로고 + 이름, 2×2 그리드) */}
      {/* 서버가 enabled로 응답한 provider만 그린다(2026-08-05).
          예전에는 미설정 provider를 흐리게 남겨 뒀는데, 눌러도 아무 일이 없는 죽은
          버튼이라 미완성처럼 보였다. 자격증명을 Render에 넣으면 이 목록은 서버 응답만
          보고 자동으로 늘어난다 — 코드를 고칠 필요가 없다. */}
      <div className="grid grid-cols-2 gap-2.5">
        {SOCIAL_PROVIDERS.filter((p) => enabledMap?.[p.id] === true).map((p) => {
          const dimmed = false;
          return (
            <button
              key={p.id}
              type="button"
              onClick={() => handleSocialClick(p.id)}
              disabled={social.status !== "ready"}
              aria-disabled={dimmed}
              aria-label={p.label}
              title={p.label}
              className={`flex h-[42px] items-center justify-center gap-2 rounded-[4px] text-[13.5px] font-semibold transition-[transform,opacity] active:scale-[0.97] ${
                dimmed ? "opacity-45" : ""
              } ${social.status !== "ready" ? "cursor-not-allowed" : "cursor-pointer"}`}
              style={p.style}
            >
              {p.icon}
              {p.name}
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

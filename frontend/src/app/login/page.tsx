"use client";

import { useEffect, useState, type FormEvent, type ReactNode } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { login } from "@/lib/auth";
import { API_BASE_URL, DATA_SOURCE } from "@/lib/config";
import { Button } from "@/components/ui/Button";
import { Logo } from "@/components/site/Logo";
import { GoogleIcon, GitHubIcon, KakaoIcon, NaverIcon } from "@/components/site/BrandIcons";

const DEMO_ACCOUNTS = [
  { email: "learner@ssenbai.dev", label: "학습자" },
  { email: "instructor@ssenbai.dev", label: "교수자" },
  { email: "admin@ssenbai.dev", label: "관리자" },
];

/* ---- 소셜 로그인 (F-AUTH-002, api-spec.md §1) ---- */

type ProviderId = "google" | "github" | "kakao" | "naver";

/* 아이콘·브랜드 컬러는 BrandIcons + globals.css .btn-* 클래스로만 참조(인라인 hex 금지). */
const SOCIAL_PROVIDERS: { id: ProviderId; label: string; cls: string; icon: ReactNode }[] = [
  { id: "google", label: "Google로 계속하기", cls: "btn-google", icon: <GoogleIcon /> },
  { id: "github", label: "GitHub로 계속하기", cls: "btn-github", icon: <GitHubIcon /> },
  { id: "naver", label: "네이버로 계속하기", cls: "btn-naver", icon: <NaverIcon /> },
  { id: "kakao", label: "카카오로 계속하기", cls: "btn-kakao", icon: <KakaoIcon /> },
];

type SocialState =
  | { status: "loading" }
  | { status: "ready"; enabled: Record<string, boolean> }
  | { status: "unavailable"; reason: string };

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const [social, setSocial] = useState<SocialState>(
    DATA_SOURCE === "api"
      ? { status: "loading" }
      : {
          status: "unavailable",
          reason: "mock 모드에서는 소셜 로그인을 사용할 수 없습니다. (api 모드에서 사용 가능)",
        }
  );
  const [socialNotice, setSocialNotice] = useState<string | null>(null);
  const [oauthError, setOauthError] = useState<string | null>(null);

  /* OAuth 콜백 실패 시 /login?error={code}로 되돌아온다 (api-spec.md §1). */
  useEffect(() => {
    const code = new URLSearchParams(window.location.search).get("error");
    if (code) setOauthError(code);
  }, []);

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
      setSocialNotice("관리자 설정(SSENBAI_OAUTH_*)이 필요합니다");
      return;
    }
    const redirectUri = `${window.location.origin}/oauth/callback`;
    window.location.href = `${API_BASE_URL}/auth/oauth/${provider}/authorize?redirect_uri=${encodeURIComponent(redirectUri)}`;
  }

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (loading) return;
    setError(null);
    setLoading(true);
    try {
      await login(email.trim(), password);
      router.push("/");
    } catch (err) {
      setError(err instanceof Error ? err.message : "로그인에 실패했습니다.");
    } finally {
      setLoading(false);
    }
  }

  const inputCls =
    "w-full rounded-btn border border-border-soft bg-surface-muted px-4 py-2.5 text-[15px] text-ink outline-none transition-colors focus:border-primary focus:bg-canvas";

  const enabledMap = social.status === "ready" ? social.enabled : null;

  return (
    <div className="bg-hero flex min-h-[calc(100vh-72px)] items-start justify-center px-6 py-16">
      <div className="w-full max-w-[420px] rounded-card border border-hairline bg-canvas px-8 py-10 shadow-card-idle">
        {/* 헤더: SsenbAI 아이콘 + 워드마크 */}
        <div className="flex justify-center">
          <Logo />
        </div>

        {DATA_SOURCE === "mock" && (
          <p className="mt-5 rounded-sm border border-hairline bg-surface-muted px-3 py-2 text-[12px] text-faint">
            현재 mock 모드입니다 — 로그인 없이 모든 학습 기능을 사용할 수
            있습니다. (api 모드: <code className="font-mono">NEXT_PUBLIC_DATA_SOURCE=api</code>)
          </p>
        )}

        {oauthError && (
          <p className="mt-5 rounded-sm border border-err-border bg-err-surface px-3 py-2 text-[13px] text-err">
            소셜 로그인에 실패했습니다. 다시 시도해주세요.{" "}
            <span className="font-mono text-[12px]">({oauthError})</span>
          </p>
        )}

        <form onSubmit={handleSubmit} className="mt-8 flex flex-col gap-4">
          <label className="flex flex-col gap-1.5 text-[14px] font-semibold text-ink">
            이메일
            <input
              type="email"
              required
              autoComplete="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@example.com"
              className={inputCls}
            />
          </label>
          <label className="flex flex-col gap-1.5 text-[14px] font-semibold text-ink">
            비밀번호
            <input
              type="password"
              required
              autoComplete="current-password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              className={inputCls}
            />
          </label>

          {error && (
            <p className="m-0 rounded-sm border border-err-border bg-err-surface px-3 py-2 text-[13px] text-err">
              {error}
            </p>
          )}

          <Button type="submit" disabled={loading} className="w-full !py-2.5 text-[15px]">
            {loading ? "로그인 중…" : "로그인"}
          </Button>
        </form>

        {/* ---- 소셜 로그인 (하단, 아이콘형 가로 배치) ---- */}
        <div className="mt-7 flex items-center gap-3" role="separator">
          <span className="h-px flex-1 bg-hairline" />
          <span className="text-[13px] text-faint">또는</span>
          <span className="h-px flex-1 bg-hairline" />
        </div>

        <div className="mt-5 flex gap-3">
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
                className={`${p.cls} flex h-10 flex-1 items-center justify-center rounded-md transition-[transform,opacity] active:scale-[0.96] ${
                  dimmed ? "opacity-45" : ""
                } ${social.status !== "ready" ? "cursor-not-allowed" : ""}`}
              >
                {p.icon}
              </button>
            );
          })}
        </div>

        {socialNotice && (
          <p className="m-0 mt-3 rounded-sm border border-err-border bg-err-surface px-3 py-2 text-[12px] text-err">
            {socialNotice}
          </p>
        )}
        {social.status === "unavailable" && (
          <p className="m-0 mt-3 rounded-sm border border-hairline bg-surface-muted px-3 py-2 text-[12px] text-faint">
            {social.reason}
          </p>
        )}

        {/* 회원가입 · 계정 찾기 */}
        <p className="m-0 mt-7 text-center text-[11px] text-secondary">
          계정이 없으신가요?{" "}
          <Link
            href="/signup"
            className="font-semibold text-ink underline underline-offset-4 transition-colors hover:text-primary"
          >
            회원가입 하기
          </Link>
        </p>
        <p className="m-0 mt-3 text-center">
          <Link
            href="/account/recovery"
            className="text-[11px] font-semibold text-ink underline underline-offset-4 transition-colors hover:text-primary"
          >
            ID / 비밀번호 찾기
          </Link>
        </p>

        {/* 데모 계정 (개발 편의) */}
        <div className="mt-7 border-t border-border-soft pt-4 text-center">
          <p className="m-0 text-[12px] text-faint">
            데모 계정 · 비밀번호{" "}
            <code className="rounded-[4px] bg-code-inline px-1 font-mono">ssenbai-dev</code>
          </p>
          <ul className="m-0 mt-1.5 flex list-none flex-wrap justify-center gap-x-3 gap-y-1 p-0">
            {DEMO_ACCOUNTS.map((a) => (
              <li key={a.email}>
                <button
                  type="button"
                  onClick={() => setEmail(a.email)}
                  className="text-[12px] text-faint transition-colors hover:text-primary"
                >
                  <span className="font-mono">{a.email}</span>
                </button>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}

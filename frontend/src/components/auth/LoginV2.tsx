"use client";

/**
 * 로그인 (Claude Design 시안 "Login.dc.html" 충실 구현, Paper & Ink).
 * 카드 420px·헤어라인·radius 8px, 입력필드(#D3D1CB/radius 4px, focus #37352F),
 * 검정 CTA(radius 8px), "또는" 구분선 + 소셜 4종, 회원가입·계정찾기 링크, 데모 계정.
 * submit 로직(login())·OAuth·데모 계정은 기존 구현 유지 — 디자인만 교체.
 */
import { useEffect, useState, type FormEvent } from "react";
import Link from "next/link";
import Image from "next/image";
import { useRouter } from "next/navigation";
import { login } from "@/lib/auth";
import { claimDiagnosis } from "@/lib/api";
import { DATA_SOURCE } from "@/lib/config";
import { BRAND } from "@/lib/assets";
import { SocialButtons } from "@/components/auth/SocialButtons";
import { loadDiagSession, markDiagClaimed } from "@/components/diagnosis/session";

const DEMO_ACCOUNTS = [
  "learner@ssenbai.dev",
  "instructor@ssenbai.dev",
  "admin@ssenbai.dev",
];

const inputCls =
  "w-full rounded-[4px] border border-[#D3D1CB] bg-white px-3 py-[9px] text-[14px] text-[#37352F] outline-none transition-colors placeholder:text-[#C4C3C0] focus:border-[#37352F]";
const labelCls = "flex flex-col gap-1.5 text-[14px] font-semibold text-[#37352F]";

export default function LoginV2() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [oauthError, setOauthError] = useState<string | null>(null);

  /* OAuth 콜백 실패 시 /login?error={code}로 되돌아온다 (api-spec.md §1). */
  useEffect(() => {
    const code = new URLSearchParams(window.location.search).get("error");
    if (code) setOauthError(code);
  }, []);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (loading) return;
    setError(null);
    setLoading(true);
    try {
      await login(email.trim(), password);
      // 진단 claim 훅(F-DIAG-001): 미claim 익명 진단 세션이 있으면 계정에 귀속(실패 무음).
      // 진단이 pending일 때만 목적지를 결과 페이지로 오버라이드 — 그 외 기존 흐름 유지.
      const diag = loadDiagSession();
      if (diag?.anonToken) {
        try {
          await claimDiagnosis(diag.sessionId, diag.anonToken);
          markDiagClaimed();
        } catch {
          /* silent — claim 실패가 로그인 흐름을 막지 않는다 */
        }
        router.push(diag.status === "in_progress" ? "/" : "/diagnosis/result");
        return;
      }
      router.push("/");
    } catch (err) {
      setError(err instanceof Error ? err.message : "로그인에 실패했습니다.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex min-h-[calc(100vh-57px)] items-start justify-center bg-white px-6 pt-16 pb-24">
      <div className="w-full max-w-[420px] rounded-[8px] border border-[#E9E9E7] bg-white px-8 py-10">
        {/* 헤더: 아이콘 + 워드마크 */}
        <div className="mb-1.5 flex items-center justify-center gap-[9px]">
          <Image
            src={BRAND.icon}
            alt="SsenbAI"
            width={30}
            height={30}
            priority
            className="h-[30px] w-[30px] rounded-[6px] object-contain"
          />
          <span className="text-[20px] font-bold tracking-[-0.4px] text-[#37352F]">
            SsenbAI
          </span>
        </div>
        <p className="mb-7 text-center text-[14px] text-[#787774]">
          다시 만나서 반갑습니다
        </p>

        {DATA_SOURCE === "mock" && (
          <p className="mb-5 rounded-[4px] border border-[#E9E9E7] bg-[#F7F6F3] px-3 py-2 text-[12px] text-[#9B9A97]">
            현재 mock 모드입니다 — 로그인 없이 모든 학습 기능을 사용할 수 있습니다. (api
            모드: <code className="font-mono">NEXT_PUBLIC_DATA_SOURCE=api</code>)
          </p>
        )}

        {oauthError && (
          <p className="mb-5 rounded-[4px] border border-[#F0D9D9] bg-[#FCF3F3] px-3 py-2 text-[13px] text-[#D64545]">
            소셜 로그인에 실패했습니다. 다시 시도해주세요.{" "}
            <span className="font-mono text-[12px]">({oauthError})</span>
          </p>
        )}

        <form onSubmit={handleSubmit} className="flex flex-col gap-4">
          <label className={labelCls}>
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
          <label className={labelCls}>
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
            <p className="m-0 rounded-[4px] border border-[#F0D9D9] bg-[#FCF3F3] px-3 py-2 text-[13px] text-[#D64545]">
              {error}
            </p>
          )}

          <button
            type="submit"
            disabled={loading}
            className="block w-full rounded-[8px] bg-[#191919] py-[13px] text-center text-[15px] font-medium leading-none text-white transition-colors hover:bg-[#37352F] disabled:opacity-60"
          >
            {loading ? "로그인 중…" : "로그인"}
          </button>
        </form>

        {/* "또는" 구분선 + 소셜 4종 */}
        <SocialButtons />

        {/* 회원가입 · 계정 찾기 */}
        <p className="mt-7 text-center text-[13px] text-[#787774]">
          계정이 없으신가요?{" "}
          <Link
            href="/signup"
            className="border-b border-[#37352F] pb-px font-semibold text-[#37352F]"
          >
            회원가입 하기
          </Link>
        </p>
        <p className="mt-3 text-center">
          <Link
            href="/account/recovery"
            className="border-b border-[#D3D1CB] pb-px text-[13px] text-[#787774]"
          >
            ID / 비밀번호 찾기
          </Link>
        </p>

        {/* 데모 계정 (개발 편의) — 클릭 시 이메일 자동 입력 */}
        <div className="mt-7 border-t border-[#E9E9E7] pt-4 text-center">
          <p className="m-0 text-[12px] text-[#9B9A97]">
            데모 계정 · 비밀번호{" "}
            <code className="rounded-[3px] border border-[#E9E9E7] bg-[#F7F6F3] px-[5px] py-px font-mono text-[11px]">
              ssenbai-dev
            </code>
          </p>
          <ul className="m-0 mt-1.5 flex list-none flex-wrap justify-center gap-3 p-0">
            {DEMO_ACCOUNTS.map((addr) => (
              <li key={addr}>
                <button
                  type="button"
                  onClick={() => setEmail(addr)}
                  className="cursor-pointer font-mono text-[12px] text-[#9B9A97] transition-colors hover:text-[#37352F]"
                >
                  {addr}
                </button>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}

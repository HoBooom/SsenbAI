"use client";

/**
 * 회원가입 (Claude Design 시안 "Signup.dc.html" 충실 구현, Paper & Ink).
 * Login과 동일 카드 스타일. 이름·이메일·비밀번호·비밀번호 확인 + 약관 동의,
 * 검정 CTA(radius 8px), "또는" 구분선 + 소셜 4종, 로그인 링크.
 * 전화번호는 받지 않는다(2026-08-05) — 휴대폰 인증을 도입하지 않기로 해서, 쓰지도
 * 않을 개인정보를 가입 문턱에 세워 둘 이유가 없다. 필요해지면 계정 설정에서 넣는다.
 * marketing은 기본 false.
 */
import { useState, type FormEvent } from "react";
import Link from "next/link";
import Image from "next/image";
import { useRouter } from "next/navigation";
import { register } from "@/lib/auth";
import {
  ProfileFields,
  toOnboardingProfile,
  validateProfileFields,
} from "@/components/auth/ProfileFields";
import { claimDiagnosis, postEvent } from "@/lib/api";
import { DATA_SOURCE } from "@/lib/config";
import { BRAND } from "@/lib/assets";
import { SocialButtons } from "@/components/auth/SocialButtons";
import { loadDiagSession, markDiagClaimed } from "@/components/diagnosis/session";

const inputCls =
  "w-full rounded-[4px] border border-[#D3D1CB] bg-white px-3 py-[9px] text-[14px] text-[#37352F] outline-none transition-colors placeholder:text-[#C4C3C0] focus:border-[#37352F]";
const labelCls = "flex flex-col gap-1.5 text-[14px] font-semibold text-[#37352F]";

export default function SignupV2() {
  const router = useRouter();
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [agreed, setAgreed] = useState(false);
  // 가입 온보딩 프로필(F-AUTH-003) — 직장인·대학생은 독립 선택이다.
  const [isWorker, setIsWorker] = useState<boolean | null>(null);
  const [isUniversityStudent, setIsUniversityStudent] = useState<boolean | null>(null);
  const [university, setUniversity] = useState("");
  const [major, setMajor] = useState("");
  const [academicYear, setAcademicYear] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (loading) return;
    setError(null);
    if (password.length < 8) {
      setError("비밀번호는 8자 이상이어야 합니다.");
      return;
    }
    if (password !== confirm) {
      setError("비밀번호가 일치하지 않습니다.");
      return;
    }
    if (!agreed) {
      setError("이용약관과 개인정보처리방침에 동의해주세요.");
      return;
    }
    const profileState = {
      isWorker,
      isUniversityStudent,
      university,
      major,
      academicYear,
    };
    const profileError = validateProfileFields(profileState);
    if (profileError) {
      setError(profileError);
      return;
    }
    setLoading(true);
    try {
      await register(email.trim(), password, name, toOnboardingProfile(profileState), false);
      // 진단 claim 훅(F-DIAG-001): 미claim 익명 진단 세션이 있으면 계정에 귀속(실패 무음)
      // 후 signup 퍼널 이벤트. 진단 pending일 때만 목적지를 결과 페이지로 오버라이드.
      const diag = loadDiagSession();
      if (diag?.anonToken) {
        try {
          await claimDiagnosis(diag.sessionId, diag.anonToken);
          markDiagClaimed();
        } catch {
          /* silent — claim 실패가 가입 흐름을 막지 않는다 */
        }
      }
      postEvent("signup", diag ? { diag_session_id: diag.sessionId } : undefined);
      if (diag?.anonToken && diag.status !== "in_progress") {
        router.push("/diagnosis/result");
        return;
      }
      router.push("/");
    } catch (err) {
      setError(err instanceof Error ? err.message : "회원가입에 실패했습니다.");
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
          오늘부터 체계적으로 AI 공부를 시작하세요
        </p>

        {DATA_SOURCE === "mock" && (
          <p className="mb-5 rounded-[4px] border border-[#E9E9E7] bg-[#F7F6F3] px-3 py-2 text-[12px] text-[#9B9A97]">
            현재 mock 모드입니다 — 회원가입은 api 모드에서 동작합니다. (
            <code className="font-mono">NEXT_PUBLIC_DATA_SOURCE=api</code>)
          </p>
        )}

        <form onSubmit={handleSubmit} className="flex flex-col gap-4">
          <label className={labelCls}>
            이름
            <input
              type="text"
              autoComplete="name"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="홍길동"
              className={inputCls}
            />
          </label>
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
              minLength={8}
              autoComplete="new-password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="8자 이상"
              className={inputCls}
            />
          </label>
          <label className={labelCls}>
            비밀번호 확인
            <input
              type="password"
              required
              autoComplete="new-password"
              value={confirm}
              onChange={(e) => setConfirm(e.target.value)}
              placeholder="한 번 더 입력"
              className={inputCls}
            />
          </label>

          {/* 가입 온보딩 프로필(F-AUTH-003) — 대학생을 고르면 대학·학과·학년이 펼쳐진다. */}
          <ProfileFields
            isWorker={isWorker}
            isUniversityStudent={isUniversityStudent}
            university={university}
            major={major}
            academicYear={academicYear}
            onWorkerChange={setIsWorker}
            onUniversityStudentChange={setIsUniversityStudent}
            onUniversityChange={setUniversity}
            onMajorChange={setMajor}
            onAcademicYearChange={setAcademicYear}
            disabled={loading}
          />

          {/* 약관 동의 */}
          <label className="flex items-start gap-2 text-[13px] leading-[1.5] text-[#787774]">
            <input
              type="checkbox"
              checked={agreed}
              onChange={(e) => setAgreed(e.target.checked)}
              className="mt-[3px] h-4 w-4 shrink-0"
              style={{ accentColor: "#37352F" }}
            />
            <span>
              <Link href="/terms" className="border-b border-[#D3D1CB] text-[#37352F]">
                이용약관
              </Link>
              과{" "}
              <Link href="/privacy" className="border-b border-[#D3D1CB] text-[#37352F]">
                개인정보처리방침
              </Link>
              에 동의합니다
            </span>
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
            {loading ? "가입 중…" : "회원가입"}
          </button>
        </form>

        {/* "또는" 구분선 + 소셜 4종 */}
        <SocialButtons />

        <p className="mt-7 text-center text-[13px] text-[#787774]">
          이미 계정이 있으신가요?{" "}
          <Link
            href="/login"
            className="border-b border-[#37352F] pb-px font-semibold text-[#37352F]"
          >
            로그인
          </Link>
        </p>
      </div>
    </div>
  );
}

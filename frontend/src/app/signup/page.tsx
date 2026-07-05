"use client";

import { useState, type FormEvent } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { register } from "@/lib/auth";
import { DATA_SOURCE } from "@/lib/config";
import { Button } from "@/components/ui/Button";
import { Logo } from "@/components/site/Logo";

export default function SignupPage() {
  const router = useRouter();
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [password, setPassword] = useState("");
  const [marketing, setMarketing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (loading) return;
    setError(null);
    const phoneVal = phone.trim();
    if (!/^[\d-]{9,20}$/.test(phoneVal)) {
      setError("전화번호는 숫자와 하이픈(-)으로 9~20자여야 합니다.");
      return;
    }
    if (password.length < 8) {
      setError("비밀번호는 8자 이상이어야 합니다.");
      return;
    }
    setLoading(true);
    try {
      await register(email.trim(), password, name, phoneVal, marketing);
      router.push("/");
    } catch (err) {
      setError(err instanceof Error ? err.message : "회원가입에 실패했습니다.");
    } finally {
      setLoading(false);
    }
  }

  const inputCls =
    "w-full rounded-btn border border-border-soft bg-surface-muted px-4 py-2.5 text-[15px] text-ink outline-none transition-colors focus:border-primary focus:bg-canvas";

  return (
    <div className="bg-hero flex min-h-[calc(100vh-72px)] items-start justify-center px-6 py-16">
      <div className="w-full max-w-[420px] rounded-card border border-hairline bg-canvas px-8 py-10 shadow-card-idle">
        <div className="flex justify-center">
          <Logo />
        </div>
        <p className="mt-3 text-center text-[14px] text-muted">
          가입 즉시 학습을 시작할 수 있어요.
        </p>

        {DATA_SOURCE === "mock" && (
          <p className="mt-5 rounded-sm border border-hairline bg-surface-muted px-3 py-2 text-[12px] text-faint">
            현재 mock 모드입니다 — 회원가입은 api 모드에서 동작합니다. (
            <code className="font-mono">NEXT_PUBLIC_DATA_SOURCE=api</code>)
          </p>
        )}

        <form onSubmit={handleSubmit} className="mt-8 flex flex-col gap-4">
          <label className="flex flex-col gap-1.5 text-[14px] font-semibold text-ink">
            이름 <span className="font-normal text-faint">(선택)</span>
            <input
              type="text"
              autoComplete="name"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="홍길동"
              className={inputCls}
            />
          </label>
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
            전화번호
            <input
              type="tel"
              required
              autoComplete="tel"
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
              placeholder="010-1234-5678"
              className={inputCls}
            />
          </label>
          <label className="flex flex-col gap-1.5 text-[14px] font-semibold text-ink">
            비밀번호 <span className="font-normal text-faint">(8자 이상)</span>
            <input
              type="password"
              required
              minLength={8}
              autoComplete="new-password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              className={inputCls}
            />
          </label>

          <label className="flex items-start gap-2.5 text-[13px] font-normal text-muted">
            <input
              type="checkbox"
              checked={marketing}
              onChange={(e) => setMarketing(e.target.checked)}
              className="mt-[3px] h-4 w-4 shrink-0 accent-primary"
            />
            <span>
              <span className="text-faint">(선택)</span> 이벤트·혜택 등 마케팅 알림 수신에
              동의합니다
            </span>
          </label>

          {error && (
            <p className="m-0 rounded-sm border border-err-border bg-err-surface px-3 py-2 text-[13px] text-err">
              {error}
            </p>
          )}

          <Button type="submit" disabled={loading} className="w-full !py-2.5 text-[15px]">
            {loading ? "가입 중…" : "회원가입"}
          </Button>
        </form>

        <p className="mt-6 text-center text-[13px] text-muted">
          이미 계정이 있으신가요?{" "}
          <Link href="/login" className="font-semibold text-primary underline underline-offset-2">
            로그인
          </Link>
        </p>
      </div>
    </div>
  );
}

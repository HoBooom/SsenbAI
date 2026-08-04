"use client";

/**
 * 가격 페이지 (Claude Design "Pricing.dc.html" 충실 구현, 2026-07-13).
 * 헤더(중앙 H1 44px) → 3플랜 그리드(1080px: Free / Pro 월간 / Pro 연간 추천)
 * → FAQ 3항(헤어라인 리스트) → 슬림 푸터(로고+© / 우측 링크).
 * Paper & Ink 토큰만 사용(인라인 hex 금지). 전역 내비는 Chrome이 렌더.
 *
 * Pro CTA: 비로그인 → /signup 이동. 로그인 → 버튼 아래 "결제 준비 중" 캡션
 * 토글(실 결제는 후속 F-BILL-001).
 */
import { useState } from "react";
import Link from "next/link";
import Image from "next/image";
import { useRouter } from "next/navigation";
import { getStoredUser } from "@/lib/auth";
import { postEvent } from "@/lib/api";

type ProPlan = "monthly" | "yearly";

/** 퍼널 이벤트(F-DIAG-001, api-spec §8.2) — pro_cta_click. fire-and-forget(postEvent가 실패 무음 보장). */
function trackProCtaClick(plan: ProPlan): void {
  postEvent("pro_cta_click", { placement: "pricing", plan });
}

/* ── 혜택 행(✓ + 텍스트) ── */
function Benefit({ children }: { children: React.ReactNode }) {
  return (
    <div className="flex items-baseline gap-[9px]">
      <span className="shrink-0 text-[13px] font-bold text-success">✓</span>
      <span className="text-[13.5px] leading-[1.5]">{children}</span>
    </div>
  );
}

/* ── FAQ 문안(시안 그대로) ── */
const FAQ_ITEMS: { q: string; a: string }[] = [
  {
    q: "언제든 해지할 수 있나요?",
    a: "네. 해지해도 결제한 주기가 끝날 때까지 Pro를 그대로 쓸 수 있고, 이후 Free로 전환됩니다. 학습 이력과 진단 기록은 사라지지 않습니다.",
  },
  {
    q: "하루 1챕터는 어떻게 계산되나요?",
    a: "Free에서는 매일 자정에 새 챕터 1개가 열립니다. 이미 연 챕터는 언제든 다시 읽을 수 있습니다.",
  },
  {
    q: "얼리버드 가격은 언제까지인가요?",
    a: "정식 출시 전 베타 기간의 첫 결제자에게 ₩9,900/월이 유지되는 조건으로 제공됩니다. 종료 시점은 베타 공지로 안내합니다.",
  },
];

const BORDERED_CTA =
  "block w-full rounded-[4px] border border-border-input bg-canvas py-3 text-center text-[14px] font-medium leading-none text-ink transition-colors hover:bg-surface-muted";

const PAYMENT_NOTICE = "결제 준비 중입니다 — 베타 기간에 이메일로 안내드릴게요";

export function PricingV2() {
  const router = useRouter();
  /** 로그인 사용자의 Pro CTA 클릭 시 표시되는 인라인 안내(플랜별 토글). */
  const [notice, setNotice] = useState<ProPlan | null>(null);

  function handleProCta(plan: ProPlan) {
    trackProCtaClick(plan);
    if (!getStoredUser()) {
      router.push("/signup");
      return;
    }
    setNotice((cur) => (cur === plan ? null : plan));
  }

  return (
    <div className="bg-canvas text-ink">
      {/* ══════════ 헤더 ══════════ */}
      <header className="mx-auto max-w-[1080px] px-6 pb-10 pt-16 text-center">
        <h1 className="mb-3.5 text-[44px] font-bold leading-[1.08] tracking-[-0.875px]">
          구독으로, 끊김 없이 학습하세요
        </h1>
        <p className="mx-auto max-w-[520px] text-[16px] leading-[1.55] text-body-muted">
          Free로 진단과 하루 1챕터를 시작하고, Pro로 전체 콘텐츠와 실력 점검·복습을
          이어가세요.
        </p>
      </header>

      {/* ══════════ 플랜 ══════════ */}
      <section className="mx-auto grid max-w-[1080px] items-start gap-4 px-6 pb-16 md:grid-cols-3">
        {/* Free */}
        <div className="rounded-[8px] border border-hairline bg-canvas px-7 py-[26px]">
          <h2 className="mb-1 text-[20px] font-semibold">Free</h2>
          <p className="mb-4 text-[13.5px] text-body-muted">
            시작점을 확인하는 데 충분합니다
          </p>
          <p className="mb-1.5 text-[32px] font-bold tracking-[-0.6px]">₩0</p>
          <p className="mb-[18px] text-[13px] text-muted">카드 등록 없이</p>
          {/* MVP: [무료로 시작하기] 숨김(사용자 확정 2026-08-05) — 결제·구독(F-BILL-001)이
              아직 없어 플랜 선택이라는 행동이 성립하지 않는다. 플랜 표는 안내로만 남긴다. */}
          <div className="mt-5 flex flex-col gap-2.5 border-t border-hairline pt-4">
            <Benefit>AI 엔지니어 로드맵 전체 보기</Benefit>
            <Benefit>무료 실력 진단 1회 + 결과 요약</Benefit>
            <Benefit>하루 1챕터 학습</Benefit>
            <Benefit>판단 문제 맛보기</Benefit>
          </div>
        </div>

        {/* Pro 월간 */}
        <div className="rounded-[8px] border border-hairline bg-canvas px-7 py-[26px]">
          <div className="flex items-center gap-2">
            <h2 className="text-[20px] font-semibold">Pro 월간</h2>
            <span className="inline-block rounded-[3px] bg-tag-yellow-bg px-2 py-0.5 text-[12px] font-medium leading-[1.2] text-tag-yellow-text">
              얼리버드 첫 달 ₩9,900
            </span>
          </div>
          <p className="mb-4 mt-1 text-[13.5px] text-body-muted">
            부담 없이 시작하는 구독
          </p>
          <p className="mb-1.5">
            <span className="text-[32px] font-bold tracking-[-0.6px]">₩12,900</span>
            <span className="text-[14px] text-body-muted"> /월</span>
          </p>
          <p className="mb-[18px] text-[13px] text-muted">언제든 해지 가능</p>
          <button type="button" className={BORDERED_CTA} onClick={() => handleProCta("monthly")}>
            월간으로 시작하기
          </button>
          {notice === "monthly" && (
            <p className="mt-2 text-center text-[12.5px] leading-[1.5] text-secondary" role="status">
              {PAYMENT_NOTICE}
            </p>
          )}
          <div className="mt-5 flex flex-col gap-2.5 border-t border-hairline pt-4">
            <Benefit>전체 콘텐츠·판단 문제 무제한</Benefit>
            <Benefit>상세 진단 결과와 개인화 추천 경로</Benefit>
            <Benefit>학습 이력 기반 실력 점검</Benefit>
            <Benefit>취약점 복습 큐 + 면접 전 리마인드</Benefit>
            <Benefit>Production Lens — 실무 응용 섹션</Benefit>
          </div>
        </div>

        {/* Pro 연간 (추천) */}
        <div className="rounded-[8px] border-[1.5px] border-coral bg-surface-muted px-7 py-[26px]">
          <div className="flex items-center gap-2">
            <h2 className="text-[20px] font-semibold">Pro 연간</h2>
            <span className="inline-block rounded-[3px] bg-tag-red-bg px-2 py-0.5 text-[12px] font-medium leading-[1.2] text-tag-red-text">
              추천 · 약 30% 할인
            </span>
          </div>
          <p className="mb-4 mt-1 text-[13.5px] text-body-muted">
            취업 준비 기간을 통째로 커버
          </p>
          <p className="mb-1.5">
            <span className="text-[32px] font-bold tracking-[-0.6px]">₩109,000</span>
            <span className="text-[14px] text-body-muted"> /년</span>
          </p>
          <p className="mb-[18px] text-[13px] text-muted">월 환산 약 ₩9,083</p>
          <button
            type="button"
            className="block w-full rounded-[4px] bg-coral py-[13px] text-center text-[14px] font-medium leading-none text-on-dark transition-colors hover:bg-coral-active"
            onClick={() => handleProCta("yearly")}
          >
            연간으로 시작하기
          </button>
          {notice === "yearly" && (
            <p className="mt-2 text-center text-[12.5px] leading-[1.5] text-secondary" role="status">
              {PAYMENT_NOTICE}
            </p>
          )}
          <div className="mt-5 flex flex-col gap-2.5 border-t border-hairline pt-4">
            <Benefit>
              <strong>Pro 월간의 모든 기능</strong> 포함
            </Benefit>
            <Benefit>월간 대비 연 ₩45,800 절약</Benefit>
            <Benefit>결제 걱정 없이 학습 흐름 유지</Benefit>
          </div>
        </div>
      </section>

      {/* ══════════ FAQ ══════════ */}
      <section className="mx-auto max-w-[720px] px-6 pb-24">
        <h2 className="mb-2 text-[28px] font-bold tracking-[-0.25px]">자주 묻는 질문</h2>
        <div className="border-t border-hairline">
          {FAQ_ITEMS.map((item) => (
            <div key={item.q} className="border-b border-hairline px-1 py-4">
              <p className="mb-1 text-[16px] font-semibold">{item.q}</p>
              <p className="text-[14px] leading-[1.55] text-body-muted">{item.a}</p>
            </div>
          ))}
        </div>
      </section>

      {/* ══════════ 슬림 푸터(전역 Footer는 홈 전용 — 이 페이지 자체 렌더) ══════════ */}
      <footer className="border-t border-hairline bg-canvas">
        <div className="mx-auto flex max-w-[1080px] items-center justify-between px-6 py-6">
          <div className="flex items-center gap-2">
            <Image
              src="/assets/SsenbAI_logo.png"
              alt=""
              width={20}
              height={20}
              className="rounded-[4px]"
            />
            <span className="text-[13px] text-muted">
              © SsenbAI · GPU 없이 체화하는 AI 교육
            </span>
          </div>
          <div className="flex gap-4">
            <Link
              href="/diagnosis"
              className="text-[13px] text-body-muted transition-colors hover:text-coral"
            >
              실력 진단
            </Link>
            <Link
              href="/curriculum"
              className="text-[13px] text-body-muted transition-colors hover:text-coral"
            >
              커리큘럼
            </Link>
            <Link
              href="/login"
              className="text-[13px] text-body-muted transition-colors hover:text-coral"
            >
              로그인
            </Link>
          </div>
        </div>
      </footer>
    </div>
  );
}

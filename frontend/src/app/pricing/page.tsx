import type { Metadata } from "next";
import { redirect } from "next/navigation";
import { PricingV2 } from "@/components/pricing/PricingV2";
import { MVP_PRICING_ENABLED } from "@/lib/mvp-scope";

export const metadata: Metadata = {
  title: "가격 — SsenbAI",
  description:
    "Free로 진단과 하루 1챕터를 시작하고, Pro로 전체 콘텐츠와 실력 점검·복습을 이어가세요.",
};

/**
 * MVP에서는 가격 페이지를 열지 않는다(사용자 확정 2026-08-05).
 *
 * 내비·푸터 링크를 지우는 것만으로는 URL 직접 입력·북마크·외부 링크가 남는다.
 * notFound()가 아니라 홈으로 보내는 이유는, 이 경로가 "없어진 것"이 아니라
 * "아직 열지 않은 것"이기 때문이다 — 404는 막다른 길이 된다.
 */
export default function PricingPage() {
  if (!MVP_PRICING_ENABLED) redirect("/");
  return <PricingV2 />;
}

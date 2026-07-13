import type { Metadata } from "next";
import { PricingV2 } from "@/components/pricing/PricingV2";

export const metadata: Metadata = {
  title: "가격 — SsenbAI",
  description:
    "Free로 진단과 하루 1챕터를 시작하고, Pro로 전체 콘텐츠와 실력 점검·복습을 이어가세요.",
};

export default function PricingPage() {
  return <PricingV2 />;
}

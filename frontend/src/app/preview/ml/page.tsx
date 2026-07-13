import type { Metadata } from "next";
import { MLSectionPreview } from "@/components/preview/MLSectionPreview";

/**
 * ML 트랙 정적 미리보기 — 챕터 5(XGBoost·LightGBM) 중 5.3·5.4만 공개.
 * 전역 크롬 없이 자체 3열 레이아웃(좌 코스 패널 · 중앙 본문 · 우 글로벌 레일)로 렌더.
 */
export const metadata: Metadata = {
  title: "XGBoost·LightGBM — SsenbAI 학습 미리보기",
  description: "머신러닝 트랙 미리보기 — 챕터 5 중 5.3·5.4를 검수 전 상태로 열람합니다.",
};

export default function MLPreviewPage() {
  return <MLSectionPreview />;
}

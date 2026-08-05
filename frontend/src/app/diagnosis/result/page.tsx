import { Suspense } from "react";
import type { Metadata } from "next";
import DiagnosisResultView from "@/components/diagnosis/DiagnosisResultView";

export const metadata: Metadata = {
  title: "진단 결과 — SsenbAI",
  description: "AI 엔지니어 준비도 — 영역별 준비도, 문항별 리뷰, 추천 학습 시작점.",
};

export default function DiagnosisResultPage() {
  // useSearchParams(지난 세션 다시 보기)는 Suspense 경계 안에서만 프리렌더된다.
  return (
    <Suspense fallback={null}>
      <DiagnosisResultView />
    </Suspense>
  );
}
